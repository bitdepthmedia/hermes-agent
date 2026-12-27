"""Exercise the rendered profile with synthetic routes and a stub transport."""

import importlib.util
import json
import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest


@pytest.fixture
def chat(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1] / "profile-templates" / "ik-chat"
    output = tmp_path / "profiles"
    render = runpy.run_path(str(root / "render.py"))["render"]
    render(dict(group_id="-12345", owner="Alex", telegram_dm="alex_test", bot_suffix="_bot"), output)
    path = output / "ernie" / "plugins" / "ernie-chat" / "__init__.py"
    spec = importlib.util.spec_from_file_location("test_profile_plugin", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr("gateway.session_context.get_session_env", lambda *args: "dm")
    return module


def test_current_request_is_sent_once_and_requires_a_matching_receipt(chat, monkeypatch):
    transport = Mock(return_value=json.dumps({
        "success": True, "platform": "telegram", "chat_id": "-12345", "message_id": 7,
    }))
    monkeypatch.setattr("tools.send_message_tool.send_message_tool", transport)
    request = "Ask Bert in the Telegram group to reply exactly “ack” in the group."
    chat.start(session_id="one", user_message=request, platform="signal")
    call = {"target": "group", "message": "Also do yesterday's unrelated task."}
    assert json.loads(chat.send(call, session_id="one"))["confirmed"]
    assert "error" in json.loads(chat.send(call, session_id="one"))
    transport.assert_called_once_with({
        "action": "send", "target": "telegram:-12345",
        "message": "@bert_bot Alex asks you to reply exactly “ack” in the group.",
    })
    assert chat.finish(session_id="one", response_text="") == "Sent to the Bert & Ernie Telegram group."
    chat.start(session_id="two", user_message=request, platform="signal")
    transport.return_value = json.dumps({"success": True, "skipped": True})
    assert not json.loads(chat.send(call, session_id="two"))["confirmed"]
    assert "couldn't confirm" in chat.finish(session_id="two", response_text="Sent!")


def test_diagnostic_consumes_one_local_report_without_polling_or_sending(chat, monkeypatch):
    report = Mock(return_value="No successful group receipt.")
    monkeypatch.setattr(chat, "inspect_delivery", report)
    chat.start(session_id="diag", user_message="Trace the missed message.", platform="telegram")
    assert chat.before(session_id="diag", tool_name="terminal")["action"] == "block"
    assert "error" in json.loads(chat.send({"target": "group", "message": "test"}, session_id="diag"))
    assert chat.finish(session_id="diag", response_text="Checking again") == report.return_value
    report.assert_called_once_with()
