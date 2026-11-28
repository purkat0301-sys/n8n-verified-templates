#!/usr/bin/env bash
# Import every template into a throw-away n8n user folder using n8n's own CLI.
# This is the closest check to "does n8n accept this file?" that needs no UI.
#
#   N8N_BIN=n8n ./scripts/import_check.sh            # use an installed n8n
#   ./scripts/import_check.sh                         # falls back to: npx --yes n8n@<tested version>
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION="$(python3 -c 'import json;print(json.load(open("templates.json"))["n8nVersionsTested"][0])')"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export N8N_USER_FOLDER="$TMP" N8N_DIAGNOSTICS_ENABLED=false N8N_VERSION_NOTIFICATIONS_ENABLED=false
if [ -n "${N8N_BIN:-}" ]; then RUN=("$N8N_BIN"); else RUN=(npx --yes "n8n@${VERSION}"); fi
echo "n8n under test: $("${RUN[@]}" --version) (templates tested on ${VERSION})"
fail=0
for f in templates/*/workflow.json; do
  if out="$("${RUN[@]}" import:workflow --input="$f" 2>&1)" && grep -q "Successfully imported 1 workflow" <<<"$out"; then
    echo "imported: $f"
  else
    echo "FAILED:   $f"; echo "$out" | tail -5; fail=1
  fi
done
exit $fail
