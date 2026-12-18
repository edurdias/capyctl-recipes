#!/usr/bin/env python3
"""Standard GSM8K-250 and Tools-30 quality evaluation harness for Shardio Labs chat recipes.

Standard library only. Reads pinned canonical subsets from tools/chat-accuracy/assets/
and verifies their SHA-256 digests before sending requests.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
GSM8K_SHA256 = "687da67051177239f32b9e9fe602a753edd241824a627d59008c879b7e0bed80"
TOOLS_SHA256 = "f28cb41662cc3b68be694b61afcdd28ac4acf23cf3df988ad562311fdf1d8bfd"
MARKUP = ("<tool_call>", "</tool_call>", "<function=", "<think>", "</think>")
NUMBER = re.compile(r"-?\$?\d[\d,]*(?:\.\d+)?")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def read_api_key(api_key: str | None = None, api_key_file: str | None = None) -> str | None:
    if api_key:
        return api_key
    if api_key_file:
        text = Path(api_key_file).expanduser().read_text()
        try:
            obj = json.loads(text)
            if isinstance(obj, dict) and obj.get("api_key"):
                return str(obj["api_key"])
        except ValueError:
            pass
        for line in text.splitlines():
            m = re.match(r'^\s*"?api_key"?\s*:\s*"?([^"\s]+)"?\s*,?\s*$', line)
            if m:
                return m.group(1)
        raise SystemExit(f"no api_key line in {api_key_file}")
    return os.environ.get("KEYSTONE_API_KEY") or None


def final_number(text: str) -> str | None:
    """Extract the final answer: \\boxed{}, else ####, else 'answer is/:' phrase, else last number."""
    if not text:
        return None
    for pat in (r"\\boxed\{([^}]*)\}", r"####\s*([^\n]+)", r"(?i)answer\s*(?:is|:)?\s*\**\s*([^\n]+)"):
        m = re.findall(pat, text)
        if m:
            nums = NUMBER.findall(m[-1])
            if nums:
                return nums[0]
    nums = NUMBER.findall(text)
    return nums[-1] if nums else None


def same_number(got: str | None, want: str) -> bool:
    try:
        return abs(float(got.replace(",", "").replace("$", "")) - float(want)) < 1e-6
    except (AttributeError, ValueError):
        return False


def message_parts(data: dict | None) -> dict:
    choice = ((data or {}).get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    calls = [
        {
            "name": (c.get("function") or {}).get("name"),
            "arguments": (c.get("function") or {}).get("arguments"),
        }
        for c in (msg.get("tool_calls") or [])
    ]
    return {
        "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or "",
        "content": msg.get("content") or "",
        "tool_calls": calls,
        "finish_reason": choice.get("finish_reason"),
        "completion_tokens": ((data or {}).get("usage") or {}).get("completion_tokens"),
    }


def post_chat(endpoint: str, api_key: str | None, body: dict, timeout: float = 600.0):
    url = endpoint.rstrip("/")
    if not url.endswith("/chat/completions"):
        if url.endswith("/v1"):
            url = url + "/chat/completions"
        else:
            url = url + "/v1/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            data = json.loads(resp.read().decode("utf-8"))
        return status, data, None, time.monotonic() - t0
    except urllib.error.HTTPError as exc:
        try:
            err_body = exc.read().decode("utf-8", errors="replace").strip()[:800]
        except Exception:
            err_body = ""
        finally:
            try:
                exc.close()
            except Exception:
                pass
        return exc.code, None, err_body, time.monotonic() - t0
    except (OSError, ValueError) as exc:
        return 0, None, f"{type(exc).__name__}: {exc}", time.monotonic() - t0


def _merge(dst: dict, src: dict) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _merge(dst[k], v)
        else:
            dst[k] = v


def load_verified_assets(assets_dir: Path = ASSETS):
    gsm_bytes = (assets_dir / "gsm8k-test-250.jsonl").read_bytes()
    tools_bytes = (assets_dir / "tool-cases.json").read_bytes()
    if hashlib.sha256(gsm_bytes).hexdigest() != GSM8K_SHA256:
        raise SystemExit("gsm8k-test-250.jsonl SHA-256 mismatch")
    if hashlib.sha256(tools_bytes).hexdigest() != TOOLS_SHA256:
        raise SystemExit("tool-cases.json SHA-256 mismatch")
    gsm = [json.loads(line) for line in gsm_bytes.splitlines() if line.strip()]
    tools = json.loads(tools_bytes.decode("utf-8"))["cases"]
    return gsm, tools


def evaluate_gsm8k_item(endpoint: str, api_key: str | None, model: str, item: dict,
                        *, max_tokens: int, temperature: float, extra_body: dict, timeout: float) -> dict:
    body = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [{
            "role": "user",
            "content": item["question"] + "\nSolve it step by step, then give the final answer as a number in \\boxed{}.",
        }],
    }
    _merge(body, json.loads(json.dumps(extra_body)))
    status, data, err_body, secs = post_chat(endpoint, api_key, body, timeout=timeout)
    msg = message_parts(data)
    got = final_number(msg["content"]) if status == 200 else None
    truncated = msg["finish_reason"] == "length"
    correct = bool(status == 200 and not truncated and same_number(got, item["answer"]))
    return {
        "index": item["index"],
        "answer": item["answer"],
        "got": got,
        "correct": correct,
        "finish_reason": msg["finish_reason"],
        "truncated": truncated,
        "completion_tokens": msg["completion_tokens"],
        "http_status": status,
        "error_body": err_body,
        "seconds": round(secs, 3),
        "content_tail": msg["content"][-200:],
    }


def evaluate_tool_item(endpoint: str, api_key: str | None, model: str, item: dict,
                       *, max_tokens: int, temperature: float, extra_body: dict, timeout: float) -> dict:
    body = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "tools": item["tools"],
        "tool_choice": "auto",
        "messages": [{"role": "user", "content": item["prompt"]}],
    }
    _merge(body, json.loads(json.dumps(extra_body)))
    status, data, err_body, secs = post_chat(endpoint, api_key, body, timeout=timeout)
    msg = message_parts(data)
    calls = msg["tool_calls"]
    parsed_args, valid_json = None, False
    if status == 200 and calls:
        try:
            parsed_args = json.loads(calls[0]["arguments"] or "")
            valid_json = isinstance(parsed_args, dict)
        except (TypeError, ValueError):
            pass
    right_fn = bool(status == 200 and calls and calls[0]["name"] == item["expect"]["name"])
    req_present = bool(valid_json and all(k in parsed_args for k in item["expect"]["required"]))
    truncated = msg["finish_reason"] == "length"
    passed = bool(status == 200 and not truncated and valid_json and right_fn and req_present)
    return {
        "id": item["id"],
        "http_status": status,
        "error_body": err_body,
        "calls": [c["name"] for c in calls],
        "valid_json": valid_json,
        "right_function": right_fn,
        "required_present": req_present,
        "pass": passed,
        "finish_reason": msg["finish_reason"],
        "truncated": truncated,
        "seconds": round(secs, 3),
        "markup_in_content": [m for m in MARKUP if m in msg["content"]],
    }


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def run_eval(args) -> dict:
    api_key = read_api_key(args.api_key, args.api_key_file)
    extra_body = json.loads(args.extra_body) if args.extra_body else {}
    if not isinstance(extra_body, dict):
        raise SystemExit("--extra-body must be a JSON object")
    tasks = [t.strip().lower() for t in args.tasks.split(",") if t.strip()]
    unknown = set(tasks) - {"gsm8k", "tools"}
    if not tasks or unknown:
        raise SystemExit(f"unknown tasks: {sorted(unknown)}; choose from gsm8k, tools")

    gsm_all, tools_all = load_verified_assets(Path(args.assets_dir))
    gsm_items = gsm_all[: args.limit] if args.limit else gsm_all
    tools_items = tools_all[: args.limit] if args.limit else tools_all

    out_dir = Path(args.out)
    method = {
        "model": args.model,
        "started_at": utc_now(),
        "tasks": tasks,
        "limit": args.limit,
        "concurrency": args.concurrency,
        "max_tokens": args.max_tokens,
        "temperature": args.temperature,
        "extra_body": extra_body,
        "truncation_policy": "count every length-limited response as wrong",
        "gsm8k_subset_sha256": GSM8K_SHA256,
        "tools_sha256": TOOLS_SHA256,
    }
    save_json(out_dir / "method.json", method)

    summaries = {}
    if "gsm8k" in tasks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            recs = list(pool.map(
                lambda item: evaluate_gsm8k_item(
                    args.endpoint, api_key, args.model, item,
                    max_tokens=args.max_tokens, temperature=args.temperature,
                    extra_body=extra_body, timeout=args.timeout,
                ),
                gsm_items,
            ))
        n = len(recs)
        correct = sum(1 for r in recs if r["correct"])
        sm = {
            "n": n,
            "correct": correct,
            "accuracy": round(correct / n, 4) if n else None,
            "truncated": sum(1 for r in recs if r["truncated"]),
            "errors": sum(1 for r in recs if r["http_status"] != 200),
        }
        save_json(out_dir / "gsm8k.json", {"model": args.model, "max_tokens": args.max_tokens, "records": recs, "summary": sm})
        summaries["gsm8k"] = sm
        print(json.dumps({"task": "gsm8k", **sm}), flush=True)

    if "tools" in tasks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            recs = list(pool.map(
                lambda item: evaluate_tool_item(
                    args.endpoint, api_key, args.model, item,
                    max_tokens=args.max_tokens, temperature=args.temperature,
                    extra_body=extra_body, timeout=args.timeout,
                ),
                tools_items,
            ))
        n = len(recs)
        passed = sum(1 for r in recs if r["pass"])
        sm = {
            "n": n,
            "pass": passed,
            "pass_rate": round(passed / n, 4) if n else None,
            "valid_json": sum(1 for r in recs if r["valid_json"]),
            "right_function": sum(1 for r in recs if r["right_function"]),
            "required_present": sum(1 for r in recs if r["required_present"]),
            "truncated": sum(1 for r in recs if r["truncated"]),
            "errors": sum(1 for r in recs if r["http_status"] != 200),
            "markup_leaks": sum(1 for r in recs if r["markup_in_content"]),
        }
        save_json(out_dir / "tools.json", {"model": args.model, "max_tokens": args.max_tokens, "records": recs, "summary": sm})
        summaries["tools"] = sm
        print(json.dumps({"task": "tools", **sm}), flush=True)

    return summaries


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--endpoint", default="http://127.0.0.1:8443/v1", help="OpenAI-compatible base URL")
    p.add_argument("--api-key", default=None, help="Bearer token (else --api-key-file or $KEYSTONE_API_KEY)")
    p.add_argument("--api-key-file", default=None, help="Keystone credentials file containing api_key")
    p.add_argument("--model", required=True, help="Served model / deployment name")
    p.add_argument("--out", required=True, help="Output directory for method.json, gsm8k.json, tools.json")
    p.add_argument("--tasks", default="gsm8k,tools", help="Comma-separated tasks: gsm8k,tools (default both)")
    p.add_argument("--limit", type=int, default=0, help="Run only first N items per task (0 = full canonical set)")
    p.add_argument("--concurrency", type=int, default=8, help="Concurrent workers (use 1 for batch-1 engines)")
    p.add_argument("--max-tokens", type=int, default=4096, help="max_tokens per request (default 4096)")
    p.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature (default 0.0)")
    p.add_argument("--extra-body", default=None, help='Optional JSON object merged into every request')
    p.add_argument("--timeout", type=float, default=600.0, help="Per-request HTTP timeout in seconds")
    p.add_argument("--assets-dir", default=str(ASSETS), help="Directory containing pinned dataset files")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    run_eval(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
