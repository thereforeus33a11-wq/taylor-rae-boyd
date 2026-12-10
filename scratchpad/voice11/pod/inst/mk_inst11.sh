#!/bin/sh
# Copy the round-10 install scripts into voice11/inst, pointing them at env11.sh (nothing else changes).
set -e
cd /workspace/taylor/voice11/inst
for n in base cbx vox ming z3 help dl; do
  sed -e 's#/workspace/taylor/voice10/inst/env10.sh#/workspace/taylor/voice11/inst/env11.sh#g' /workspace/taylor/voice10/inst/inst_$n.sh > inst_$n.sh
done
echo "still pointing elsewhere: $(grep -L env11.sh inst_*.sh | tr '\n' ' ')"
ls -la; echo MK-DONE
