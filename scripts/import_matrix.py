#!/usr/bin/env python3
"""Import every template with one n8n version and record (or check) the result.

    python scripts/import_matrix.py --version 2.48.8 --record   # run, then write the result
    python scripts/import_matrix.py --version 2.48.8 --check    # run, fail if it differs from the record (CI)

The n8n CLI is taken from N8N_BIN if set, else `npx --yes n8n@<version>`. Each
template is imported into its own throw-away n8n user folder. Results live in
docs/test-evidence/import-matrix.json; scripts/build_manifest.py copies them into
templates.json and each template README. Importing proves n8n accepts the file;
it does not run the workflow.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import IMPORT_MATRIX, ROOT, load_import_matrix, template_dirs  # noqa: E402

OK_TEXT = "Successfully imported 1 workflow"


def n8n_command(version: str) -> list[str]:
    return [os.environ["N8N_BIN"]] if os.environ.get("N8N_BIN") else ["npx", "--yes", f"n8n@{version}"]


def run_version(version: str, root: Path = ROOT, runner=subprocess.run) -> dict[str, str]:
    """Return {slug: "imported" | "failed"} for one n8n version."""
    cmd = n8n_command(version)
    got = runner(cmd + ["--version"], capture_output=True, text=True, timeout=900)
    reported = (got.stdout or "").strip().splitlines()[-1:] or ["?"]
    if reported[0] != version:
        raise SystemExit(f"asked for n8n {version} but the CLI reports {reported[0]!r}")
    results = {}
    for d in template_dirs(root):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, N8N_USER_FOLDER=home, N8N_DIAGNOSTICS_ENABLED="false",
                       N8N_VERSION_NOTIFICATIONS_ENABLED="false")
            out = runner(cmd + ["import:workflow", f"--input={d / 'workflow.json'}"], capture_output=True,
                         text=True, env=env, timeout=900)
        ok = out.returncode == 0 and OK_TEXT in (out.stdout or "") + (out.stderr or "")
        results[d.name] = "imported" if ok else "failed"
        print(f"{'imported' if ok else 'FAILED  '}  n8n {version}  {d.name}")
        if not ok:
            print(((out.stdout or "") + (out.stderr or ""))[-800:])
    return results


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True, help="n8n version, x.y.z")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--record", action="store_true", help="write the result to the import matrix")
    mode.add_argument("--check", action="store_true", help="fail if the result differs from the import matrix")
    a = ap.parse_args(argv)
    results = run_version(a.version)
    matrix = load_import_matrix(ROOT)
    if a.record:
        matrix.setdefault("versions", {})[a.version] = {"checked": dt.date.today().isoformat(), "results": results}
        matrix["versions"] = dict(sorted(matrix["versions"].items(), key=lambda kv: [int(x) for x in kv[0].split(".")],
                                         reverse=True))
        (ROOT / IMPORT_MATRIX).write_text(json.dumps(matrix, indent=2) + "\n", encoding="utf-8")
        print(f"recorded n8n {a.version} in {IMPORT_MATRIX}; now run scripts/build_manifest.py")
        return 0 if all(v == "imported" for v in results.values()) else 1
    recorded = (matrix.get("versions", {}).get(a.version) or {}).get("results")
    if recorded is None:
        print(f"FAIL: n8n {a.version} is not in {IMPORT_MATRIX}; run with --record first")
        return 1
    if recorded != results:
        print(f"FAIL: n8n {a.version} results differ from {IMPORT_MATRIX}: recorded {recorded}, got {results}")
        return 1
    print(f"OK: n8n {a.version} matches {IMPORT_MATRIX} ({len(results)} templates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
