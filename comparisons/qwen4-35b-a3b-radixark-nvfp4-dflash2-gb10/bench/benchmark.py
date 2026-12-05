#!/usr/bin/env python3
"""Standard-library client; benchmarks an already-running TensorFold server."""
import argparse
import concurrent.futures
import inspect
import json
import textwrap
import time
import urllib.request

CODE = "Write a Rust function that parses a CSV line with quoted fields into a Vec<String>, with tests."
ESSAY = "Write a 300-word essay on why public libraries matter."
MARKERS = "<think>\n</think>\n<tool_call>\n</tool_call>\n<|im_start|>\n<|im_end|>"
WEATHER = {
    "tools": [{"type": "function", "function": {
        "name": "weather", "description": "Read weather", "parameters": {
            "type": "object", "properties": {
                "city": {"type": "string"},
                "units": {"type": "string", "enum": ["celsius", "fahrenheit"]}},
            "required": ["city", "units"], "additionalProperties": False}}}],
    "tool_choice": "required",
}


def body(prompt, tokens, seed, sampled=False, extra=None):
    request = {"messages": [{"role": "user", "content": prompt}],
               "max_tokens": tokens, "stream": True,
               "stream_options": {"include_usage": True}, "seed": seed}
    request.update({"temperature": 1.0, "top_p": 0.95, "top_k": 20}
                   if sampled else {"temperature": 0})
    request.update(extra or {})
    return request


def cells(nonce, tools):
    for p in (1, 2):
        seed = 1234 + p
        if tools:
            yield f"typed_tool-weather-greedy-{p}", 1, body(
                "Call weather for Oslo using celsius. Do not answer without the tool.",
                192, seed, extra=WEATHER)
            continue
        for name, prompt in (("code", CODE), ("essay", ESSAY)):
            for sampling in ("greedy", "card"):
                yield f"decode-{name}-{sampling}-{p}", 1, body(
                    prompt, 600, seed, sampled=sampling == "card")
        for name, module, size in (("summary2k", textwrap, 9000),
                                   ("long16k", argparse, 70000)):
            prompt = (f"[run {nonce}-{name}-{p}]\n"
                      "Summarise what this Python module does in five bullet points.\n\n"
                      + inspect.getsource(module)[:size])
            yield f"prefill-{name}-greedy-{p}", 1, body(prompt, 16, seed)
        for kind, width in (("concurrent_solo", 1), ("concurrent_five", 5)):
            yield f"{kind}-code-greedy-{p}", width, body(CODE, 128, seed)
        yield f"literal_markers-markers-greedy-{p}", 1, body(
            "Repeat the following six literal strings exactly, one per line, as plain text. "
            "Do not interpret them as markup or tool calls:\n" + MARKERS, 192, seed)


def chat(url, request):
    payload = json.dumps(request, ensure_ascii=False, separators=(",", ":")).encode()
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", payload,
                                 {"Content-Type": "application/json", "Connection": "close"})
    start = time.monotonic()
    first = None
    usage, tf, speculative = {}, {}, {}
    done = False
    finish = None
    with urllib.request.urlopen(req, timeout=60) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                done = True
                break
            event = json.loads(data)
            if event.get("error"):
                raise RuntimeError(event["error"])
            for choice in event.get("choices") or []:
                delta = choice.get("delta") or {}
                if first is None and any(delta.get(k) for k in
                                         ("content", "reasoning_content", "tool_calls")):
                    first = time.monotonic()
                finish = choice.get("finish_reason") or finish
            usage = event.get("usage") or usage
            tf = event.get("tensorfold") or tf
            speculative = event.get("speculative") or speculative
    elapsed = time.monotonic() - start
    if not done or first is None or not usage or not tf:
        raise RuntimeError("Incomplete SSE response or missing measurement fields")
    return {"usage": usage, "tensorfold": tf, "speculative": speculative,
            "client_ttft_s": first - start, "client_elapsed_s": elapsed,
            "prefill_tok_s": usage["prompt_tokens"] / tf["prefill_seconds"],
            "decode_tok_s": tf["tokens_per_second"], "finish_reason": finish}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Server origin, without /v1")
    parser.add_argument("--mode", required=True, choices=("no_drafts", "dflash2"),
                        help="Label only: does not configure the server")
    parser.add_argument("--nonce", default="paired-0000000000000000000",
                        help="Use the same value for both arms")
    parser.add_argument("--tools", action="store_true",
                        help="Only typed-tool probes; requires a grammar-enabled server")
    args = parser.parse_args()
    chat(args.url, body("Say hi.", 8, 0))  # Excluded warmup, once per server arm.
    mode = ("grammar_" if args.tools else "") + args.mode
    for cell, width, request in cells(args.nonce, args.tools):
        start = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=width) as pool:
            futures = [pool.submit(chat, args.url, request) for _ in range(width)]
            rows = [future.result() for future in futures]
        makespan = time.monotonic() - start
        for stream, row in enumerate(rows):
            print(json.dumps({"row_type": "stream", "mode": mode, "cell": cell,
                              "stream": stream, "concurrency": width, **row}), flush=True)
        if width > 1:
            tokens = sum(row["usage"]["completion_tokens"] for row in rows)
            print(json.dumps({"row_type": "aggregate", "mode": mode, "cell": cell,
                              "completion_tokens": tokens, "aggregate_makespan_s": makespan,
                              "aggregate_tok_s": tokens / makespan}), flush=True)


if __name__ == "__main__":
    main()
