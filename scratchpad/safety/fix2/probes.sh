#!/bin/sh
# The verifier's independent probes, re-run on the final tree (all stubs, no network).
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/safety/verify_code
F=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/safety/vfix
O=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/safety/fix2/probes
mkdir -p $O
cd $V
echo "== kid_split (corrected copy)"; node --test $F/kid_split_fixed.test.mjs 2>&1 | grep -E "^(ok|not ok)|^# (pass|fail)"
echo "== kid_evasion"; node kid_evasion.mjs 2>&1 | tail -20
echo "== agree"; node agree.mjs 2>&1 | tail -3
echo "== loosen_agree"; node loosen_agree.mjs 2>&1 | tail -3
echo "== on_identity (UTC)"; TZ=UTC node on_identity.mjs 2>&1 | tail -4
echo "== on_identity (Auckland)"; TZ=Pacific/Auckland node on_identity.mjs 2>&1 | tail -4
echo "== req_identity (pre-Safety tree vs live)"
for form in none explicit junk; do for will in off on; do
  node req_identity.mjs orig $form $will > $O/req_orig_${form}_${will}.json 2>/dev/null
  node req_identity.mjs live $form $will > $O/req_live_${form}_${will}.json 2>/dev/null
  if cmp -s $O/req_orig_${form}_${will}.json $O/req_live_${form}_${will}.json; then echo "  $form will=$will identical ($(wc -c < $O/req_live_${form}_${will}.json) bytes)"; else echo "  $form will=$will DIFFER"; fi
done; done
echo "== alloff_text"; node alloff_text.mjs 2>&1 | tail -6
echo "== hostile_server (corrected copy)"; cd $F && python3 -I hostile_server_fixed.py 2>&1 | grep -E "^(Ran|OK|FAILED)|\.\.\. (ok|FAIL|ERROR)"
