# Lead intake: validate, dedupe, score

Validates, dedupes and scores website leads into Google Sheets, e-mails an alert for new hot leads, and has a rescue path so a failed save never loses a lead.

Tested on **n8n 2.49.8** (self-hosted, npm). 23 nodes (17 working + 6 sticky notes). Headers: [`leads-sheet-headers.csv`](leads-sheet-headers.csv), [`needs-review-sheet-headers.csv`](needs-review-sheet-headers.csv). No AI model, no paid API.
<!-- imports-on:start -->Known to import on: n8n 2.49.8 (2026-11-30), n8n 2.48.8 (2026-11-30), with the n8n CLI (`import:workflow`); execution was tested only on the version above.<!-- imports-on:end -->

## What it does
Webhook (JSON or form) -> clean and validate (name, e-mail format, honeypot field `hp`) -> rule-based score 0-100 (business e-mail +30, company +15, phone +10, message of 50+ characters +15, intent words +30; thresholds, words and the free-mail list are editable in **Settings**):
- invalid -> `Needs review` tab and HTTP 422 with reasons,
- new e-mail -> new row; known e-mail -> row updated (submission count, highest score, last_seen),
- e-mail alert only for a new hot lead, or a repeat that *becomes* hot (no duplicate alerts),
- Google Sheets failure after 3 tries -> e-mail with the full lead (HTTP 202),
- formula-injection guard on all visitor text.

## Setup
Google Sheets and SMTP credentials -> create the `Leads` and `Needs review` tabs with the header files -> pick the spreadsheet in the Sheets nodes -> edit **Settings** (alert address, thresholds) -> activate -> POST a test lead to the production webhook.

## Limitations
- Rule-based scoring only.
- Lookup-then-write is not atomic: two simultaneous first submissions from one e-mail may create two rows (not tested).
- Browser forms on another domain need *Allowed Origins* on the Webhook node (not tested).

## Overlap with existing public templates
Lead intake is a crowded area: #20806, #20541, #8370 and #11233 are related. The distinguishing parts here are the rescue path, the "became hot" alert rule and the Needs-review tab.

## Test evidence
[`docs/test-evidence/lead-intake-scoring.txt`](../../docs/test-evidence/lead-intake-scoring.txt): 8 cases. Google Sheets (local mock) and SMTP (local sink) were **not** real services.
