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
from lib import (IMPORTS_END, IMPORTS_START, MANIFEST, ROOT, build_manifest, imports_line,  # noqa: E402
                 load_import_matrix, readme_table, template_dirs)

START = "<!-- templates-table:start -->"
END = "<!-- templates-table:end -->"


def render_readme(readme: str, manifest: dict) -> str:
    block = f"{START}\n<!-- template-count: {manifest['templateCount']} -->\n{readme_table(manifest)}\n{END}"
    if START in readme and END in readme:
        return re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _m: block, readme, flags=re.S)
    raise SystemExit("README.md is missing the templates-table markers")


def render_template_readme(text: str, line: str, slug: str) -> str:
    if IMPORTS_START in text and IMPORTS_END in text:
        return re.sub(re.escape(IMPORTS_START) + r".*?" + re.escape(IMPORTS_END), lambda _m: line, text, flags=re.S)
    raise SystemExit(f"templates/{slug}/README.md is missing the imports-on markers")


def template_readmes() -> dict[Path, str]:
    """{path: wanted text} for every template README."""
    matrix = load_import_matrix(ROOT)
    out = {}
    for d in template_dirs(ROOT):
        p = d / "README.md"
        out[p] = render_template_readme(p.read_text(encoding="utf-8"), imports_line(matrix, d.name), d.name)
    return out


def main(argv: list[str]) -> int:
    manifest = build_manifest()
    readmes = template_readmes()
    manifest_text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    readme_path = ROOT / "README.md"
    new_readme = render_readme(readme_path.read_text(encoding="utf-8"), manifest)
    if "--check" in argv:
        problems = []
        if not (ROOT / MANIFEST).exists() or (ROOT / MANIFEST).read_text(encoding="utf-8") != manifest_text:
            problems.append(f"{MANIFEST} is out of date")
        if readme_path.read_text(encoding="utf-8") != new_readme:
            problems.append("README.md table is out of date")
        for p, text in readmes.items():
            if p.read_text(encoding="utf-8") != text:
                problems.append(f"{p.relative_to(ROOT)}: 'Known to import on' line is out of date")
        for p in problems:
            print("FAIL:", p)
        if problems:
            print("Run: python scripts/build_manifest.py")
            return 1
        print(f"OK: manifest and README agree ({manifest['templateCount']} templates)")
        return 0
    (ROOT / MANIFEST).write_text(manifest_text, encoding="utf-8")
    readme_path.write_text(new_readme, encoding="utf-8")
    for p, text in readmes.items():
        p.write_text(text, encoding="utf-8")
    print(f"wrote {MANIFEST} and README table ({manifest['templateCount']} templates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
