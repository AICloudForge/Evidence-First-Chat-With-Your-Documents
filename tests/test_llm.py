import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from evidence_chat.config import load_settings
from evidence_chat.llm import LLMError, ask, create_client

ANSWER = {
    "id": "1",
    "object": "chat.completion",
    "created": 1,
    "model": "fake",
    "choices": [
        {
            "index": 0,
            "finish_reason": "stop",
            "message": {"role": "assistant", "content": "Hello"},
        }
    ],
    "usage": {"prompt_tokens": 5, "completion_tokens": 7, "total_tokens": 12},
}


@pytest.fixture
def fake_groq(monkeypatch):
    """A local server that replies with the statuses in `replies`, in order."""
    replies = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            status = replies.pop(0)
            body = json.dumps(ANSWER if status == 200 else {"error": {}}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            if status == 429:
                self.send_header("retry-after", "1")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("GROQ_API_KEY", "fake-key-for-tests")
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    yield replies
    server.shutdown()
    server.server_close()


def ask_fake():
    return ask(create_client(load_settings(None)), "fake", "Hi")


def test_returns_answer_and_tokens(fake_groq):
    fake_groq.append(200)

    result = ask_fake()

    assert (result.text, result.input_tokens, result.output_tokens) == ("Hello", 5, 7)


def test_wrong_key_gives_clear_error(fake_groq):
    fake_groq.append(401)

    with pytest.raises(LLMError, match="API key"):
        ask_fake()


def test_retries_after_a_rate_limit(fake_groq):
    fake_groq.extend([429, 200])

    assert ask_fake().text == "Hello"


def test_stops_after_three_rate_limits(fake_groq):
    fake_groq.extend([429, 429, 429, 200])

    with pytest.raises(LLMError, match="Try again in 1 seconds"):
        ask_fake()

    assert fake_groq == [200]  # the fourth reply was never requested