# Voice IVR / Telnyx-Style Call Flow — QA Portfolio Project

A deep-dive QA project focused specifically on **voice agents and IVR**
**systems** (Telnyx, Twilio, Vapi/Bland-style call-control platforms) —
complementing the general chat-bot QA toolkit with telephony-specific testing.

## What's inside

- `checklist/` — a 9-category, 35+ item checklist covering barge-in, DTMF, silence/retry logic, human transfer, voicemail, speech recognition robustness, load, and compliance.
- `audit-report/` — a filled-out sample audit of a sandbox voice IVR (appointment booking line), with 5 real findings, severity ratings, and suggested fixes.
- `automation-script/` — a Python test suite that simulates Telnyx-style call-control webhook events and automatically catches every bug listed in the audit report.

## Why this matters

Voice agents fail in ways chat bots don't: barge-in that doesn't interrupt
speech, DTMF input that gets truncated, silence loops with no escalation,
and transfers that silently drop the caller. These bugs only show up when
you actually simulate real call event sequences, not when you just read a transcript.

## Service this demonstrates

**Pre-Launch Voicebot QA Pass** — a structured audit of your IVR/voice agent's
call-control logic before it goes live, backed by an automated regression suite.

---
*Uses simulated/mocked call events — no real client, company, or production
telephony system is represented.*
