import importlib.util
import json
import os
import subprocess
import sys
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


@unittest.skipUnless(importlib.util.find_spec("openai"), "OpenAI SDK is optional")
class OpenAIHTTPTests(unittest.TestCase):
    def run_cli(self, question, function_name, arguments):
        requests = []
        message = {"role": "assistant", "content": "No balance available."}
        if function_name is not None:
            message.update(content=None, tool_calls=[{
                "id": "call_demo",
                "type": "function",
                "function": {"name": function_name, "arguments": arguments},
            }])
        body = json.dumps({
            "id": "chatcmpl-demo",
            "object": "chat.completion",
            "created": 1,
            "model": "test-model",
            "choices": [{
                "index": 0,
                "message": message,
                "finish_reason": "tool_calls" if function_name is not None else "stop",
            }],
        }).encode()

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                payload = self.rfile.read(int(self.headers["Content-Length"]))
                requests.append((self.path, json.loads(payload)))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
            worker.start()
            try:
                env = {
                    key: value for key, value in os.environ.items()
                    if not key.startswith("OPENAI_") and not key.lower().endswith("_proxy")
                }
                env.update(
                    OPENAI_API_KEY="local-test-placeholder",
                    OPENAI_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1",
                )
                result = subprocess.run(
                    [sys.executable, "-m", "banking_assistant", "--model", "test-model", question],
                    cwd=Path(__file__).resolve().parents[1],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
            finally:
                server.shutdown()
                worker.join()

        self.assertEqual(len(requests), 1, result.stderr)
        path, payload = requests[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(payload["model"], "test-model")
        self.assertEqual(payload["messages"][-1], {"role": "user", "content": question})
        self.assertFalse(payload["parallel_tool_calls"])
        tool, = payload["tools"]
        self.assertEqual(tool["type"], "function")
        self.assertEqual(tool["function"]["name"], "lookup_balance")
        schema = tool["function"]["parameters"]
        self.assertEqual(schema["required"], ["account_id"])
        self.assertEqual(schema["properties"]["account_id"]["pattern"], r"^DEMO-[0-9]{3}$")
        self.assertFalse(schema["additionalProperties"])
        return result

    def test_known_account_returns_synthetic_balance(self):
        result = self.run_cli("DEMO-001 bakiyesi?", "lookup_balance", '{"account_id":"DEMO-001"}')
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "ok")
        self.assertEqual(output["sources"], ["synthetic:demo-balances"])
        self.assertEqual(output["data"], {
            "account_id": "DEMO-001", "amount": "1250.50", "currency": "TRY",
        })

    def test_unknown_account_returns_not_found(self):
        result = self.run_cli("DEMO-999 bakiyesi?", "lookup_balance", '{"account_id":"DEMO-999"}')
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "not_found")
        self.assertIsNone(output["data"])

    def test_invalid_arguments_are_rejected(self):
        result = self.run_cli("DEMO-001 bakiyesi?", "lookup_balance", '{"account_id":"123"}')
        self.assert_rejected(result, "ValidationError")

    def test_unexpected_tool_is_rejected(self):
        result = self.run_cli("DEMO-001 bakiyesi?", "transfer", '{"account_id":"DEMO-001"}')
        self.assert_rejected(result, "ValueError")

    def test_response_without_tool_call_is_rejected(self):
        result = self.run_cli("DEMO-001 bakiyesi?", None, None)
        self.assert_rejected(result, "ValueError")

    def assert_rejected(self, result, error):
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(error, result.stderr)
