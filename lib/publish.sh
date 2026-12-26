#!/bin/bash
# Put everything online: switch the page on, upload every video not yet stored, push the records. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=$(git remote get-url origin | sed -E 's#.*github.com[:/]##; s#\.git$##')
gh api "repos/$REPO/pages" --silent 2>/dev/null || gh api -X POST "repos/$REPO/pages" -f build_type=workflow --jq .html_url
push() { git fetch -q origin main; git merge -q --no-edit origin/main; git push origin HEAD:main; }
push
for c in channels/*/; do
  c=$(basename "$c")
  python3 lib/reel_lib.py store --channel "$c" --jobs 3 --commit | sed -n '/"errors"/,$p' || echo "$c: some videos failed; run this again"
  push
done
python3 lib/reel_lib.py check
