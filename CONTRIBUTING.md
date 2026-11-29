# Contributing

Bug reports, template requests and new templates are welcome.

## New template checklist
1. `templates/<slug>/workflow.json`: exported with credentials **unselected**, no pinned data, `active: false`, core nodes only.
2. `meta.testedN8nVersion` (x.y.z) and `meta.templateSlug` (= folder name) in the JSON.
3. A **Settings** node holding everything a user edits, and sticky notes: an overview note of 100-300 words with *How it works*, *Setup* and *Customization* sections.
4. `template.json` (title, summary, trigger, services, what was real vs mocked, number of test cases), `README.md` (what it does, setup, honest limitations, overlap with existing templates).
5. `docs/test-evidence/<slug>.txt`: the real output of your test run.
6. `python scripts/build_manifest.py && python scripts/validate.py && python -m pytest`.

Write only what you actually ran. If something is untested, say so in the template README.

## Rules
- Your own work only; no copying from other collections. By contributing you agree to the MIT license.
- No secrets, no real people's e-mail addresses, no client data.

## Dependency pins

CI installs third-party packages with `constraints-ci.txt` and uses GitHub Actions pinned to commit SHAs. To refresh the pins, run `echo pytest > requirements.in && uv pip compile requirements.in --universal --python-version 3.10 -o constraints-ci.txt`, run the tests, and open a pull request.
