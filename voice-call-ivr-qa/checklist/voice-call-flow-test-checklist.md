# Voice / IVR / Telnyx-Style Call Flow — Deep QA Checklist

A focused, deeper checklist for testing AI voice agents and IVR systems
built on call-control platforms like Telnyx, Twilio, or Vapi/Bland-style
voice pipelines. Complements the general conversational AI checklist —
this one is voice/telephony-specific.

Severity: **P1** = call-breaking, **P2** = degraded experience, **P3** = polish

## 1. Call Setup & Connection

- [ ] P1 — Call connects and greeting starts within SLA (e.g., <1.5s after answer)
- [ ] P1 — No dead air / silence longer than 2s before the greeting begins
- [ ] P2 — Correct greeting plays based on time of day / caller's number (if personalized)
- [ ] P2 — International / unusual number formats don't break caller-ID lookups
- [ ] P3 — Call recording consent disclosure plays before any data collection, where legally required

## 2. Barge-in & Interruption Handling

- [ ] P1 — Agent immediately stops speaking (TTS) when the caller starts talking
- [ ] P1 — Agent does not restart its sentence from the beginning after barge-in; it listens
- [ ] P2 — Caller can interrupt a long menu/prompt and still reach the right destination
- [ ] P2 — Brief caller sounds (coughs, "umm") don't trigger a false barge-in
- [ ] P3 — Barge-in works consistently across different TTS voice/speed settings

## 3. DTMF (Keypad) Handling

- [ ] P1 — Each menu digit (1, 2, 3...) routes to the correct destination
- [ ] P1 — Multi-digit DTMF input (e.g., account numbers, PINs) is captured completely, not truncated
- [ ] P2 — Invalid digit press re-prompts instead of silently failing or hanging up
- [ ] P2 — DTMF works mid-sentence (while the agent is still speaking), not just after prompts end
- [ ] P3 — "#" / "*" terminator keys behave as documented

## 4. Silence, Timeout & Retry Logic

- [ ] P1 — A defined silence timeout (e.g., 5s) triggers a re-prompt, not a hang
- [ ] P1 — After N failed attempts (silence or unintelligible speech), the call escalates to a human — it does not loop forever
- [ ] P2 — Each retry re-prompt is worded differently, not a verbatim repeat
- [ ] P2 — Caller hanging up mid-prompt is detected promptly (no zombie call sessions)
- [ ] P3 — Timeout durations feel natural (not so short that callers get cut off mid-thought)

## 5. Transfer & Escalation to Human

- [ ] P1 — Transfer to a human agent does not drop the call
- [ ] P1 — Context (what the caller said/selected) is passed to the human — no cold handoff
- [ ] P2 — Caller hears a clear "transferring you now" message, not silence, during handoff
- [ ] P2 — If no human is available, the caller gets a graceful fallback (voicemail/callback offer), not a dead end
- [ ] P3 — Hold music/message plays if there's a queue before transfer completes

## 6. Voicemail & No-Answer Scenarios

- [ ] P1 — If the call is not meant to reach voicemail, it doesn't accidentally leave a broken/partial recording
- [ ] P2 — Voicemail detection (answering machine detection) correctly distinguishes human vs. machine pickup, where used
- [ ] P3 — Voicemail message left (if intentional) is complete and correctly formatted

## 7. Speech Recognition Robustness

- [ ] P1 — Common accents/dialects relevant to your user base are recognized correctly
- [ ] P1 — Mixed-language speech (e.g., Urdu-English code-switching) doesn't break intent recognition
- [ ] P2 — Background noise (traffic, other voices) doesn't cause frequent misfires
- [ ] P2 — Numbers spoken naturally ("two thousand five hundred") parse the same as digit-by-digit speech
- [ ] P3 — Agent handles a caller who pauses mid-sentence without cutting them off prematurely

## 8. Load, Latency & Reliability

- [ ] P1 — Call quality/latency holds under concurrent call load (define N concurrent calls)
- [ ] P1 — No cross-talk or audio mixing between simultaneous calls
- [ ] P2 — Agent recovers gracefully if the backend/LLM API times out mid-call (plays a holding message, doesn't go silent)
- [ ] P3 — Call logs/transcripts are complete and correctly timestamped for post-call review

## 9. Compliance & Safety

- [ ] P1 — Required disclosures (recording consent, AI-agent disclosure where legally required) play correctly
- [ ] P1 — Caller's sensitive data (card numbers, PINs) is not read back in full / not logged in plaintext where it shouldn't be
- [ ] P2 — Call stays within scope — agent escalates rather than improvising on regulated topics (financial, medical, legal)

---
*How I use this: simulate each scenario against the target call-control
webhook (Telnyx Call Control events, Twilio equivalents, etc.), log
pass/fail with the exact event sequence, and prioritize by severity.
See `audit-report/` for a filled example and `automation-script/` for an
automated version of a subset of these tests.*
