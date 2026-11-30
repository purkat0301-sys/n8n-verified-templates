> **Tired of n8n templates that fail on import, need nodes you do not have, or never say which n8n version they were built for? Start here.**
> Every workflow in this repo is version-stamped, imported with n8n's own CLI, executed on a real n8n, and shipped with its test log.

<div align="center">

# n8n-verified-templates

**A small collection of n8n workflows where every claim is checkable.**

[![CI](https://github.com/purkat0301-sys/n8n-verified-templates/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/n8n-verified-templates/actions/workflows/ci.yml)
[![n8n import](https://github.com/purkat0301-sys/n8n-verified-templates/actions/workflows/n8n-import.yml/badge.svg)](https://github.com/purkat0301-sys/n8n-verified-templates/actions/workflows/n8n-import.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![n8n tested 2.49.8](https://img.shields.io/badge/n8n%20tested-2.49.8-EA4B71.svg)](templates.json)

<img src="docs/img/gumroad-sales-ledger.png" alt="Gumroad sales ledger workflow diagram" width="900">

<sub>Diagram rendered directly from <a href="templates/gumroad-sales-ledger/workflow.json">templates/gumroad-sales-ledger/workflow.json</a>.</sub>

</div>

---

## Why

Big template dumps are great for ideas, but in practice many files have no n8n version, use community nodes you do not have, or the advertised count does not match the files.
This repo goes the other way: **few templates, each one proven**.

## Features

- 🏷️ **Version-stamped**: every workflow records the n8n version it was tested on
- 📥 **Real import check on two n8n versions**: `n8n import:workflow` on the tested version and one older minor (the *Imports on* column), in CI every week and on every template change
- 🧪 **Real execution**: run on a local n8n; logs are in [`docs/test-evidence/`](docs/test-evidence/)
- 🧱 **Core nodes only**: no community packages to install
- 🔐 **Safe to import**: no credential IDs, no pinned data, no tokens, `active: false`
- 📋 **Machine-readable manifest** ([`templates.json`](templates.json)) and a README table that CI keeps in sync with the folders

## Templates

<!-- templates-table:start -->
<!-- template-count: 3 -->
| Template | Trigger | Needs | n8n tested | Imports on | Working nodes | Test cases |
|---|---|---|---|---|---|---|
| [Log Gumroad sales and refunds to Google Sheets with a Telegram alert](templates/gumroad-sales-ledger/) | Webhook (Gumroad Ping) | Gumroad, Google Sheets, Telegram | 2.49.8 | 2.49.8, 2.48.8 | 13 | 11 |
| [Validate, dedupe and score website leads into Google Sheets with email alerts](templates/lead-intake-scoring/) | Webhook (JSON or form) | Google Sheets, SMTP e-mail | 2.49.8 | 2.49.8, 2.48.8 | 17 | 8 |
| [Alert on failed n8n workflows, catch silent stalls, daily Telegram digest](templates/workflow-health-monitor/) | Error Trigger + Schedule Trigger | Telegram, n8n API | 2.49.8 | 2.49.8, 2.48.8 | 11 | 5 |
<!-- templates-table:end -->

<details>
<summary>More workflow diagrams</summary>

<img src="docs/img/lead-intake-scoring.png" alt="Lead intake and scoring workflow" width="900">

<img src="docs/img/workflow-health-monitor.png" alt="Workflow health monitor" width="900">

</details>

## Quick start

1. Open a template folder and download its `workflow.json`.
2. In n8n: **Workflows → Import from file**.
3. Create the credentials named in the sticky note, edit the **Settings** node, then activate.

## How it works

```mermaid
flowchart LR
    A[templates/&lt;slug&gt;/workflow.json] --> B[validate.py<br/>static rules]
    B --> C[build_manifest.py<br/>templates.json + README table]
    A --> D[import_check.sh<br/>n8n import:workflow]
    A --> E[local n8n run<br/>with service mocks]
    E --> F[docs/test-evidence/*.txt]
    B & C & D --> G[GitHub Actions]
```

**What "verified" means here, and what it does not:**

- ✅ Imported with n8n's CLI on the stamped version, and executed on a real local n8n of that version.
- ✅ Static checks: no credential IDs, no pinned data, no token-like strings, no real e-mail addresses, core nodes only, sticky-note rules, counts match.
- ⚠️ Third-party services (Telegram, Google Sheets, SMTP) were replaced by **local mocks**. Nothing was tested against live accounts or n8n Cloud.
- ⚠️ It is not a security audit. Read a workflow before you run it with your credentials.

## Compared with large template collections

Inspired by community collections such as [Zie619/n8n-workflows](https://github.com/Zie619/n8n-workflows) (MIT) and the issues raised there about missing n8n versions ([#189](https://github.com/Zie619/n8n-workflows/issues/189)) and template counts that do not match the files ([#154](https://github.com/Zie619/n8n-workflows/issues/154)). All workflows, scripts and tests here are new work; no files were copied.

| | n8n-verified-templates | Large community collections |
|---|---|---|
| Number of workflows | 3 (growing weekly) | thousands |
| n8n version per workflow | ✅ stamped and tested | often missing (#189) |
| Import tested in CI | ✅ weekly + on change | see project |
| Execution evidence | ✅ test logs | see project |
| Count / manifest consistency | ✅ enforced by CI | reported drift (#154) |
| Best for | production starting points | browsing ideas |

## Checks for contributors

```bash
python scripts/validate.py && python scripts/build_manifest.py --check && python -m pytest
```

`python scripts/import_matrix.py --version 2.48.8 --check` imports every template with that n8n version in throw-away user folders and compares the result with [`docs/test-evidence/import-matrix.json`](docs/test-evidence/import-matrix.json) (needs Node and npx; `--record` updates the file). Importing proves n8n accepts the file; it does not run the workflow. `./scripts/import_check.sh` still runs a quick import on the tested version.

## FAQ

**Does it work on n8n Cloud?** Probably, since only core nodes are used, but it was only tested on self-hosted n8n.

**Can I use these commercially?** Yes, MIT license.

**I need a different version of n8n.** Open an issue with the version; it can be added to the import matrix. Today: 2.49.8 and 2.48.8.

## Roadmap

See [ROADMAP.md](ROADMAP.md): two new templates from real requests, a template scaffold, and credential setup notes.

## Related tools

- [invoice-pdf-extractor](https://github.com/purkat0301-sys/invoice-pdf-extractor) and [recon-kit](https://github.com/purkat0301-sys/recon-kit): local invoice extraction and bank reconciliation that pair well with these workflows.
- Spreadsheet workbooks by the same author on [Gumroad](https://purkat.gumroad.com).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md): a folder under `templates/` with `workflow.json`, `template.json`, `README.md` and a test log, then `python scripts/build_manifest.py`.

## License

[MIT](LICENSE). n8n is a trademark of its owner; this project is not affiliated with n8n GmbH.
