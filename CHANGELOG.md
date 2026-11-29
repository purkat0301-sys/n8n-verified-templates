# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/). Dates are Asia/Shanghai.

## [Unreleased]

### Changed
- CI: GitHub Actions are pinned to commit SHAs, and third-party Python packages are installed with `constraints-ci.txt` (exact versions, regenerated with `uv pip compile`). No code change.

## [0.1.0] - unreleased

### Added
- Three templates, each tested on n8n 2.49.8: `workflow-health-monitor`, `gumroad-sales-ledger`, `lead-intake-scoring`.
- `templates.json` manifest generated from the files on disk (`scripts/build_manifest.py`).
- `scripts/validate.py`: static checks, including version stamp and manifest/README count agreement.
- `scripts/import_check.sh`: imports every template with the n8n CLI.
- Test logs under `docs/test-evidence/`.
- GitHub Actions: validate + tests on push/PR, weekly n8n import check.
