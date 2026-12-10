#!/data/data/com.termux/files/usr/bin/sh
# Their answer from his notification (A2): Termux:API puts what they typed in place of $REPLY inside a quoted heredoc,
# so it arrives here on stdin and no shell ever expands it (review, M2). It goes to serve.py with the reply token;
# serve.py reads it for the fixed line before anyone sees it.
D="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${TAYLOR_DATA:-$D/data}"
T="$(cat "$DATA/reply.token" 2>/dev/null)"; P="$(cat "$DATA/port" 2>/dev/null || echo 8765)"
# stdin is Termux's "..."-wrapped text: drop the outer quotes, turn \" back into "
sed -e '1s/^"//' -e '$s/"$//' -e 's/\\"/"/g' \
  | curl -s -m 10 -X POST -H "X-Taylor-Reply: $T" --data-urlencode text@- "http://127.0.0.1:$P/api/reply" >/dev/null
