#!/data/data/com.termux/files/usr/bin/sh
# (review, S11) Android's job scheduler runs this every 15 minutes (setup.py --boot installs it): when serve.py doesn't
# answer, it is started again the same way the boot script starts it.
cd "@APPDIR@" || exit 0
# you stopped him yourself (Ctrl+C, or a kill that let serve.py write data/stopped): he stays stopped till you start
# serve.py again, which clears it. Android killing him leaves no marker, so he's brought back
[ -f data/stopped ] && exit 0
P="$(cat data/port 2>/dev/null || echo 8765)"
if curl -s -m 5 -o /dev/null "http://127.0.0.1:$P/api/boot"; then exit 0; fi
termux-wake-lock 2>/dev/null
mkdir -p data
if [ -f data/boot.log ] && [ "$(wc -c < data/boot.log)" -gt 1048576 ]; then mv -f data/boot.log data/boot.log.1; fi
nohup python serve.py >> data/boot.log 2>&1 &
