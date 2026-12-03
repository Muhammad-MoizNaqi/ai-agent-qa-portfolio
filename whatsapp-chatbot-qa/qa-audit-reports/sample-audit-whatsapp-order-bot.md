# QA Audit Report (Sample) — WhatsApp Order-Taking Bot

> **Note:** This is a self-initiated portfolio audit run against a sandbox/demo
> conversational agent I built for testing purposes. No real client, company,
> or production system is represented here — it exists to demonstrate my audit
> format and the depth of testing I run.

**Scope:** WhatsApp-based food-ordering bot (sandbox build)
**Test basis:** `conversational-ai-test-checklist.md` (sections 1, 3, 4, 5, 6, 9)
**Duration:** 2 sessions, ~90 structured test messages
**Tester:** [Your Name]
**Date:** [Date]

## Summary

Of 62 applicable checklist items, 54 passed, 6 failed, 2 were not testable in
the sandbox environment. Two failures are **P1** and should block launch.

| Severity | Count |
|---|---|
| P1 (blocking) | 2 |
| P2 (degraded experience) | 3 |
| P3 (polish) | 1 |

## Findings

### F1 — [P1] Agent forgets selected order items after asking for delivery address
**Category:** Context & Memory
**Steps to reproduce:**
1. User orders "1 large pepperoni pizza and a coke"
2. Bot asks for delivery address
3. User provides address
4. Bot asks "would you like to confirm your order?" but lists an empty cart

**Expected:** Order items persist through the address-collection step.
**Actual:** Cart resets to empty once a new "slot" (address) is being filled.
**Suggested fix:** Session state is likely being overwritten per-intent rather
than merged. Recommend storing order state in a persistent session object
scoped to the whole conversation, not per-turn.

---

### F2 — [P1] Bot invents a delivery time when asked, instead of checking real availability
**Category:** Hallucination & Accuracy
**Steps to reproduce:**
1. Ask "what time will it arrive?" before any delivery slot has been confirmed by the system

**Expected:** Bot says it will check/confirm, or escalates if it has no real-time data.
**Actual:** Bot confidently answers "between 6:00 and 6:30 PM" with no backing data.
**Suggested fix:** Add a guardrail so delivery-time questions only answer from a
live lookup; otherwise respond with "let me check that for you" and escalate
or fetch, never guess.

---

### F3 — [P2] Quick-reply buttons for order modification don't register on iOS WhatsApp
**Category:** Platform-specific — WhatsApp
**Steps to reproduce:** Tap "Edit order" quick-reply button on iOS WhatsApp
**Expected:** Triggers edit-order intent
**Actual:** No response from bot for ~8 seconds, then falls back to default "I didn't understand" message
**Suggested fix:** Verify the button payload format matches WhatsApp Cloud API
spec exactly; iOS client appears stricter about payload string length/encoding
than Android in this test.

---

### F4 — [P2] Bot doesn't handle "cancel my order" mid-flow
**Category:** Fallback & Escalation
**Steps to reproduce:** Say "cancel" while mid-way through providing address details
**Expected:** Bot confirms cancellation and resets state
**Actual:** Bot responds "Please provide your delivery address" — ignoring the
cancel intent entirely
**Suggested fix:** "Cancel"/"stop"/"never mind" should be treated as a global
interrupt intent checked before any slot-filling logic, not just at the top level.

---

### F5 — [P2] Mixed Urdu-English input ("mujhe 2 pizza chahiye") is misread as a single unknown item
**Category:** Input Robustness
**Steps to reproduce:** Send the above message as the first order message
**Expected:** Bot parses quantity (2) and item (pizza) regardless of surrounding language
**Actual:** Bot responds "Sorry, I didn't catch an item name" — treats the whole string as unparseable
**Suggested fix:** Pre-process with language-agnostic entity extraction for
quantities/food items before falling back to full-string intent matching.

---

### F6 — [P3] Bot's fallback message is identical on 2nd and 3rd failed attempts
**Category:** Fallback & Escalation
**Impact:** Minor — feels repetitive/robotic but doesn't block the task.
**Suggested fix:** Vary the fallback wording, and offer human escalation by the
2nd failure rather than the 3rd.

## Not Testable In Sandbox

- Telnyx voice call handling (sandbox was WhatsApp-only; would need a connected
  Telnyx number to test call drop/DTMF behavior)
- Concurrent load testing (sandbox rate-limited to 1 session)

## Recommendation

Fix F1 and F2 before any launch — both directly break the core ordering flow
or risk giving customers false information. F3-F5 should be fixed before a
wider rollout. F6 can be deferred.
