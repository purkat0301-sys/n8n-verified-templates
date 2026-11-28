#!/usr/bin/env python3
"""Static validation of every template (stdlib only). Exit code 1 on any problem.

Checks: JSON shape, connections, no credential ids / pinned data / secrets /
real e-mail addresses, sticky-note rules, a tested n8n version on every
workflow, and that templates.json + README agree with the files on disk.
This does NOT replace opening the template in n8n; see scripts/import_check.sh.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import MANIFEST, ROOT, build_manifest, load_json, template_dirs, working_nodes  # noqa: E402

SECRET_PATTERNS = {
    "telegram bot token": re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"),
    "apify token": re.compile(r"apify_api_[A-Za-z0-9]+"),
    "github token": re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    "openai-style key": re.compile(r"\bsk-[A-Za-z0-9]{20,}"),
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "aws access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)")
SAFE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net")
PLACEHOLDER_OK = re.compile(r"(example|PASTE_|YOUR_|placeholder|\.test$)", re.I)
VERSION = re.compile(r"^\d+\.\d+\.\d+$")


def check_workflow(slug: str, wf: dict, text: str) -> list[str]:
    errors: list[str] = []
    add = lambda msg: errors.append(f"{slug}: {msg}")  # noqa: E731

    for key in ("name", "nodes", "connections"):
        if key not in wf:
            add(f"missing top-level key '{key}'")
    nodes = wf.get("nodes", [])
    names = [n.get("name") for n in nodes]
    if len(names) != len(set(names)):
        add("duplicate node names")
    if wf.get("active") is not False:
        add("'active' must be false so importing never starts a trigger")
    if wf.get("pinData"):
        add("pinData must be empty")
    for forbidden in ("id", "versionId", "shared", "tags"):
        if forbidden in wf:
            add(f"top-level '{forbidden}' must not be exported")

    meta = wf.get("meta") or {}
    version = meta.get("testedN8nVersion")
    if not version or not VERSION.match(str(version)):
        add("meta.testedN8nVersion is missing or not x.y.z")
    if meta.get("templateSlug") != slug:
        add("meta.templateSlug does not match the folder name")

    known = set(names)
    for src, outputs in (wf.get("connections") or {}).items():
        if src not in known:
            add(f"connection from unknown node '{src}'")
        for branch in outputs.get("main", []) or []:
            for link in branch or []:
                if link.get("node") not in known:
                    add(f"connection to unknown node '{link.get('node')}'")

    for node in nodes:
        ntype = node.get("type", "")
        if not ntype.startswith("n8n-nodes-base."):
            add(f"node '{node.get('name')}' uses non-core type '{ntype}'")
        for cred_type, cred in (node.get("credentials") or {}).items():
            if cred.get("id"):
                add(f"node '{node.get('name')}' has a credential id for {cred_type}")

    if not any(n.get("name") == "Settings" for n in nodes):
        add("no 'Settings' node: values to edit should live in one place")

    stickies = [n for n in nodes if n.get("type") == "n8n-nodes-base.stickyNote"]
    if not stickies:
        add("no sticky notes")
    else:
        overview = min(stickies, key=lambda n: (n["position"][0], n["position"][1]))
        words = len(overview["parameters"].get("content", "").split())
        if not 100 <= words <= 300:
            add(f"overview sticky has {words} words (expected 100-300)")
        content = overview["parameters"].get("content", "")
        for heading in ("How it works", "Setup", "Customization"):
            if heading not in content:
                add(f"overview sticky lacks a '{heading}' section")

    for label, rx in SECRET_PATTERNS.items():
        if rx.search(text):
            add(f"looks like a {label}")
    for match in EMAIL.finditer(text):
        domain = match.group(1).lower()
        if domain in SAFE_EMAIL_DOMAINS or PLACEHOLDER_OK.search(match.group(0)):
            continue
        add(f"real-looking e-mail address '{match.group(0)}'")
    return errors


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    dirs = template_dirs(root)
    if not dirs:
        return ["no templates found"]
    for d in dirs:
        for needed in ("workflow.json", "template.json", "README.md"):
            if not (d / needed).exists():
                errors.append(f"{d.name}: missing {needed}")
        evidence = root / "docs" / "test-evidence" / f"{d.name}.txt"
        if not evidence.exists():
            errors.append(f"{d.name}: missing test evidence {evidence.relative_to(root)}")
        wf_path = d / "workflow.json"
        if not wf_path.exists():
            continue
        try:
            wf = load_json(wf_path)
        except ValueError as exc:
            errors.append(f"{d.name}: workflow.json is not valid JSON ({exc})")
            continue
        errors += check_workflow(d.name, wf, wf_path.read_text(encoding="utf-8"))

    if errors:
        return errors

    manifest = build_manifest(root)
    manifest_path = root / MANIFEST
    if not manifest_path.exists():
        errors.append(f"{MANIFEST} is missing; run scripts/build_manifest.py")
    else:
        on_disk = load_json(manifest_path)
        if on_disk != manifest:
            if on_disk.get("templateCount") != manifest["templateCount"]:
                errors.append(
                    f"{MANIFEST} says {on_disk.get('templateCount')} templates but {manifest['templateCount']} exist"
                )
            errors.append(f"{MANIFEST} is out of date; run scripts/build_manifest.py")
    readme = (root / "README.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- template-count: (\d+) -->", readme)
    if not m:
        errors.append("README.md has no template-count marker")
    elif int(m.group(1)) != manifest["templateCount"]:
        errors.append(f"README.md lists {m.group(1)} templates but {manifest['templateCount']} exist")
    rows = [ln for ln in readme.splitlines() if ln.startswith("| [")]
    if len(rows) != manifest["templateCount"]:
        errors.append(f"README.md table has {len(rows)} rows but {manifest['templateCount']} templates exist")
    return errors


def main() -> int:
    errors = validate()
    if errors:
        for e in errors:
            print("FAIL:", e)
        print(f"{len(errors)} problem(s)")
        return 1
    manifest = build_manifest()
    versions = ", ".join(manifest["n8nVersionsTested"])
    print(f"OK: {manifest['templateCount']} templates validated (n8n tested: {versions})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
