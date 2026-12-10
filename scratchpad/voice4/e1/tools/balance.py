"""Print only the USD balance from Venice rate_limits (the key is injected by the proxy; nothing here reads it)."""
import json, urllib.request
r = urllib.request.Request('https://api.venice.ai/api/v1/api_keys/rate_limits')
j = json.load(urllib.request.urlopen(r, timeout=60))
def find(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.upper() == 'USD' and isinstance(v, (int, float, str)): return v
            x = find(v)
            if x is not None: return x
    return None
print('USD balance:', find(j.get('data', j)))
