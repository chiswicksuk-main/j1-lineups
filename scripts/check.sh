#!/bin/bash
# Checks for any AI session. Used by the Claude stop hook and by hand. Nothing to install.
# Optional argument: the commit to compare with (default origin/HEAD).
cd "$(dirname "$0")/.." || exit 1
failed=()
python3 scripts/check_rules.py "$@" || failed+=("availability log is append only")

# Rebuild in a scratch copy, because build.py stamps the time into changes.md
gw=$(printf 'gw%02d' "$((10#$(tr -dc 0-9 < gw/CURRENT)))")
tmp=$(mktemp -d); cp -r data gw scripts "$tmp"/
if (cd "$tmp" && python3 scripts/build.py > build.log 2>&1); then
  if ! cmp -s "gw/$gw/final.csv" "$tmp/gw/$gw/final.csv"; then
    echo "gw/$gw/final.csv is out of date. Run: python scripts/build.py"
    failed+=("final.csv is current")
  fi
else
  tail -n 20 "$tmp/build.log"; failed+=("build")
fi
rm -rf "$tmp"

if [ ${#failed[@]} -gt 0 ]; then printf 'FAILED: %s\n' "${failed[@]}"; exit 1; fi
echo "All checks passed"
