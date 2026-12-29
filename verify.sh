#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -B -m unittest discover -s tests -v
(cd dist && shasum -a 256 -c SHA256SUMS)
PSTACK_DSH_INTEGRATION=1 node --test tests/dsh.test.mjs
node dist/dsh/dsh.mjs verify
node tests/probe_presets.mjs dist/dsh
for path in dist/antigravity dist/pstack-antigravity-*.zip; do
  agy plugin validate "$path" --strict --json | python3 -c '
import json,sys
report = json.load(sys.stdin)
print(report["name"], report["components"], report["findings"])
assert report["components"]["agents"] == 2
assert report["components"]["skills"] == 60
assert not report["findings"]
'
done
