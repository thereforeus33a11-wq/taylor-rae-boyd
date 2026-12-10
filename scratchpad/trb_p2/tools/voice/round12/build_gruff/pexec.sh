#!/bin/sh
# run a shell command on the pod (podio exec, 25 s cap). Env: TAYLOR_POD_FILE (current pod id)
PODIO="$(cd "$(dirname "$0")/../../pod" && pwd)/podio.py"
cd /tmp && python3 -I "$PODIO" exec "$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")" "$1"
