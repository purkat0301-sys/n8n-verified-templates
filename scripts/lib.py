"""Shared helpers for the manifest builder and the validator (stdlib only)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = "templates"
MANIFEST = "templates.json"
README_MARK = "<!-- template-count:"
IMPORT_MATRIX = "docs/test-evidence/import-matrix.json"
IMPORTS_START = "<!-- imports-on:start -->"
IMPORTS_END = "<!-- imports-on:end -->"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def template_dirs(root: Path = ROOT) -> list[Path]:
    base = root / TEMPLATES
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def working_nodes(workflow: dict) -> list[dict]:
    return [n for n in workflow.get("nodes", []) if n.get("type") != "n8n-nodes-base.stickyNote"]


def credential_types(workflow: dict) -> list[str]:
    found: set[str] = set()
    for node in workflow.get("nodes", []):
        found.update((node.get("credentials") or {}).keys())
    return sorted(found)


def load_import_matrix(root: Path = ROOT) -> dict:
    path = root / IMPORT_MATRIX
    return load_json(path) if path.exists() else {"versions": {}}


def imports_on(matrix: dict, slug: str) -> list[str]:
    """n8n versions whose recorded CLI import of this template succeeded, newest first."""
    return [v for v, run in matrix.get("versions", {}).items() if run.get("results", {}).get(slug) == "imported"]


def imports_line(matrix: dict, slug: str) -> str:
    versions = imports_on(matrix, slug)
    if not versions:
        return f"{IMPORTS_START}Known to import on: not checked yet.{IMPORTS_END}"
    shown = ", ".join(f"n8n {v} ({matrix['versions'][v]['checked']})" for v in versions)
    return (f"{IMPORTS_START}Known to import on: {shown}, with the n8n CLI (`import:workflow`); "
            f"execution was tested only on the version above.{IMPORTS_END}")


def build_manifest(root: Path = ROOT) -> dict:
    """Derive the manifest from the files on disk, so counts cannot drift."""
    entries = []
    versions = set()
    matrix = load_import_matrix(root)
    for d in template_dirs(root):
        wf_path = d / "workflow.json"
        wf = load_json(wf_path)
        info = load_json(d / "template.json")
        version = (wf.get("meta") or {}).get("testedN8nVersion")
        versions.add(version)
        entries.append({
            "slug": d.name,
            "title": info["title"],
            "summary": info["summary"],
            "trigger": info["trigger"],
            "services": info["services"],
            "n8nVersionTested": version,
            "importsOn": imports_on(matrix, d.name),
            "workingNodes": len(working_nodes(wf)),
            "stickyNotes": len(wf["nodes"]) - len(working_nodes(wf)),
            "credentialTypes": credential_types(wf),
            "nodeTypes": sorted({n["type"] for n in working_nodes(wf)}),
            "tested": info["tested"],
            "evidence": f"docs/test-evidence/{d.name}.txt",
            "workflowSha256": sha256_file(wf_path),
        })
    return {
        "schema": 1,
        "templateCount": len(entries),
        "n8nVersionsTested": sorted(v for v in versions if v),
        "n8nImportMatrix": list(matrix.get("versions", {})),
        "templates": entries,
    }


def readme_table(manifest: dict) -> str:
    rows = ["| Template | Trigger | Needs | n8n tested | Imports on | Working nodes | Test cases |", "|---|---|---|---|---|---|---|"]
    for t in manifest["templates"]:
        rows.append(
            f"| [{t['title']}](templates/{t['slug']}/) | {t['trigger']} | {', '.join(t['services'])} "
            f"| {t['n8nVersionTested']} | {', '.join(t['importsOn']) or '-'} | {t['workingNodes']} | {t['tested']['cases']} |"
        )
    return "\n".join(rows)
