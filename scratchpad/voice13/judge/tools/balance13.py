"""Read the Venice balance (free GET /api/v1/api_keys/rate_limits; the network proxy adds the key, nothing reads it).
Usage: balance13.py LABEL  -> appends {utc, label, usd} to voice13/judge/balance.log and prints usd."""
import json, sys, time, urllib.request
r = json.load(urllib.request.urlopen('https://api.venice.ai/api/v1/api_keys/rate_limits', timeout=60))
usd = float((r.get('data', r)).get('balances', {}).get('USD'))
row = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'label': sys.argv[1], 'usd': round(usd, 4)}
open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/judge/balance.log', 'a').write(json.dumps(row) + '\n')
print(json.dumps(row))
