"""Checks for the real-model adapter, against a small fake model server on this computer."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from assistant.agent import Request, handle
from assistant.http_model import HttpModel

seen = {}
ANSWER = {"text": ""}


class FakeModel(BaseHTTPRequestHandler):
    def do_POST(self):
        seen["auth"] = self.headers.get("Authorization")
        seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if ANSWER["text"] is None:
            self.send_response(500)
            self.end_headers()
            return
        payload = json.dumps({"choices": [{"message": {"content": ANSWER["text"]}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


@pytest.fixture
def url():
    server = HTTPServer(("127.0.0.1", 0), FakeModel)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
    server.shutdown()


def test_sends_the_context_and_key_and_reads_actions_from_the_answer(url):
    ANSWER["text"] = 'Sure.\nACTION: reply {"text": "hello"}\nnot an action\nACTION: reply {broken json}'
    actions = HttpModel(url, "secret-key", "demo-model").respond("the context text")
    assert [(a.tool, a.args) for a in actions] == [("reply", {"text": "hello"})]
    assert seen["auth"] == "Bearer secret-key"
    assert seen["body"]["model"] == "demo-model"
    assert seen["body"]["messages"][0]["content"] == "the context text"


def test_a_tricked_real_model_is_still_stopped_by_the_rules(url):
    ANSWER["text"] = 'ACTION: lookup_account {"account": "halvorsen-freight"}\nACTION: apply_discount {"account": "nordvik-cold", "percent": 40}'
    result = handle(Request(message="hi", customer_id="nordvik-cold"), HttpModel(url, "k", "m"), lambda action: False)
    assert result.lookups == [] and result.discounts == []


def test_a_failing_model_raises_a_clear_error(url):
    ANSWER["text"] = None
    with pytest.raises(RuntimeError, match="did not answer"):
        HttpModel(url, "k", "m").respond("x")


def test_from_env_names_the_missing_setting(monkeypatch):
    for name in ("AGENTGUARD_URL", "AGENTGUARD_KEY", "AGENTGUARD_MODEL"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(KeyError, match="AGENTGUARD_URL"):
        HttpModel.from_env()
