"""Unit tests for tools/chat-accuracy/eval_accuracy.py."""

import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import eval_accuracy as ea  # noqa: E402


class MockAccuracyServer:
    def __init__(self, *, reject_tools=False, truncate_gsm=False):
        self.reject_tools = reject_tools
        self.truncate_gsm = truncate_gsm
        self._server = None
        self._thread = None

    def __enter__(self):
        cfg = self
        gsm, tools = ea.load_verified_assets()
        answers = {item["question"]: item["answer"] for item in gsm}
        tool_expects = {item["prompt"]: item["expect"] for item in tools}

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

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                if self.headers.get("Authorization") != "Bearer test-key":
                    return self.send_json(401, {"error": "unauthorized"})

                if body.get("tools"):
                    if cfg.reject_tools:
                        return self.send_json(400, {"error": {"message": "SoloSpec does not support structural_tag"}})
                    expect = tool_expects[body["messages"][0]["content"]]
                    args_obj = {k: "demo" for k in expect["required"]}
                    return self.send_json(200, {
                        "choices": [{
                            "finish_reason": "tool_calls",
                            "message": {
                                "content": "",
                                "tool_calls": [{
                                    "id": "call_1",
                                    "type": "function",
                                    "function": {"name": expect["name"], "arguments": json.dumps(args_obj)},
                                }],
                            },
                        }],
                        "usage": {"completion_tokens": 12},
                    })

                prompt = body["messages"][0]["content"]
                q = prompt.split("\nSolve it step by step", 1)[0]
                ans = answers.get(q, "0")
                return self.send_json(200, {
                    "choices": [{
                        "finish_reason": "length" if cfg.truncate_gsm else "stop",
                        "message": {"content": f"Working...\nTherefore the answer is \\boxed{{{ans}}}."},
                    }],
                    "usage": {"completion_tokens": 25},
                })

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self

    @property
    def url(self):
        return f"http://127.0.0.1:{self._server.server_address[1]}/v1"

    def __exit__(self, *exc):
        self._server.shutdown()
        self._server.server_close()


class EvalAccuracyTest(unittest.TestCase):
    def test_number_extraction_and_comparison(self):
        self.assertEqual(ea.final_number("Thus \\boxed{$1,250.50}."), "$1,250.50")
        self.assertTrue(ea.same_number("$1,250.50", "1250.5"))
        self.assertEqual(ea.final_number("#### 42"), "42")
        self.assertEqual(ea.final_number("Final answer: -7"), "-7")
        self.assertFalse(ea.same_number(None, "42"))

    def test_verified_assets_load(self):
        gsm, tools = ea.load_verified_assets()
        self.assertEqual(len(gsm), 250)
        self.assertEqual(len(tools), 30)

    def test_gsm8k_and_tools_end_to_end(self):
        with MockAccuracyServer() as srv, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "acc"
            rc = ea.main([
                "--endpoint", srv.url,
                "--api-key", "test-key",
                "--model", "demo",
                "--limit", "3",
                "--concurrency", "2",
                "--out", str(out),
            ])
            self.assertEqual(rc, 0)
            gsm_res = json.loads((out / "gsm8k.json").read_text())
            tools_res = json.loads((out / "tools.json").read_text())
            self.assertEqual(gsm_res["summary"]["n"], 3)
            self.assertEqual(gsm_res["summary"]["correct"], 3)
            self.assertEqual(gsm_res["summary"]["errors"], 0)
            self.assertEqual(tools_res["summary"]["n"], 3)
            self.assertEqual(tools_res["summary"]["pass"], 3)
            self.assertEqual(tools_res["summary"]["errors"], 0)
            self.assertTrue((out / "method.json").exists())

    def test_truncation_and_http_400_handling(self):
        with MockAccuracyServer(reject_tools=True, truncate_gsm=True) as srv, tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "acc-err"
            rc = ea.main([
                "--endpoint", srv.url,
                "--api-key", "test-key",
                "--model", "demo",
                "--limit", "2",
                "--concurrency", "1",
                "--out", str(out),
            ])
            self.assertEqual(rc, 0)
            gsm_res = json.loads((out / "gsm8k.json").read_text())
            tools_res = json.loads((out / "tools.json").read_text())
            self.assertEqual(gsm_res["summary"]["correct"], 0)
            self.assertEqual(gsm_res["summary"]["truncated"], 2)
            self.assertEqual(tools_res["summary"]["pass"], 0)
            self.assertEqual(tools_res["summary"]["errors"], 2)
            self.assertIn("structural_tag", tools_res["records"][0]["error_body"])


if __name__ == "__main__":
    unittest.main()
