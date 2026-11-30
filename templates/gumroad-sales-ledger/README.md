# Gumroad sales ledger

Logs Gumroad sales and refunds to Google Sheets and sends a Telegram alert. Signature-checked and duplicate-safe.

Tested on **n8n 2.49.8** (self-hosted, npm). 18 nodes (13 working + 5 sticky notes). Sheet headers: [`sales-sheet-headers.csv`](sales-sheet-headers.csv).
<!-- imports-on:start -->Known to import on: n8n 2.49.8 (2026-11-30), n8n 2.48.8 (2026-11-30), with the n8n CLI (`import:workflow`); execution was tested only on the version above.<!-- imports-on:end -->

## What it does
Gumroad **Ping** (POST, form-encoded) -> verifies `X-Gumroad-Signature` (HMAC-SHA256 of `t + "." + raw body`, 5-minute replay window, per https://gumroad.com/ping , read 2026-11-29) -> one sheet row per ping, key `sale_id:resource_name`:
- redelivered pings are skipped (Gumroad delivers at least once),
- a refund that arrives before its sale is still logged (order is not guaranteed),
- refunds are stored as negative amounts, so `=SUM(net_usd)` is net revenue,
- buyer-controlled text starting with `= + - @` is neutralised (no formula injection),
- one Telegram alert per new sale or refund (e-mail partly masked); a failed sheet write sends a Telegram warning with the sale details.
Rejected pings (bad or missing signature, stale, unsupported `resource_name`) show up as green "Ignore rejected ping" executions.

## Setup
Gumroad Settings -> Advanced: Ping URL = the production webhook URL, turn on ping signing, copy the secret -> create a `Sales` tab with the headers -> Google Sheets and Telegram credentials, pick the spreadsheet in both Sheets nodes -> paste the secret and chat ID in **Settings** -> activate -> use Gumroad's "Send test ping".

## Limitations
- The signing secret has to be pasted into the Settings node (n8n cannot read a credential inside a Code or Crypto node). **Do not share the workflow after pasting it.**
- **Rotating the signing secret**: Gumroad applies a new secret immediately, so paste it into **Settings** right after rotating. This workflow answers every ping with 200 as soon as it arrives, so Gumroad does not retry a ping that failed the signature check here; sales that arrive while the two secrets differ are not logged. Add them by hand from your Gumroad dashboard. (Gumroad's docs also note that a 4xx response is not retried: https://gumroad.com/ping, read 2026-11-29.)
- Only `sale` and `refund` pings are logged; disputes and others are ignored.
- Refund rows record the refunded amount; Gumroad fee handling on refunds is not modelled.
- Amounts are USD cents per Gumroad's docs; no currency column.
- Two simultaneous identical pings could both pass the lookup (tiny race); not tested.

## Overlap with existing public templates
#21220 (unified Gumroad and Payhip sheet, no signature check, no alert) and #3715 / #3676 (Gumroad trigger to Beehiiv or MailerLite plus Sheets) are related. This one adds the signature and replay check, order-safe logging, alerts and a failure warning.

## Test evidence
[`docs/test-evidence/gumroad-sales-ledger.txt`](../../docs/test-evidence/gumroad-sales-ledger.txt): 11 cases. Google Sheets (local HTTPS mock of the v4 API) and Telegram (local mock) were **not** real services.
