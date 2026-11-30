# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/). Dates are Asia/Shanghai.

## [0.2.0] - 2026-11-30

### Added
- Tested-version matrix: `scripts/import_matrix.py` imports every template with a given n8n version (each in its own throw-away user folder) and records or checks the result in `docs/test-evidence/import-matrix.json`. Recorded on 2026-11-30: all 3 templates import on n8n 2.49.8 and 2.48.8.
- `templates.json` gains `importsOn` per template and `n8nImportMatrix`; the README table gains an *Imports on* column; each template README gains a "Known to import on" line. `build_manifest.py --check` keeps all three in sync with the matrix file.
- The `n8n-import` workflow runs as a matrix over both versions and fails if a result differs from the record.
- 5 new tests (21 in total).

Importing shows that n8n accepts a file; execution is still tested only on 2.49.8.

### Changed
- CI: GitHub Actions are pinned to commit SHAs, and third-party Python packages are installed with `constraints-ci.txt` (exact versions, regenerated with `uv pip compile`). No code change.

## [0.1.0] - 2026-11-29

### Added
- Three templates, each tested on n8n 2.49.8: `workflow-health-monitor`, `gumroad-sales-ledger`, `lead-intake-scoring`.
- `templates.json` manifest generated from the files on disk (`scripts/build_manifest.py`).
- `scripts/validate.py`: static checks, including version stamp and manifest/README count agreement.
- `scripts/import_check.sh`: imports every template with the n8n CLI.
- Test logs under `docs/test-evidence/`.
- GitHub Actions: validate + tests on push/PR, weekly n8n import check.
