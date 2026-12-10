#!/bin/sh
# Copy the round-11 install scripts (= round 10's) into voice12/inst, pointing them at env12.sh and voice12/logs (nothing else changes).
set -e
cd /workspace/taylor/voice12/inst
for n in base cbx vox help dl; do
  sed -e 's#/workspace/taylor/voice11/inst/env11.sh#/workspace/taylor/voice12/inst/env12.sh#g' \
      -e 's#/workspace/taylor/voice11/logs#/workspace/taylor/voice12/logs#g' /workspace/taylor/voice11/inst/inst_$n.sh > inst_$n.sh
done
echo "still pointing elsewhere: $(grep -L env12.sh inst_*.sh | tr '\n' ' ')"
echo "voice11 mentions left: $(grep -l voice11 inst_*.sh | tr '\n' ' ')"
ls -la; echo MK-DONE
