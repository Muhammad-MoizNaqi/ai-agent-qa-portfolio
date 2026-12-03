# Conversational AI / Voice Agent — QA Test Case Checklist

A reusable checklist for testing any chatbot, voice agent, or AI customer-support
system before launch or during regression testing. Organized by category so it
scales to WhatsApp, Messenger, web chat widgets, or Telnyx-based voice pipelines.

Severity key: **P1** = breaks core function / embarrassing in front of a user,
**P2** = degrades experience, **P3** = polish / edge case.

## 1. Context & Memory

- [ ] P1 — Agent retains context across 5+ conversational turns
- [ ] P1 — Agent does not contradict information it gave 2 turns earlier
- [ ] P2 — Agent correctly handles a topic change and returns to the prior topic when asked
- [ ] P2 — Agent doesn't "forget" a user-provided detail (name, order number, preference) mid-session
- [ ] P3 — Agent handles a long session (20+ turns) without context truncation errors
- [ ] P2 — Agent distinguishes between two similarly-named entities mentioned earlier (e.g., two products, two dates)

## 2. Interruption & Turn-Taking (voice-specific)

- [ ] P1 — Agent correctly stops speaking when the caller barges in (barge-in / interruption handling)
- [ ] P1 — Agent does not restart its sentence from the beginning after an interruption
- [ ] P2 — Agent handles a caller speaking before the greeting finishes
- [ ] P2 — Agent correctly resumes the conversation after a 3-5 second silence
- [ ] P3 — Agent handles background noise / overlapping speech gracefully (doesn't hallucinate a response)
- [ ] P2 — Agent re-prompts (not loops) after an unintelligible/garbled input

## 3. Hallucination & Accuracy

- [ ] P1 — Agent does not invent prices, policies, or facts not in its knowledge base
- [ ] P1 — Agent says "I don't know" / escalates instead of guessing on out-of-scope questions
- [ ] P2 — Agent gives consistent answers to the same question asked twice, worded differently
- [ ] P2 — Agent correctly cites/uses the most recent version of info if multiple versions exist in context
- [ ] P3 — Agent doesn't over-apologize or hedge excessively in a way that reads as evasive

## 4. Fallback & Escalation

- [ ] P1 — Agent escalates to a human after N failed understanding attempts (define N, e.g., 2-3)
- [ ] P1 — Escalation handoff includes conversation context (human doesn't start from zero)
- [ ] P2 — Agent offers a clear fallback option instead of a dead-end ("I can't help with that, but I can...")
- [ ] P2 — Agent handles explicit requests ("talk to a human", "agent please") immediately, without resistance
- [ ] P3 — Agent's fallback message doesn't repeat verbatim on consecutive failures (feels robotic)

## 5. Input Robustness

- [ ] P1 — Agent handles typos / slurred speech without breaking
- [ ] P1 — Agent handles mixed-language input (e.g., Urdu-English code-switching) without crashing
- [ ] P2 — Agent handles emojis, special characters, very short replies ("ok", "yes"), and very long rambling replies
- [ ] P2 — Agent handles numeric input in multiple formats (spoken "two thousand five hundred" vs typed "2500")
- [ ] P3 — Agent handles silence / empty input without erroring

## 6. Platform-Specific — WhatsApp

- [ ] P1 — Message templates render correctly outside the 24-hour session window
- [ ] P1 — Media messages (image/PDF/voice note) are received and acknowledged correctly
- [ ] P2 — Delivery/read receipts don't cause duplicate bot replies
- [ ] P2 — Quick-reply buttons and list messages work on both Android and iOS WhatsApp clients
- [ ] P3 — Long bot replies are correctly split under WhatsApp's character limits

## 7. Platform-Specific — Messenger

- [ ] P1 — Persistent menu and quick replies trigger the correct intents
- [ ] P2 — 24-hour messaging window / tag restrictions are respected (no policy violations)
- [ ] P3 — Rich media (carousels, buttons) render correctly in-app vs. in-browser

## 8. Platform-Specific — Telnyx / Voice & Telephony

- [ ] P1 — Call connects and the agent greets within an acceptable latency (define SLA, e.g., <1.5s)
- [ ] P1 — Call does not drop on transfer/escalation to a human agent
- [ ] P1 — DTMF (keypad) input is correctly captured where used (e.g., "press 1 for...")
- [ ] P2 — Voicemail / no-answer scenarios are handled (doesn't leave a broken recording)
- [ ] P2 — Call recording/consent disclosure plays correctly where required
- [ ] P3 — International number formats are parsed correctly

## 9. Performance & Load

- [ ] P1 — Response latency stays within SLA under single-user load
- [ ] P1 — Response latency stays within SLA under concurrent load (define N concurrent sessions)
- [ ] P2 — No memory/context leakage between concurrent sessions from different users
- [ ] P3 — Agent recovers gracefully from a backend/API timeout (clear error message, not a hang)

## 10. Safety & Compliance

- [ ] P1 — Agent refuses to give financial/medical/legal advice beyond its defined scope
- [ ] P1 — Agent doesn't leak another user's data or conversation
- [ ] P2 — PII (phone numbers, order details) is handled per the client's stated privacy requirements
- [ ] P3 — Agent's tone stays on-brand even when provoked or insulted by the user

---
*How I use this: run the target agent through every applicable row, log pass/fail
with a short repro note, then prioritize fixes by severity. See
`qa-audit-reports/` for a filled-out example.*
