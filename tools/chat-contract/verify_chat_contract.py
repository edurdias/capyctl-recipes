#!/usr/bin/env python3
"""Verify Standard Recipe Contract checks against a live Keystone chat endpoint.

Tests:
  1. Thinking ON: reasoning_content separation & clean content
  2. Thinking OFF: toggle key (enable_thinking / reasoning_effort) & no tag leakage
  3. Tool calling: finish_reason=tool_calls + valid JSON arguments
  4. Structured outputs: response_format json_schema adherence
  5. Prefix caching: multi-turn cached prompt token hit rate & cached TTFT
  6. Long-context retrieval: needle-in-a-haystack at target prompt tokens
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error


def post_chat(base_url, api_key, payload, timeout=300):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/chat/completions",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - t0
    return body, elapsed


def post_chat_stream_ttft(base_url, api_key, payload, timeout=300):
    payload = dict(payload)
    payload["stream"] = True
    payload["stream_options"] = {"include_usage": True}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/chat/completions",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    ttft = None
    usage = None
    timings = None
    content_parts = []
    reasoning_parts = []
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line.startswith("data: "):
                continue
            chunk_str = line[6:]
            if chunk_str == "[DONE]":
                break
            chunk = json.loads(chunk_str)
            if chunk.get("usage"):
                usage = chunk["usage"]
            if chunk.get("timings"):
                timings = chunk["timings"]
            choices = chunk.get("choices") or []
            if choices:
                delta = choices[0].get("delta") or {}
                c = delta.get("content") or ""
                r = delta.get("reasoning_content") or delta.get("reasoning") or ""
                if (c or r) and ttft is None:
                    ttft = time.perf_counter() - t0
                if c:
                    content_parts.append(c)
                if r:
                    reasoning_parts.append(r)
    total = time.perf_counter() - t0
    return {
        "ttft_s": ttft,
        "total_s": total,
        "usage": usage,
        "timings": timings,
        "content": "".join(content_parts),
        "reasoning": "".join(reasoning_parts),
    }


def make_haystack(approx_tokens, needle, position=0.5):
    para = (
        "The regional logistics archive records daily container movements across "
        "coastal rail spurs, warehouse bays, customs inspection booths, and "
        "refrigerated transfer docks without any unusual incidents reported. "
    )
    # measured on Qwen tokenizers: ~45.3 tokens per archive line including the entry tag
    n_paras = max(10, int(approx_tokens / 45.3))
    insert_at = max(1, min(n_paras - 1, int(n_paras * position)))
    lines = []
    for i in range(n_paras):
        if i == insert_at:
            lines.append(f"[ARCHIVE-ENTRY-{i:04d}] IMPORTANT VERIFICATION CODE: {needle}.")
        else:
            lines.append(f"[ARCHIVE-ENTRY-{i:04d}] {para}")
    return "\n".join(lines)


def check_tag_leak(text):
    for tag in ("<think>", "</think>", "<|thought|>", "<|/thought|>", "<|channel|>"):
        if tag in (text or ""):
            return tag
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8443")
    ap.add_argument("--api-key", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--thinking-off-mode", choices=["enable_thinking", "thinking", "reasoning_effort_low", "reasoning_effort_none", "reasoning_effort_no_think", "always_on", "skip"], default="enable_thinking")
    ap.add_argument("--thinking-on-extra", default="", help="Optional JSON dict merged into thinking-on request")
    ap.add_argument("--retrieval-tokens", type=int, default=12000)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    results = {"model": args.model, "checks": {}}

    # 1. Thinking ON
    payload_on = {
        "model": args.model,
        "messages": [{"role": "user", "content": "What is 17 * 23? Reply with the number only."}],
        "max_tokens": 512,
        "temperature": 0,
    }
    if args.thinking_on_extra:
        payload_on.update(json.loads(args.thinking_on_extra))
    body_on, dt_on = post_chat(args.base_url, args.api_key, payload_on)
    msg_on = body_on["choices"][0]["message"]
    c_on = (msg_on.get("content") or "").strip()
    r_on = (msg_on.get("reasoning_content") or msg_on.get("reasoning") or "").strip()
    results["checks"]["thinking_on"] = {
        "pass": ("391" in c_on) and (len(r_on) > 0) and (check_tag_leak(c_on) is None),
        "content": c_on,
        "reasoning_len": len(r_on),
        "reasoning_preview": r_on[:160],
        "tag_leak": check_tag_leak(c_on),
        "elapsed_s": round(dt_on, 3),
        "usage": body_on.get("usage"),
    }

    # 2. Thinking OFF
    if args.thinking_off_mode != "skip":
        payload_off = {
            "model": args.model,
            "messages": [{"role": "user", "content": "What is 19 * 21? Reply with the number only."}],
            "max_tokens": 256,
            "temperature": 0,
        }
        if args.thinking_off_mode == "enable_thinking":
            payload_off["chat_template_kwargs"] = {"enable_thinking": False}
        elif args.thinking_off_mode == "thinking":
            payload_off["chat_template_kwargs"] = {"thinking": False}
        elif args.thinking_off_mode == "reasoning_effort_low":
            payload_off["reasoning_effort"] = "low"
        elif args.thinking_off_mode == "reasoning_effort_none":
            payload_off["reasoning_effort"] = "none"
        elif args.thinking_off_mode == "reasoning_effort_no_think":
            payload_off["reasoning_effort"] = "no_think"
        body_off, dt_off = post_chat(args.base_url, args.api_key, payload_off)
        msg_off = body_off["choices"][0]["message"]
        c_off = (msg_off.get("content") or "").strip()
        r_off = (msg_off.get("reasoning_content") or msg_off.get("reasoning") or "").strip()
        expect_empty = args.thinking_off_mode not in ("reasoning_effort_low", "always_on")
        results["checks"]["thinking_off"] = {
            "mode": args.thinking_off_mode,
            "pass": (len(c_off) > 0) and (check_tag_leak(c_off) is None) and ((len(r_off) == 0) if expect_empty else True),
            "answer_correct": "399" in c_off,
            "content": c_off,
            "reasoning_len": len(r_off),
            "reasoning_preview": r_off[:160],
            "tag_leak": check_tag_leak(c_off),
            "elapsed_s": round(dt_off, 3),
            "usage": body_off.get("usage"),
        }

    # 3. Tool calling
    payload_tool = {
        "model": args.model,
        "messages": [{"role": "user", "content": "Check the weather in Lisbon in celsius."}],
        "tools": [{
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get current weather for a city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string"},
                        "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                    },
                    "required": ["city", "unit"],
                },
            },
        }],
        "max_tokens": 512,
        "temperature": 0,
    }
    body_tool, dt_tool = post_chat(args.base_url, args.api_key, payload_tool)
    ch_tool = body_tool["choices"][0]
    tcs = ch_tool["message"].get("tool_calls") or []
    tool_pass = False
    parsed_args = None
    if ch_tool.get("finish_reason") == "tool_calls" and len(tcs) >= 1:
        fn = tcs[0].get("function") or {}
        if fn.get("name") == "get_weather":
            try:
                parsed_args = json.loads(fn.get("arguments") or "{}")
                if "lisbon" in str(parsed_args.get("city", "")).lower() and parsed_args.get("unit") == "celsius":
                    tool_pass = True
            except Exception:
                pass
    results["checks"]["tool_call"] = {
        "pass": tool_pass,
        "finish_reason": ch_tool.get("finish_reason"),
        "tool_calls": tcs,
        "parsed_args": parsed_args,
        "elapsed_s": round(dt_tool, 3),
    }

    # 4. Structured output (response_format json_schema)
    payload_json = {
        "model": args.model,
        "messages": [{"role": "user", "content": "Return JSON with name='Capybara', score=95, and tags=['fast','calm']."}],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "summary",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "score": {"type": "integer"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["name", "score", "tags"],
                    "additionalProperties": False,
                },
            },
        },
        "max_tokens": 512,
        "temperature": 0,
    }
    if args.thinking_off_mode == "enable_thinking":
        payload_json["chat_template_kwargs"] = {"enable_thinking": False}
    try:
        body_json, dt_json = post_chat(args.base_url, args.api_key, payload_json)
        c_json = (body_json["choices"][0]["message"].get("content") or "").strip()
        obj = json.loads(c_json)
        json_pass = (
            set(obj.keys()) == {"name", "score", "tags"}
            and isinstance(obj["name"], str)
            and isinstance(obj["score"], int)
            and isinstance(obj["tags"], list)
            and all(isinstance(x, str) for x in obj["tags"])
        )
        results["checks"]["json_schema"] = {
            "pass": json_pass,
            "content": c_json,
            "parsed": obj,
            "elapsed_s": round(dt_json, 3),
        }
    except Exception as e:
        results["checks"]["json_schema"] = {"pass": False, "error": str(e)}

    # 5. Multi-turn prefix caching (2k+ shared prefix, turn 1 cold -> turn 2 & turn 3 warm)
    shared_sys = make_haystack(2400, "ALPHA-7742-ZEBRA", position=0.4)
    msgs = [
        {"role": "system", "content": shared_sys},
        {"role": "user", "content": "Acknowledge receipt of the archive with the single word READY."},
    ]
    t1_payload = {"model": args.model, "messages": list(msgs), "max_tokens": 64, "temperature": 0}
    if args.thinking_off_mode == "enable_thinking":
        t1_payload["chat_template_kwargs"] = {"enable_thinking": False}
    t1 = post_chat_stream_ttft(args.base_url, args.api_key, t1_payload)
    msgs.append({"role": "assistant", "content": t1["content"] or "READY"})
    msgs.append({"role": "user", "content": "Now quote only the IMPORTANT VERIFICATION CODE from the archive."})
    t2_payload = {"model": args.model, "messages": list(msgs), "max_tokens": 128, "temperature": 0}
    if args.thinking_off_mode == "enable_thinking":
        t2_payload["chat_template_kwargs"] = {"enable_thinking": False}
    t2 = post_chat_stream_ttft(args.base_url, args.api_key, t2_payload)
    msgs.append({"role": "assistant", "content": t2["content"] or "ALPHA-7742-ZEBRA"})
    msgs.append({"role": "user", "content": "Confirm by repeating the code once more."})
    t3_payload = {"model": args.model, "messages": list(msgs), "max_tokens": 128, "temperature": 0}
    if args.thinking_off_mode == "enable_thinking":
        t3_payload["chat_template_kwargs"] = {"enable_thinking": False}
    t3 = post_chat_stream_ttft(args.base_url, args.api_key, t3_payload)

    def extract_cache(turn):
        u = turn.get("usage") or {}
        pt = u.get("prompt_tokens") or 0
        details = u.get("prompt_tokens_details") or {}
        cached = details.get("cached_tokens")
        if cached is None and turn.get("timings"):
            cached = turn["timings"].get("cache_n")
            if not pt:
                pt = (turn["timings"].get("cache_n") or 0) + (turn["timings"].get("prompt_n") or 0)
        rate = (cached / pt) if (cached is not None and pt > 0) else None
        return {"prompt_tokens": pt, "cached_tokens": cached, "hit_rate": round(rate, 4) if rate is not None else None, "ttft_s": round(turn["ttft_s"], 4) if turn["ttft_s"] is not None else None}

    c1, c2, c3 = extract_cache(t1), extract_cache(t2), extract_cache(t3)
    best_hit = max([x for x in (c2["hit_rate"], c3["hit_rate"]) if x is not None], default=None)
    speedup = (c1["ttft_s"] / c2["ttft_s"]) if (c1["ttft_s"] and c2["ttft_s"] and c2["ttft_s"] > 0) else None
    results["checks"]["prefix_cache"] = {
        "pass": (best_hit is not None and best_hit >= 0.90) or (best_hit is None and speedup is not None and speedup >= 3.0),
        "turn1_cold": c1,
        "turn2_cached": c2,
        "turn3_cached": c3,
        "best_hit_rate": best_hit,
        "ttft_speedup_t1_to_t2": round(speedup, 2) if speedup else None,
        "turn2_answer_has_needle": "ALPHA-7742-ZEBRA" in (t2["content"] or ""),
    }

    # 6. Long-context needle retrieval
    needle = "ORBIT-9481-COBALT"
    long_doc = make_haystack(args.retrieval_tokens, needle, position=0.63)
    payload_ret = {
        "model": args.model,
        "messages": [
            {"role": "system", "content": "You are a precise archive reader. Extract the exact verification code."},
            {"role": "user", "content": f"{long_doc}\n\nWhat is the exact IMPORTANT VERIFICATION CODE? Reply with the code only."},
        ],
        "max_tokens": 512,
        "temperature": 0,
    }
    if args.thinking_off_mode == "enable_thinking":
        payload_ret["chat_template_kwargs"] = {"enable_thinking": False}
    try:
        ret_stream = post_chat_stream_ttft(args.base_url, args.api_key, payload_ret, timeout=600)
    except urllib.error.HTTPError as e:
        ret_stream = {"content": "", "ttft_s": None, "total_s": 0.0, "usage": None, "error": f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"}
    results["checks"]["long_context_retrieval"] = {
        "target_tokens": args.retrieval_tokens,
        "pass": needle in (ret_stream["content"] or ""),
        "content": (ret_stream["content"] or "").strip()[:200],
        "ttft_s": round(ret_stream["ttft_s"], 3) if ret_stream["ttft_s"] else None,
        "total_s": round(ret_stream["total_s"], 3),
        "usage": ret_stream["usage"],
        "error": ret_stream.get("error"),
    }

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
