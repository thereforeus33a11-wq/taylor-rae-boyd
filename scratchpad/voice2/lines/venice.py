"""Tiny Venice chat client. The network proxy injects the key; nothing here reads, prints or stores one."""
import json, re, time, urllib.request

URL = 'https://api.venice.ai/api/v1/chat/completions'


def chat(model, system, user, max_tokens=8000, temperature=0.9, tries=4):
    body = {'model': model, 'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
            'max_tokens': max_tokens, 'temperature': temperature,
            'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(tries):
        try:
            r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(r, timeout=400))
            return d['choices'][0]['message']['content'] or ''
        except Exception as e:
            err = str(e)[:200]; time.sleep(4 + 6 * a)
    raise RuntimeError(err)


def json_items(text):
    """Pull a JSON array (or JSON lines) out of a model reply."""
    m = re.search(r'\[[\s\S]*\]', text)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    out = []
    for line in text.splitlines():
        line = line.strip().rstrip(',')
        if line.startswith('{'):
            try: out.append(json.loads(line))
            except Exception: pass
    return out
