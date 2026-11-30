# Workflow health monitor

Alerts on failed n8n workflows, catches workflows that silently stopped running, and sends a daily Telegram digest.

Tested on **n8n 2.49.8** (self-hosted, npm). 16 nodes (11 working + 5 sticky notes).
<!-- imports-on:start -->Known to import on: n8n 2.49.8 (2026-11-30), n8n 2.48.8 (2026-11-30), with the n8n CLI (`import:workflow`); execution was tested only on the version above.<!-- imports-on:end -->

## What it does
1. **Instant failure alert**: Error Trigger -> Telegram message with workflow, failed node, error and execution link.
2. **Daily watchdog** (08:00): reads the last 100 executions of each watched workflow through the n8n API and labels it
   `SILENT` (nothing *started* within its own `maxSilentHours`), `FAILING` (latest run failed), `WARNING` (failures in the last 24 h, latest ok) or `OK`.
   `maxSilentHours` is per workflow, so a weekly job (170 h) is told apart from a dead trigger.
3. One digest message. `send_digest_when_healthy=false` mutes all-green days.

## Setup
Telegram bot credential + n8n API credential (Settings -> n8n API) -> edit the **Settings** node (chat ID, watchlist, options) -> activate this workflow -> in each monitored workflow set *Error workflow* to this one -> run the daily branch once to preview.

## Why it exists
Questions this answers on the n8n community forum (read 2026-11-29): https://community.n8n.io/t/316953 , https://community.n8n.io/t/308805 , https://community.n8n.io/t/311168 .

## Limitations
- Needs n8n public-API access (self-hosted: yes; check your Cloud plan).
- Watched workflows must save executions, otherwise they look silent (the report says so).
- Counts are capped at the newest 100 executions per workflow ("100+").
- n8n only lets an *activated* workflow be chosen as Error workflow (seen on 2.49.8).
- Manual runs of the monitor do not fire its own error workflow; not tested.

## Overlap with existing public templates
Library templates #22417 (Slack, e-mail and Sheets monitor) and #17475 (alert only) cover related ground. This one is Telegram-only, needs no extra services, and adds per-workflow silence windows plus a digest.

## Test evidence
[`docs/test-evidence/workflow-health-monitor.txt`](../../docs/test-evidence/workflow-health-monitor.txt). Telegram was a local mock; the n8n API calls ran against a real local n8n.
