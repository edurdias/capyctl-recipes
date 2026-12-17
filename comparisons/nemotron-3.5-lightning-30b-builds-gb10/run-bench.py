#!/usr/bin/env python3
"""Run the unchanged Qwen comparison clients against one guarded native engine."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time
import urllib.request


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def available():
    return next(int(line.split()[1]) * 1024 for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))


def gpu_pids():
    return subprocess.check_output(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"], text=True).split()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("key")
    p.add_argument("--checkpoint", required=True, type=Path)
    p.add_argument("--suite-root", required=True, type=Path)
    p.add_argument("--contexts", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--quality", choices=("none", "screen", "full"), default="screen")
    p.add_argument("--phase", choices=("all", "accuracy"), default="all")
    a = p.parse_args()
    if os.geteuid() == 0:
        p.error("unprivileged execution required")
    occupied = gpu_pids()
    processes = subprocess.check_output(["ps", "-eo", "args"], text=True)
    if occupied or any("keystone-extract-train" in row for row in processes.splitlines() if not row.startswith("ps ")):
        raise SystemExit("GPU or extraction-training workload occupied; refusing launch")
    if available() < 68 * (1 << 30):
        raise SystemExit("less than 68 GiB available; refusing planned 48 GiB launch with 20 GiB reserve")
    # [INFERENCE] 21 GiB weights + 4 GiB KV + 2 GiB state + 21 GiB
    # transient/workspace allowance; preflight retains at least 20 GiB.
    a.out.mkdir(parents=True, exist_ok=False)
    venv = Path.home() / "sglang-0.5.22-venv"
    python = str(venv / "bin/python")
    env = {**os.environ, "PATH": str(venv / "bin") + os.pathsep + os.environ["PATH"], "MAX_JOBS": "2", "PYTHONDONTWRITEBYTECODE": "1", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True", "HF_HOME": str(Path.home() / "nemotron30-work/hf-cache")}
    args = ["--model-path", str(a.checkpoint), "--host", "localhost", "--port", "18330", "--served-model-name", "nemotron35-30b", "--context-length", "262144", "--mamba-ssm-dtype", "float16", "--cuda-graph-max-bs-decode", "16", "--reasoning-parser", "nemotron_3", "--tool-call-parser", "qwen3_coder", "--max-total-tokens", "131072", "--max-running-requests", "8", "--max-mamba-cache-size", "48", "--mem-fraction-static", "0.60"]
    unit = "nemotron30-bench-" + a.key
    command = ["systemd-run", "--user", "--scope", "--unit=" + unit, "-p", "MemoryMax=95G", python, "-B", "-u", "-m", "sglang.launch_server", *args]
    result = {"key": a.key, "checkpoint": a.checkpoint.name, "status": "starting", "engine": "sglang", "version": "0.5.22", "args": [a.checkpoint.name if arg == str(a.checkpoint) else arg for arg in args], "environment": {"MAX_JOBS": "2", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}, "lmcache": "off; no connector", "speculation": "off", "quality_scope": a.quality, "resource_overrides": {"max_total_tokens": 131072, "max_running_requests": 8, "max_mamba_cache_size": 48, "mem_fraction_static": 0.60}, "estimated_launch_bytes": 48 * (1 << 30), "estimated_launch_note": "[INFERENCE] 21 GiB weights + 4 GiB KV + 2 GiB state + 21 GiB transient/workspace; conservative allowance above the other GB10's observed 36.45 GiB delta including 110k; not measured footprint", "memory_max_bytes": 95 * (1 << 30)}
    before = available()
    total = next(int(row.split()[1]) * 1024 for row in Path("/proc/meminfo").read_text().splitlines() if row.startswith("MemTotal:"))
    result["memory_before_used_bytes"] = total - before
    result["memory_reserve_guard_bytes"] = 20 << 30
    result["memory_emergency_guard_bytes"] = 4 << 30
    result["memory_before_available_bytes"] = before
    result["client_timeout_floor_seconds"] = 2400
    result["client_longest_request_seconds"] = None
    result["context_prompts"] = a.contexts.name
    save(a.out / "run.json", result)
    stop = threading.Event()
    samples = []
    engine = None
    client = None
    guard_triggered = threading.Event()
    def watch():
        while not stop.is_set():
            free = available()
            samples.append({"unix_s": time.time(), "system_used_bytes": total - free})
            if free < 4 * (1 << 30):
                guard_triggered.set()
                subprocess.run(["systemctl", "--user", "stop", unit + ".scope"], check=False)
                return
            if free < 20 * (1 << 30):
                guard_triggered.set()
                subprocess.run(["systemctl", "--user", "stop", unit + ".scope"], check=False)
                return
            stop.wait(.5)
    watcher = threading.Thread(target=watch, daemon=True)
    started = time.monotonic()
    suite = a.suite_root / "comparisons/qwen3.6-35b-a3b-builds-gb10"
    endpoint = "http://localhost:18330"
    try:
        with (a.out / "engine.private.log").open("w") as log:
            engine = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
            watcher.start()
            deadline = time.monotonic() + 1800
            while True:
                if engine.poll() is not None or guard_triggered.is_set():
                    raise RuntimeError("engine exited before ready or memory guard stopped it")
                try:
                    with urllib.request.urlopen(endpoint + "/health", timeout=2) as response:
                        if response.status == 200:
                            break
                except OSError:
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError("engine ready deadline")
                time.sleep(2)
            result.update(ready_seconds=time.monotonic() - started, memory_ready_delta_bytes=before - available())
            result["status"] = "ready"
            save(a.out / "run.json", result)
            def run(script, extra):
                nonlocal client
                api_base = endpoint + "/v1" if script == "measure.py" else endpoint
                argv = [python, "-B", str(suite / script), "--endpoint", api_base, "--model", "nemotron35-30b", *extra]
                durations = a.out / "client-request-durations.jsonl"
                client_env = {**env, "NEMOTRON30_CLIENT_TIMEOUT": "2400", "NEMOTRON30_CLIENT_DURATIONS": str(durations), "PYTHONPATH": str(Path(__file__).resolve().parent) + os.pathsep + env.get("PYTHONPATH", "")}
                result["client_timeout_floor_seconds"] = 2400
                result["client_timeout_mechanism"] = "opt-in experiment sitecustomize HTTPConnection floor; canonical clients unchanged"
                with (a.out / (script + ".private.log")).open("w") as client_log:
                    client = subprocess.Popen(argv, env=client_env, stdout=client_log, stderr=subprocess.STDOUT, start_new_session=True)
                    code = client.wait()
                    client = None
                    if durations.exists():
                        seconds = [json.loads(row)["seconds"] for row in durations.read_text().splitlines()]
                        result["client_longest_request_seconds"] = max(seconds, default=0)
                        result["client_requests_over_1800_seconds"] = sum(value > 1800 for value in seconds)
                    if code or guard_triggered.is_set():
                        raise RuntimeError(script + " failed; retained private log")
            if a.phase == "all":
                for phase in ("speed", "long"):
                    run("measure.py", ["--context-prompts", str(a.contexts), "--native-metrics-endpoint", endpoint, "--phase", phase, "--out", str(a.out / (phase + ".json"))])
            if a.quality != "none":
                run("accuracy.py", ["--out", str(a.out / "accuracy"), *(["--screen"] if a.quality == "screen" else [])])
            result["status"] = "measured"
    except Exception as exc:
        result.update(status="failed", error=repr(exc))
    finally:
        if client is not None and client.poll() is None:
            os.killpg(client.pid, signal.SIGTERM)
            client.wait(timeout=30)
        if engine is not None:
            subprocess.run(["systemctl", "--user", "stop", unit + ".scope"], check=False)
            try:
                engine.wait(timeout=60)
            except subprocess.TimeoutExpired:
                os.killpg(engine.pid, signal.SIGTERM)
                engine.wait(timeout=30)
        stop.set()
        if watcher.ident is not None:
            watcher.join(timeout=10)
        result["memory_guard_triggered"] = guard_triggered.is_set()
        result["gpu_pids_after"] = gpu_pids()
        if samples:
            peak = max(row["system_used_bytes"] for row in samples)
            result.update(memory_peak_absolute_bytes=peak, memory_peak_delta_bytes=peak - (total - before), memory_min_available_bytes=total - peak)
        save(a.out / "memory.json", samples)
        save(a.out / "run.json", result)
    print(json.dumps(result), flush=True)
    return int(result["status"] != "measured" or bool(result["gpu_pids_after"]))


if __name__ == "__main__":
    raise SystemExit(main())
