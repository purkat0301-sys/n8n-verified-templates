import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import lib  # noqa: E402
import validate  # noqa: E402
import build_manifest  # noqa: E402


@pytest.fixture()
def repo(tmp_path):
    for name in ("templates", "docs"):
        shutil.copytree(ROOT / name, tmp_path / name)
    for name in ("README.md", "templates.json"):
        shutil.copy(ROOT / name, tmp_path / name)
    return tmp_path


def wf_path(repo, slug="gumroad-sales-ledger"):
    return repo / "templates" / slug / "workflow.json"


def edit(repo, fn, slug="gumroad-sales-ledger"):
    p = wf_path(repo, slug)
    wf = json.loads(p.read_text())
    fn(wf)
    p.write_text(json.dumps(wf, indent=2))


def test_repo_as_shipped_is_valid():
    assert validate.validate(ROOT) == []


def test_three_templates_all_stamped():
    m = lib.build_manifest(ROOT)
    assert m["templateCount"] == 3
    assert m["n8nVersionsTested"] == ["2.49.8"]
    assert all(t["n8nVersionTested"] == "2.49.8" for t in m["templates"])


def test_manifest_counts_match_files():
    m = lib.build_manifest(ROOT)
    for t in m["templates"]:
        wf = json.loads((ROOT / "templates" / t["slug"] / "workflow.json").read_text())
        assert t["workingNodes"] + t["stickyNotes"] == len(wf["nodes"])


def test_missing_version_is_caught(repo):
    edit(repo, lambda wf: wf["meta"].pop("testedN8nVersion"))
    assert any("testedN8nVersion" in e for e in validate.validate(repo))


def test_credential_id_is_caught(repo):
    def add(wf):
        node = next(n for n in wf["nodes"] if n["type"] != "n8n-nodes-base.stickyNote")
        node["credentials"] = {"telegramApi": {"id": "abc123", "name": "x"}}
    edit(repo, add)
    assert any("credential id" in e for e in validate.validate(repo))


def test_pindata_is_caught(repo):
    edit(repo, lambda wf: wf.update(pinData={"a": [{"json": {}}]}))
    assert any("pinData" in e for e in validate.validate(repo))


def test_active_true_is_caught(repo):
    edit(repo, lambda wf: wf.update(active=True))
    assert any("'active'" in e for e in validate.validate(repo))


def test_token_like_string_is_caught(repo):
    token = "123456789:" + "A" * 35
    def add(wf):
        node = next(n for n in wf["nodes"] if n["type"] != "n8n-nodes-base.stickyNote")
        node["notes"] = token
    edit(repo, add)
    assert any("telegram bot token" in e for e in validate.validate(repo))


def test_real_email_is_caught_but_example_is_not(repo):
    def add(wf):
        node = next(n for n in wf["nodes"] if n["type"] != "n8n-nodes-base.stickyNote")
        node["notes"] = "ok@example.com and someone@gmail.com"
    edit(repo, add)
    errs = validate.validate(repo)
    assert any("someone@gmail.com" in e for e in errs)
    assert not any("ok@example.com" in e for e in errs)


def test_broken_connection_is_caught(repo):
    def add(wf):
        src = next(iter(wf["connections"]))
        wf["connections"][src]["main"][0].append({"node": "No Such Node", "type": "main", "index": 0})
    edit(repo, add)
    assert any("unknown node 'No Such Node'" in e for e in validate.validate(repo))


def test_non_core_node_is_caught(repo):
    def add(wf):
        node = next(n for n in wf["nodes"] if n["type"] != "n8n-nodes-base.stickyNote")
        node["type"] = "n8n-nodes-community.thing"
    edit(repo, add)
    assert any("non-core" in e for e in validate.validate(repo))


def test_short_overview_sticky_is_caught(repo):
    def add(wf):
        stickies = [n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.stickyNote"]
        min(stickies, key=lambda n: (n["position"][0], n["position"][1]))["parameters"]["content"] = "too short"
    edit(repo, add)
    assert any("overview sticky" in e for e in validate.validate(repo))


def test_stale_manifest_count_is_caught(repo):
    shutil.rmtree(repo / "templates" / "lead-intake-scoring")
    (repo / "docs" / "test-evidence" / "lead-intake-scoring.txt").unlink()
    errs = validate.validate(repo)
    assert any("says 3 templates but 2 exist" in e for e in errs)
    assert any("README.md lists 3" in e for e in errs)


def test_missing_evidence_is_caught(repo):
    (repo / "docs" / "test-evidence" / "gumroad-sales-ledger.txt").unlink()
    assert any("missing test evidence" in e for e in validate.validate(repo))


def test_build_manifest_check_cli():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_manifest.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_render_readme_is_idempotent():
    m = lib.build_manifest(ROOT)
    once = build_manifest.render_readme((ROOT / "README.md").read_text(), m)
    assert build_manifest.render_readme(once, m) == once
