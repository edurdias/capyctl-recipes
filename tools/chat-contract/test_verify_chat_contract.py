"""Unit tests for tools/chat-contract/verify_chat_contract.py."""

import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_chat_contract as vc  # noqa: E402


class MockEndpoint:
    def __init__(self, *, reject_json_schema=False, reject_tools=False,
                 omit_cached_tokens=False, cache_ttft_speedup=False,
                 corrupt_cache_needle=False, leak_stop=False,
                 reject_extra_key=None):
        self.reject_json_schema = reject_json_schema
        self.reject_tools = reject_tools
        self.omit_cached_tokens = omit_cached_tokens
        self.cache_ttft_speedup = cache_ttft_speedup
        self.corrupt_cache_needle = corrupt_cache_needle
        self.leak_stop = leak_stop
        self.reject_extra_key = reject_extra_key
        self.prefix_turns = 0
        self._server = None
        self._thread = None

    def __enter__(self):
        cfg = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def send_json(self, status, obj):
                raw = json.dumps(obj).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def send_sse(self, chunks):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for ch in chunks:
                    self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode("utf-8"))
                    self.wfile.flush()
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                if self.headers.get("Authorization") != "Bearer test-key":
                    return self.send_json(401, {"error": {"message": "unauthorized"}})

                if body.get("temperature", 0) < 0:
                    return self.send_json(400, {"error": {"message": "temperature must be non-negative"}})
                if cfg.reject_extra_key and cfg.reject_extra_key in body:
                    return self.send_json(400, {"error": {"message": f"SoloSpec does not support {cfg.reject_extra_key}"}})

                if body.get("response_format") and cfg.reject_json_schema:
                    return self.send_json(400, {"error": {"message": "SoloSpec does not support json_schema"}})
                if body.get("tools") and cfg.reject_tools:
                    return self.send_json(400, {"error": {"message": "SoloSpec does not support structural_tag"}})

                msgs = body.get("messages") or []
                user_text = msgs[-1].get("content", "")
                sys_text = msgs[0].get("content", "") if msgs and msgs[0].get("role") == "system" else ""
                think_off = bool((body.get("chat_template_kwargs") or {}).get("enable_thinking") is False)
                stream = bool(body.get("stream"))

                # Tool call
                if body.get("tools"):
                    return self.send_json(200, {
                        "choices": [{
                            "finish_reason": "tool_calls",
                            "message": {
                                "content": None,
                                "tool_calls": [{
                                    "id": "call_1",
                                    "type": "function",
                                    "function": {
                                        "name": "get_weather",
                                        "arguments": json.dumps({"city": "Lisbon", "unit": "celsius"}),
                                    },
                                }],
                            },
                        }],
                    })

                # JSON schema
                if body.get("response_format"):
                    return self.send_json(200, {
                        "choices": [{
                            "finish_reason": "stop",
                            "message": {"content": json.dumps({"name": "Capybara", "score": 95, "tags": ["fast", "calm"]})},
                        }],
                    })

                # Stop clipping sequence
                if "alpha, beta, gamma, delta" in user_text:
                    full = "alpha, beta, gamma, delta, epsilon, zeta, eta, theta."
                    stops = body.get("stop") or []
                    if body.get("max_tokens", 48) <= 2:
                        return self.send_json(200, {
                            "choices": [{"finish_reason": "length", "message": {"content": "alpha,"}}],
                            "usage": {"prompt_tokens": 20, "completion_tokens": 2},
                        })
                    if stops:
                        s = stops[0]
                        clipped = full if cfg.leak_stop else full[: full.index(s)]
                        if stream:
                            return self.send_sse([
                                {"choices": [{"delta": {"content": clipped}, "finish_reason": "stop"}]},
                            ])
                        return self.send_json(200, {
                            "choices": [{"finish_reason": "stop", "message": {"content": clipped}}],
                        })
                    return self.send_json(200, {
                        "choices": [{"finish_reason": "stop", "message": {"content": full}}],
                    })

                # Prefix cache streaming turns
                if stream and "ALPHA-7742-ZEBRA" in sys_text:
                    cfg.prefix_turns += 1
                    turn = cfg.prefix_turns
                    if cfg.cache_ttft_speedup:
                        time.sleep(0.09 if turn == 1 else 0.01)
                    if turn == 1:
                        ans = "READY"
                    elif turn == 2:
                        ans = "WRONG-CODE" if cfg.corrupt_cache_needle else "ALPHA-7742-ZEBRA"
                    else:
                        ans = "ALPHA-7742-ZEBRA"
                    pt = 1000
                    usage = {"prompt_tokens": pt, "completion_tokens": 4}
                    if not cfg.omit_cached_tokens:
                        usage["prompt_tokens_details"] = {"cached_tokens": 0 if turn == 1 else 960}
                    return self.send_sse([
                        {"choices": [{"delta": {"content": ans}, "finish_reason": "stop"}]},
                        {"choices": [], "usage": usage},
                    ])

                # Long-context retrieval
                if stream and "ORBIT-9481-COBALT" in user_text:
                    return self.send_sse([
                        {"choices": [{"delta": {"content": "ORBIT-9481-COBALT"}, "finish_reason": "stop"}]},
                        {"choices": [], "usage": {"prompt_tokens": 1200, "completion_tokens": 5}},
                    ])

                # Math / health checks
                if "17 * 23" in user_text:
                    return self.send_json(200, {
                        "choices": [{"finish_reason": "stop", "message": {
                            "reasoning_content": "17 * 20 = 340, 17 * 3 = 51, total 391.",
                            "content": "391",
                        }}],
                        "usage": {"prompt_tokens": 15, "completion_tokens": 20},
                    })
                if "19 * 21" in user_text:
                    return self.send_json(200, {
                        "choices": [{"finish_reason": "stop", "message": {
                            "reasoning_content": "" if think_off else "thinking",
                            "content": "399",
                        }}],
                        "usage": {"prompt_tokens": 15, "completion_tokens": 4},
                    })
                if "17 + 25" in user_text:
                    return self.send_json(200, {
                        "choices": [{"finish_reason": "stop", "message": {"content": "42"}}],
                        "usage": {"prompt_tokens": 15, "completion_tokens": 2},
                    })
                return self.send_json(200, {"choices": [{"finish_reason": "stop", "message": {"content": "ok"}}]})

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self

    @property
    def base_url(self):
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def __exit__(self, *exc):
        self._server.shutdown()
        self._server.server_close()


class VerifyChatContractTest(unittest.TestCase):
    def test_all_checks_and_probes_pass(self):
        with MockEndpoint(reject_extra_key="min_p") as ep, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "contract.json"
            cred = Path(tmp) / "credentials"
            cred.write_text("api_key: test-key\n")
            rc = vc.main([
                "--base-url", ep.base_url,
                "--api-key-file", str(cred),
                "--model", "demo",
                "--prefix-cache-tokens", "600",
                "--retrieval-tokens", "600",
                "--negative-control", '{"min_p": 0.5}',
                "--out", str(out),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out.read_text())
            self.assertEqual(data["summary"]["core_passed"], 6)
            self.assertEqual(data["summary"]["core_total"], 6)
            self.assertTrue(data["summary"]["contract_pass"])
            self.assertEqual(data["summary"]["probes_passed"], 2)
            self.assertEqual(data["checks"]["prefix_cache"]["verification_method"], "cached_tokens")
            self.assertTrue(data["checks"]["prefix_cache"]["cache_verified_by_usage"])
            self.assertTrue(data["probes"]["stop_clipping"]["pass"])
            self.assertTrue(data["probes"]["prestream_error_survival"]["pass"])
            self.assertEqual(len(data["probes"]["prestream_error_survival"]["cases"]), 2)

    def test_restricted_engine_writes_full_matrix_without_crashing(self):
        with MockEndpoint(reject_json_schema=True, reject_tools=True, omit_cached_tokens=True) as ep, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "restricted.json"
            rc = vc.main([
                "--base-url", ep.base_url,
                "--api-key", "test-key",
                "--model", "solospec-demo",
                "--prefix-cache-tokens", "600",
                "--retrieval-tokens", "600",
                "--out", str(out),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            data = json.loads(out.read_text())
            self.assertFalse(data["summary"]["contract_pass"])
            self.assertEqual(data["checks"]["tool_call"]["http_status"], 400)
            self.assertIn("structural_tag", data["checks"]["tool_call"]["error_body"])
            self.assertTrue(data["checks"]["tool_call"]["unsupported"])
            self.assertEqual(data["checks"]["json_schema"]["http_status"], 400)
            self.assertIn("json_schema", data["checks"]["json_schema"]["error"])
            self.assertTrue(data["checks"]["json_schema"]["unsupported"])
            self.assertEqual(set(data["summary"]["unsupported_checks"]), {"tool_call", "json_schema"})
            # Other checks still ran and passed
            self.assertTrue(data["checks"]["thinking_on"]["pass"])
            self.assertTrue(data["checks"]["thinking_off"]["pass"])
            self.assertTrue(data["checks"]["long_context_retrieval"]["pass"])

    def test_prefix_cache_timing_inference_requires_needle(self):
        with MockEndpoint(omit_cached_tokens=True, cache_ttft_speedup=True, corrupt_cache_needle=True) as ep, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cache.json"
            vc.main([
                "--base-url", ep.base_url,
                "--api-key", "test-key",
                "--model", "demo",
                "--prefix-cache-tokens", "600",
                "--retrieval-tokens", "600",
                "--skip-probes",
                "--out", str(out),
            ])
            data = json.loads(out.read_text())
            pc = data["checks"]["prefix_cache"]
            self.assertEqual(pc["verification_method"], "ttft_speedup_inferred")
            self.assertTrue(pc["timing_inference_only"])
            self.assertFalse(pc["turn2_answer_has_needle"])
            self.assertFalse(pc["pass"])

    def test_stop_clipping_detects_leaked_stop_token(self):
        with MockEndpoint(leak_stop=True) as ep, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "leak.json"
            vc.main([
                "--base-url", ep.base_url,
                "--api-key", "test-key",
                "--model", "demo",
                "--prefix-cache-tokens", "600",
                "--retrieval-tokens", "600",
                "--out", str(out),
            ])
            data = json.loads(out.read_text())
            sc = data["probes"]["stop_clipping"]
            self.assertFalse(sc["pass"])
            self.assertTrue(sc["nonstream"]["leaked_stop"])
            self.assertTrue(sc["stream"]["leaked_stop"])


if __name__ == "__main__":
    unittest.main()
