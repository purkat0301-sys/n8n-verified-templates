#!/usr/bin/env python3
"""Rebuild templates.json and the README table from the files on disk.

    python scripts/build_manifest.py          # write templates.json + README table
    python scripts/build_manifest.py --check  # fail if they are out of date (used in CI)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import MANIFEST, ROOT, build_manifest, readme_table  # noqa: E402

START = "<!-- templates-table:start -->"
END = "<!-- templates-table:end -->"


def render_readme(readme: str, manifest: dict) -> str:
    block = f"{START}\n<!-- template-count: {manifest['templateCount']} -->\n{readme_table(manifest)}\n{END}"
    if START in readme and END in readme:
        return re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _m: block, readme, flags=re.S)
    raise SystemExit("README.md is missing the templates-table markers")


def main(argv: list[str]) -> int:
    manifest = build_manifest()
    manifest_text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    readme_path = ROOT / "README.md"
    new_readme = render_readme(readme_path.read_text(encoding="utf-8"), manifest)
    if "--check" in argv:
        problems = []
        if not (ROOT / MANIFEST).exists() or (ROOT / MANIFEST).read_text(encoding="utf-8") != manifest_text:
            problems.append(f"{MANIFEST} is out of date")
        if readme_path.read_text(encoding="utf-8") != new_readme:
            problems.append("README.md table is out of date")
        for p in problems:
            print("FAIL:", p)
        if problems:
            print("Run: python scripts/build_manifest.py")
            return 1
        print(f"OK: manifest and README agree ({manifest['templateCount']} templates)")
        return 0
    (ROOT / MANIFEST).write_text(manifest_text, encoding="utf-8")
    readme_path.write_text(new_readme, encoding="utf-8")
    print(f"wrote {MANIFEST} and README table ({manifest['templateCount']} templates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
