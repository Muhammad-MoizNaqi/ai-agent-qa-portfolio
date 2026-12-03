# AI Agent & Voice Bot — QA / Test Automation Portfolio

I'm a QA / test automation professional specializing in testing **AI chatbots,
voice agents, and conversational AI systems** across WhatsApp, Messenger, and
Telnyx-based voice pipelines. This repo collects working portfolio projects
that show exactly how I test these systems.

## Projects

### 1. [whatsapp-chatbot-qa/](./whatsapp-chatbot-qa)
QA for text-based conversational agents (WhatsApp / Messenger style):
- An 80+ item reusable test-case checklist
- A filled-out sample QA audit report with real bugs, severity, and fixes
- A Python automated regression test suite (pytest) that catches every bug in the audit report

### 2. [voice-call-ivr-qa/](./voice-call-ivr-qa)
QA for voice agents and IVR systems (Telnyx / Twilio / Vapi-style call control):
- A 35+ item checklist covering barge-in, DTMF, silence/retry logic, transfer, and compliance
- A filled-out sample audit of a sandbox voice IVR booking line
- A Python automated test suite simulating Telnyx-style call-control webhook events

## Why this matters for clients

Most teams building AI agents ship fast and skip structured QA. The gaps show
up as: bots losing context mid-conversation, voice agents that don't handle
interruptions, silence loops with no escalation, and transfers that silently
drop callers. I catch these before they reach real users.

## Services

- **AI Agent Conversation Audit** — run your chatbot through 80+ structured edge cases
- **Pre-Launch Voicebot QA Pass** — focused audit of IVR/voice call-control logic before launch
- **Multi-Channel Regression Testing** — automated test suites for WhatsApp / Messenger / Telnyx

---
*Both projects use mocked/sandbox data — no real client, company, or
production system is represented.*
