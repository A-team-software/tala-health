#!/usr/bin/env bash
# The same tests as `make test`, in 3 groups at the same time. Needs about 2 GB of free memory.
# Ends with 0 only when every test that pytest lists ran without a failure.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)/backend"
logs=$(mktemp -d "${TMPDIR:-/tmp}/tala-tests-XXXXXX")
only="not model and not central"
slow=tests/api/test_hospital_server.py   # starts PostgreSQL again and again: almost half of the time

uv run --frozen pytest --collect-only -q -p no:cacheprovider -m "$only" >"$logs/list" || { cat "$logs/list"; exit 1; }
grep '^tests/.*::' "$logs/list" >"$logs/tests"
awk -v slow="$slow::" -v to="$logs/group" '{ print > (to (index($0, slow) == 1 ? 1 + n++ % 2 : 0)) }' "$logs/tests"

jobs=()
for list in "$logs"/group?; do
  uv run --frozen pytest -q -p no:cacheprovider -m "$only" "@$list" --junitxml="$list.xml" >"$list.log" 2>&1 &
  jobs+=($!)
done
failed=0
for job in "${jobs[@]}"; do wait "$job" || failed=1; done

count() { { cat "$logs"/group?.xml 2>/dev/null | grep -o "<$1 " || true; } | wc -l | tr -d ' '; }
for list in "$logs"/group?; do tail -n 1 "$list.log"; done
grep -hE '^(FAILED|ERROR)' "$logs"/group?.log || true
listed=$(wc -l <"$logs/tests" | tr -d ' ') ran=$(count testcase) skipped=$(count skipped)
echo "Listed: $listed, ran: $((ran - skipped)), skipped: $skipped. Details: $logs"
if [[ $failed -ne 0 || $listed -eq 0 || $ran -ne $listed ]]; then echo "FAILED"; exit 1; fi
echo "PASSED"
