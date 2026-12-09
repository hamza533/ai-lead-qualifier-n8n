# Case study: LeadPilot AI Lead Qualifier

**An n8n agent that researches, scores and drafts a reply for every new lead within minutes, with a person approving every email in Slack.**

Portfolio project · designed and built by Hamza Alam Khan with an AI-assisted workflow (Claude Code) · Nov 2026 · [README](../README.md) · [Spot-check results](../eval/results-spotcheck.md) · [Architecture](architecture.md)

## The problem

B2B service businesses get inbound leads from their website and form tools. Each one waits hours while someone looks up the company, judges the fit and writes an email. Good leads go cold and the CRM ends up inconsistent.

## What I built

A set of n8n workflows a client can read and change without a developer. A lead arrives from a hosted form or any form tool's signed webhook. It is checked for spam and duplicates; the company is researched on the web; Gemini builds a profile where every fact cites a page that was actually read; the lead is scored against the client's ideal-customer profile; and a reply is drafted in the client's style. The sales team approves, edits or rejects it in Slack. The email is then sent, HubSpot is updated (contact, company, score, research note, follow-up task), and cold leads go to a daily digest.

## Key decisions

- **The model rates, code scores.** Gemini rates each criterion 0–3 with a reason; a Code node computes the 0–100 score and tier from the client's weights, so the total is deterministic and auditable.
- **Facts must cite read pages.** A code check drops any fact whose source wasn't actually read, and flags unsupported figures or forbidden claims in drafts.
- **n8n so the client owns the flow**, self-hosted so lead data stays on their servers.
- **A Postgres ledger** for 24-hour idempotency, recoverable statuses and retention, so any failed lead can be replayed with one call.
- **A dry-run mode** that runs the whole pipeline without sending, posting or writing anything.

## Challenges

- **Gemini's free tier allowed about 5 leads a day**, so the full 30-lead evaluation was replaced by a real-key spot check, with the harness verified against mocks in CI.
- **Partial failures** (email sent but CRM not updated) led to a resumable finish step that only redoes what didn't happen.

## Results

- Real-key spot check: 5/5 hot leads scored hot (93–100); 9/9 factual claims in 3 drafts traced to the lead's message or a cited source
- Median 81 s from submission to the Slack approval request (mostly model latency)
- About $0.026 per lead at paid-tier prices
- In CI, against mocks of every service: unsigned or tampered webhooks rejected, duplicates ignored, the score always matches an independent implementation on 300 seeded cases, and every approval path ends with the right email, HubSpot and Slack state

## Stack

n8n (self-hosted, Postgres, task runners), Gemini, Tavily, Slack, HubSpot CRM, SMTP, PostgreSQL, pytest with mock services, Azure Container Apps in n8n queue mode (Bicep).

## Limits and next steps

The full 30-lead evaluation needs a paid Gemini tier; no always-on public demo (n8n's licence doesn't allow hosting clients' workflows as a service); one CRM, isolated in a sub-workflow so another is a small change.
