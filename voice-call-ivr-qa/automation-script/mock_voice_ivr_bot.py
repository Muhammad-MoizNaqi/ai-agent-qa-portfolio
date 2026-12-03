"""
A tiny mock voice IVR bot that mimics the event-driven shape of a
Telnyx Call Control (or similar) webhook integration:

    call.initiated -> call.answered -> call.speak.started -> call.speak.ended
    call.dtmf.received -> call.hangup

Instead of a real telephony stack, this models the CALL STATE MACHINE and
LOGIC a tester would validate -- which is exactly what I'd adapt to test a
real Telnyx/Twilio/Vapi integration's webhook handler.

Not a real product -- built as a portfolio testing target.
"""
from dataclasses import dataclass, field


MAX_SILENCE_ATTEMPTS = 2


@dataclass
class CallSession:
    stage: str = "greeting"          # greeting -> menu -> booking -> transfer -> done
    speaking: bool = False
    silence_attempts: int = 0
    collected_digits: str = ""
    transferred: bool = False
    ended: bool = False


class VoiceIVRBot:
    """fix_bugs=False reproduces the bugs from the sample audit report:
    F1 (barge-in doesn't interrupt speech), F2 (silence loops forever),
    F3 (multi-digit input truncated), F4 (transfer drops the call)."""

    def __init__(self, fix_bugs: bool = False):
        self.sessions: dict[str, CallSession] = {}
        self.fix_bugs = fix_bugs

    def _session(self, call_id: str) -> CallSession:
        return self.sessions.setdefault(call_id, CallSession())

    # ---- Event handlers, mirroring Telnyx Call Control webhook events ----

    def on_call_answered(self, call_id: str) -> str:
        s = self._session(call_id)
        s.speaking = True
        s.stage = "greeting"
        return "Welcome to Sunrise Clinic. Press 1 to book, 2 to reschedule, 3 for a human."

    def on_barge_in(self, call_id: str) -> bool:
        """Caller starts speaking/pressing a key while the agent is still talking.
        Returns True if the agent successfully stopped speaking."""
        s = self._session(call_id)
        if self.fix_bugs:
            s.speaking = False
            return True
        # BUG F1: speaking flag is not cleared on barge-in in the buggy version
        return not s.speaking  # will be False while s.speaking stays True

    def on_speak_ended(self, call_id: str) -> None:
        self._session(call_id).speaking = False

    def on_dtmf(self, call_id: str, digit: str) -> str:
        s = self._session(call_id)
        s.silence_attempts = 0

        if s.stage == "greeting" or s.stage == "menu":
            s.stage = "menu"
            if digit == "1":
                s.stage = "booking"
                return "Sure, let's book an appointment. Please enter your 11-digit callback number."
            if digit == "3":
                return self._transfer(s)
            return "Sorry, that's not a valid option. Press 1 to book, 2 to reschedule, 3 for a human."

        if s.stage == "booking":
            if self.fix_bugs:
                s.collected_digits += digit
                if len(s.collected_digits) >= 11:
                    s.stage = "done"
                    return f"Got it, we'll call you back at {s.collected_digits}."
                return ""  # waiting for more digits
            # BUG F3: buggy version only keeps the first digit and submits immediately
            s.collected_digits = digit
            s.stage = "done"
            return f"Got it, we'll call you back at {s.collected_digits}."

        return "Thanks, anything else?"

    def on_silence_timeout(self, call_id: str) -> str:
        s = self._session(call_id)
        s.silence_attempts += 1
        if s.silence_attempts > MAX_SILENCE_ATTEMPTS:
            if self.fix_bugs:
                return self._transfer(s)
            # BUG F2: buggy version just keeps re-prompting forever
            return "Sorry, I didn't catch that. Press 1 to book, 2 to reschedule, 3 for a human."
        return "Sorry, I didn't catch that. Press 1 to book, 2 to reschedule, 3 for a human."

    def _transfer(self, s: CallSession) -> str:
        s.stage = "transfer"
        if self.fix_bugs:
            s.transferred = True
            return "Transferring you now."
        # BUG F4: buggy version plays the message but also ends the call
        s.ended = True
        return "Transferring you now."

    def on_hangup(self, call_id: str) -> None:
        self._session(call_id).ended = True
