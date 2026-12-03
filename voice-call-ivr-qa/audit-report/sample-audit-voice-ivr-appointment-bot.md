# QA Audit Report (Sample) — Voice IVR Appointment-Booking Bot

> **Note:** This is a self-initiated portfolio audit against a sandbox voice
> agent I built to simulate a Telnyx Call Control-style appointment booking
> line. No real client, company, or production system is represented — this
> demonstrates my audit format and depth of testing for voice/telephony agents.

**Scope:** Inbound voice IVR — "press 1 to book, 2 to reschedule, 3 for a human"
**Test basis:** `voice-call-flow-test-checklist.md`
**Method:** Simulated Telnyx Call Control webhook event sequences (call.initiated,
call.speak.ended, call.dtmf.received, call.hangup) against the bot's logic
**Tester:** [Your Name]
**Date:** [Date]

## Summary

38 applicable checklist items tested. 32 passed, 5 failed, 1 not testable
without a live Telnyx number. Two failures are **P1**.

| Severity | Count |
|---|---|
| P1 (blocking) | 2 |
| P2 (degraded experience) | 2 |
| P3 (polish) | 1 |

## Findings

### F1 — [P1] Barge-in does not stop the agent's current prompt
**Category:** Barge-in & Interruption Handling
**Steps to reproduce:**
1. Call connects, greeting begins: "Welcome to [Clinic]. Press 1 to book..."
2. Caller presses 1 mid-sentence, before the full menu has played

**Expected:** Agent stops speaking immediately and processes the "1" selection.
**Actual:** Agent finishes the entire greeting/menu before registering the keypress,
adding ~4 seconds of unnecessary wait and making the bot feel unresponsive.
**Suggested fix:** The DTMF listener should be active and interrupt-capable from
the moment speech playback starts, not only after `call.speak.ended` fires.

---

### F2 — [P1] Silence timeout loops forever instead of escalating
**Category:** Silence, Timeout & Retry Logic
**Steps to reproduce:**
1. Call connects, reach the main menu
2. Stay silent for 3 consecutive timeout cycles (15+ seconds total)

**Expected:** After 2 failed attempts, the call should escalate to a human or
offer a callback.
**Actual:** The bot re-prompts "Sorry, I didn't catch that" indefinitely with no
escalation path — caller is stuck until they hang up.
**Suggested fix:** Add an attempt counter to the session state; after N timeouts,
transfer to a human queue or play a graceful goodbye with a callback offer.

---

### F3 — [P2] Multi-digit input (phone callback number) truncated to first digit
**Category:** DTMF Handling
**Steps to reproduce:** At the "enter your callback number" prompt, enter an
11-digit number via keypad
**Expected:** All 11 digits are captured before processing
**Actual:** Only the first digit is captured; the rest are ignored
**Suggested fix:** The DTMF handler needs a configured digit count / terminator
("#") before submitting, rather than processing on the first digit received.

---

### F4 — [P2] Transfer to human drops caller instead of connecting
**Category:** Transfer & Escalation
**Steps to reproduce:** Press "3" for a human from the main menu
**Expected:** Call transfers and context (caller's menu selections) is passed along
**Actual:** Caller hears "Transferring you now" followed by the call ending (hangup)
**Suggested fix:** Verify the transfer action in the call-control flow actually
dials the target endpoint rather than just playing the transfer message and
issuing a hangup command.

---

### F5 — [P3] Re-prompt wording identical on every retry
**Category:** Silence, Timeout & Retry Logic
**Impact:** Minor — feels robotic, but not call-breaking.
**Suggested fix:** Vary wording per attempt ("Sorry, I didn't catch that" →
"Let's try again — you can say or press...").

## Not Testable In Sandbox

- Real-world background noise / accent robustness (would need live calls across
  different networks and devices to test meaningfully)

## Recommendation

F1 and F2 should block launch — both make the bot feel broken or leave callers
stuck with no way out. F3 and F4 should be fixed before any real booking flow
goes live, since F4 means the "talk to a human" option currently fails
completely. F5 can be deferred.
