#!/bin/sh
# Copy the round-9 install scripts into voice10/inst, pointing them at env10.sh (nothing else changes).
set -e
cd /workspace/taylor/voice10/inst
for n in base cbx vox ming z3 help; do
  sed -e 's#/workspace/taylor/voice9/inst/env9.sh#/workspace/taylor/voice10/inst/env10.sh#g' /workspace/taylor/voice9/inst/inst_$n.sh > inst_$n.sh
done
grep -L env10.sh inst_*.sh || true
ls -la; echo MK-DONE
