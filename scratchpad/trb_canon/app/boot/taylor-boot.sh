#!/data/data/com.termux/files/usr/bin/sh
# Termux:Boot runs this after the phone starts (setup.py --boot puts it in ~/.termux/boot/taylor with this app's path).
# The wake lock first (review, S27), so Android doesn't put Termux to sleep before serve.py is up; serve.py then keeps
# or drops it per the owner's switch, and its supervisor starts his closed life.
termux-wake-lock 2>/dev/null
cd "@APPDIR@" || exit 0
mkdir -p data
# data/boot.log rotates at 1 MB
if [ -f data/boot.log ] && [ "$(wc -c < data/boot.log)" -gt 1048576 ]; then mv -f data/boot.log data/boot.log.1; fi
exec python serve.py >> data/boot.log 2>&1
