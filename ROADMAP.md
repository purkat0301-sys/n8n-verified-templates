# Roadmap

A weekly update is the goal; each week ships something users can see. Plans can change, and nothing below is promised until it appears in the CHANGELOG.

## Week 1 - foundation (v0.1.0)
Publish the repo, three templates, validator, manifest, CI. Open "template requests" as GitHub issues.

## Week 2 - tested-version matrix (shipped in 0.2.0, 2026-11-30)
Run `import_check.sh` against two n8n versions (current and one older minor) in CI; record the result per template in `templates.json`. Add a "Known to import on" line to each template README.

## Week 3 - two new templates from real requests
Pick the two most-upvoted requests (issues or n8n community threads), build them to the same standard: Settings node, sticky notes, test log, mocks.

## Week 4 - quality of life
`scripts/new_template.py` scaffold (folder, template.json, README skeleton). A `docs/credential-setup.md` with Telegram, Google Sheets and SMTP setup steps checked against the docs of the day. Review issues, then release 0.2.0.

## Later (unscheduled)
Error-path tests for each template as runnable scripts; a Cloud-compatibility note once someone with a Cloud account can verify it.
