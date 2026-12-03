"""
Automated regression tests for the mock voice IVR bot, simulating the kind
of Telnyx Call Control webhook event sequences a real voice agent test would
drive: call answered -> speech/DTMF -> silence -> transfer -> hangup.

Run with:  pytest -v test_voice_call_flow.py

As with the chat-bot suite, both a buggy and a fixed bot instance are tested:
the buggy one demonstrates the suite CATCHING the exact bugs listed in
sample-audit-voice-ivr-appointment-bot.md (F1-F4); the fixed one shows the
suite PASSING once those are resolved.
"""
import pytest
from mock_voice_ivr_bot import VoiceIVRBot


@pytest.fixture
def buggy_bot():
    return VoiceIVRBot(fix_bugs=False)


@pytest.fixture
def fixed_bot():
    return VoiceIVRBot(fix_bugs=True)


def test_greeting_plays_on_answer(fixed_bot):
    greeting = fixed_bot.on_call_answered("call1")
    assert "press 1" in greeting.lower()


def test_barge_in_stops_speech_fixed_bot(fixed_bot):
    """Checklist: Barge-in & Interruption Handling (F1)."""
    fixed_bot.on_call_answered("call1")
    stopped = fixed_bot.on_barge_in("call1")
    assert stopped is True


@pytest.mark.xfail(reason="Known bug F1: barge-in does not stop the agent's "
                           "current prompt (buggy bot)")
def test_barge_in_stops_speech_buggy_bot(buggy_bot):
    buggy_bot.on_call_answered("call1")
    stopped = buggy_bot.on_barge_in("call1")
    assert stopped is True


def test_dtmf_one_routes_to_booking(fixed_bot):
    fixed_bot.on_call_answered("call1")
    reply = fixed_bot.on_dtmf("call1", "1")
    assert "callback number" in reply.lower()


def test_multi_digit_dtmf_captured_fully_fixed_bot(fixed_bot):
    """Checklist: DTMF Handling - 11 digit callback number (F3)."""
    fixed_bot.on_call_answered("call1")
    fixed_bot.on_dtmf("call1", "1")  # enter booking stage
    digits = "03001234567"
    reply = ""
    for d in digits:
        reply = fixed_bot.on_dtmf("call1", d)
    assert digits in reply


@pytest.mark.xfail(reason="Known bug F3: multi-digit input truncated to the "
                           "first digit (buggy bot)")
def test_multi_digit_dtmf_captured_fully_buggy_bot(buggy_bot):
    buggy_bot.on_call_answered("call1")
    buggy_bot.on_dtmf("call1", "1")
    digits = "03001234567"
    reply = ""
    for d in digits:
        reply = buggy_bot.on_dtmf("call1", d)
    assert digits in reply


def test_silence_escalates_after_max_attempts_fixed_bot(fixed_bot):
    """Checklist: Silence, Timeout & Retry Logic (F2)."""
    fixed_bot.on_call_answered("call1")
    fixed_bot.on_silence_timeout("call1")
    fixed_bot.on_silence_timeout("call1")
    reply = fixed_bot.on_silence_timeout("call1")  # 3rd timeout -> should escalate
    assert "transferring" in reply.lower()
    assert fixed_bot.sessions["call1"].transferred is True


@pytest.mark.xfail(reason="Known bug F2: silence timeout loops forever instead "
                           "of escalating (buggy bot)")
def test_silence_escalates_after_max_attempts_buggy_bot(buggy_bot):
    buggy_bot.on_call_answered("call1")
    buggy_bot.on_silence_timeout("call1")
    buggy_bot.on_silence_timeout("call1")
    reply = buggy_bot.on_silence_timeout("call1")
    assert "transferring" in reply.lower()


def test_transfer_to_human_keeps_call_alive_fixed_bot(fixed_bot):
    """Checklist: Transfer & Escalation (F4) - caller shouldn't be dropped."""
    fixed_bot.on_call_answered("call1")
    fixed_bot.on_dtmf("call1", "3")
    assert fixed_bot.sessions["call1"].ended is False
    assert fixed_bot.sessions["call1"].transferred is True


@pytest.mark.xfail(reason="Known bug F4: transfer plays the message but also "
                           "ends the call instead of connecting it (buggy bot)")
def test_transfer_to_human_keeps_call_alive_buggy_bot(buggy_bot):
    buggy_bot.on_call_answered("call1")
    buggy_bot.on_dtmf("call1", "3")
    assert buggy_bot.sessions["call1"].ended is False


def test_calls_are_isolated_between_sessions(fixed_bot):
    """Checklist: Load & Reliability - no cross-call state leakage."""
    fixed_bot.on_call_answered("callA")
    fixed_bot.on_dtmf("callA", "1")
    fixed_bot.on_call_answered("callB")
    assert fixed_bot.sessions["callA"].stage == "booking"
    assert fixed_bot.sessions["callB"].stage == "greeting"
