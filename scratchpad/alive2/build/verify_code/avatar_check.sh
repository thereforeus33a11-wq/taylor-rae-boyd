#!/bin/sh
# The soft-chest + closed-fly avatar on a tree matches the staging checksums (fly_closed/rig/CHECKSUMS.txt and md5_new_rig.txt).
# sh avatar_check.sh <tree>
T=${1:-/home/user/kyoko-agent/taylor/live}
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/rig
rc=0
for pair in "rig/body.jpg:rig/body.jpg" "icon-512.png:icons/icon-512.png" "icon-192.png:icons/icon-192.png"; do
  live=${pair%%:*}; st=${pair#*:}
  want=$(grep "^$st|" $S/CHECKSUMS.txt | cut -d'|' -f3)
  got=$(sha256sum "$T/$live" | cut -d' ' -f1)
  if [ "$want" = "$got" ]; then echo "ok   $live sha256 $got"; else echo "FAIL $live want $want got $got"; rc=1; fi
done
(cd "$T/rig" && find . -type f | sort | xargs md5sum) | sort > /dev/shm/_rig_now.$$
sort $S/_work/md5_new_rig.txt > /dev/shm/_rig_want.$$
if cmp -s /dev/shm/_rig_now.$$ /dev/shm/_rig_want.$$; then echo "ok   rig/ all $(wc -l < /dev/shm/_rig_want.$$) files match md5_new_rig.txt"; else echo "FAIL rig/ differs"; diff /dev/shm/_rig_want.$$ /dev/shm/_rig_now.$$; rc=1; fi
rm -f /dev/shm/_rig_now.$$ /dev/shm/_rig_want.$$
grep -q '"subject": *"taylor-him"' "$T/rig/rig.json" && echo "ok   rig.json subject taylor-him" || { echo "FAIL rig.json subject"; rc=1; }
exit $rc
