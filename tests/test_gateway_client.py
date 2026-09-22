import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

from docode import gateway


def reply(content="(define)", **message):
    return 200, json.dumps({"choices": [{"message": {"content": content, **message}, "finish_reason": "stop"}],
                            "usage": {"completion_tokens": 7}})


class FakeGateway:
    """Answers each POST with the next (status, body) from a script."""

    def __init__(self, script):
        self.script, self.calls = list(script), 0
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                status, body = outer.script[min(outer.calls, len(outer.script) - 1)]
                outer.calls += 1
                self.send_response(status)
                self.end_headers()
                self.wfile.write(body.encode())

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class CompleteTests(unittest.TestCase):
    def ask(self, *script):
        fake = FakeGateway(script)
        self.addCleanup(fake.close)
        with mock.patch.object(gateway.time, "sleep", lambda seconds: None), \
                mock.patch.dict("os.environ", {"no_proxy": "*"}):
            try:
                return gateway.complete(fake.url, "key", {"messages": []}), fake.calls
            except gateway.GatewayError as error:
                return error, fake.calls

    def test_reasoning_under_either_field_name(self):
        result, _ = self.ask(reply(reasoning_content="old name"))
        self.assertEqual(result, ("(define)", 7, "stop", "old name"))
        result, _ = self.ask(reply(reasoning="new name"))
        self.assertEqual(result[3], "new name")
        result, _ = self.ask(reply())
        self.assertEqual(result[3], "")

    def test_a_malformed_reply_is_retried(self):
        result, calls = self.ask((200, "<html>proxy error</html>"), (200, '{"error": "busy"}'), reply())
        self.assertEqual((result[0], calls), ("(define)", 3))

    def test_a_reply_that_stays_malformed_raises(self):
        result, calls = self.ask((200, "<html>"))
        self.assertIsInstance(result, gateway.GatewayError)
        self.assertIn("malformed", str(result))
        self.assertEqual(calls, 4)

    def test_client_errors_are_not_retried_server_errors_are(self):
        result, calls = self.ask((400, "bad grammar"))
        self.assertIsInstance(result, gateway.GatewayError)
        self.assertEqual(calls, 1)
        result, calls = self.ask((503, "later"), reply())
        self.assertEqual((result[0], calls), ("(define)", 2))
