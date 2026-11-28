# n8n-verified-templates

A small set of importable **n8n workflow templates** where every claim is checkable: each file records the n8n version it was tested on, ships with its test log, and a script fails the build if the template count, the manifest or the README disagree.

Inspired by the large community n8n workflow collections on GitHub, whose usual problems are missing version info and counts that drift out of date. This repo is a clean-room project: all workflows, scripts and tests here are new work, and no files were copied from those collections.

## Templates

<!-- templates-table:start -->
<!-- template-count: 3 -->
| Template | Trigger | Needs | n8n tested | Working nodes | Test cases |
|---|---|---|---|---|---|
| [Log Gumroad sales and refunds to Google Sheets with a Telegram alert](templates/gumroad-sales-ledger/) | Webhook (Gumroad Ping) | Gumroad, Google Sheets, Telegram | 2.49.8 | 13 | 11 |
| [Validate, dedupe and score website leads into Google Sheets with email alerts](templates/lead-intake-scoring/) | Webhook (JSON or form) | Google Sheets, SMTP e-mail | 2.49.8 | 17 | 8 |
| [Alert on failed n8n workflows, catch silent stalls, daily Telegram digest](templates/workflow-health-monitor/) | Error Trigger + Schedule Trigger | Telegram, n8n API | 2.49.8 | 11 | 5 |
<!-- templates-table:end -->

Every row links to a folder with its own README (what it does, setup, limitations, overlap with existing templates). Machine-readable list: [`templates.json`](templates.json).

## Import

1. Open the template's `workflow.json` and copy the raw JSON, or download it.
2. In n8n: **Workflows -> Import from file** (or paste the JSON onto the canvas).
3. Create the credentials its sticky note asks for, edit the **Settings** node, then activate.

Templates ship with no credential IDs and `active: false`, so importing never starts anything.

## What "verified" means here (and what it doesn't)

- Imported with n8n's own CLI (`n8n import:workflow`) on the stamped version: `scripts/import_check.sh`.
- Executed on a real local n8n of that version. The test logs are in [`docs/test-evidence/`](docs/test-evidence/).
- Third-party services (Telegram, Google Sheets, SMTP) were replaced by **local mocks**. Nothing has been tested against live Google or Telegram accounts, and nothing was tested on n8n Cloud.
- Static checks in `scripts/validate.py`: no credential IDs, no pinned data, no token-like strings, no real e-mail addresses, core nodes only, sticky-note rules, a tested version on every workflow, manifest and README counts match the folders.
- It is not a security audit. Read a workflow before you run it with your credentials.

## Checks

```bash
python scripts/validate.py          # static checks, stdlib only
python scripts/build_manifest.py    # rebuild templates.json + README table after changing a template
python -m pytest                    # tests for the validator and manifest
./scripts/import_check.sh           # real import into a throw-away n8n (needs Node + npx, or N8N_BIN=...)
```

CI (GitHub Actions) runs the first three on every push and pull request; the n8n import job runs weekly and on demand.

## Adding a template

See [CONTRIBUTING.md](CONTRIBUTING.md). Short version: a folder under `templates/` with `workflow.json`, `template.json`, `README.md` and a test log, then `python scripts/build_manifest.py`.

## Related

Free and paid products from the same author: Gumroad https://purkat.gumroad.com (invoice, bank-statement and trade-cost tools).

## License

MIT. See [LICENSE](LICENSE). n8n is a trademark of its owner; this project is not affiliated with n8n GmbH.
