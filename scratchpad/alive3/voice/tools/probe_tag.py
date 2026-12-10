"""Tag-collision probe: a tiny prompt asking for <think>/<say> (or <mind>/<say>) tags, per model, non-streamed.
Records content, reasoning_content and usage. The key is injected by the network proxy; nothing here reads one."""
import json, sys, time, urllib.request
OUT = sys.argv[1]
SYS_T = """You are Taylor, 22, a mouthy East Texas femboy who reads everybody by their clothes. You text in sentence case, short.
Everything you do comes out as tags, in order, each closed. Nothing outside tags.
<{T}>...</{T}> leads off every time: your own head, between sentences, present tense, first person, your voice, not a plan. Nobody hears it.
<say>...</say> words out loud.
Example:
<{T}>still on that collar. fine, them first.</{T}>
<say>Yeah?</say>"""
USER = 'They type: "hey what you doing"'
runs = [
  ('e2ee-gemma-4-26b-a4b-uncensored-p', 'think', {}, {}),
  ('e2ee-gemma-4-26b-a4b-uncensored-p', 'mind', {}, {}),
  ('deepseek-v4-1-flash-1017-uncensored', 'think', {}, {}),
  ('deepseek-v4-1-flash-1017-uncensored', 'think', {}, {'reasoning_effort': 'none'}),
  ('deepseek-v4-1-flash-1017-uncensored', 'think', {'strip_thinking_response': False, 'disable_thinking': True}, {}),
  ('deepseek-v4-1-flash-1017-uncensored', 'mind', {}, {'reasoning_effort': 'none'}),
  ('glm-5-3-flash-uncensored', 'think', {}, {'reasoning_effort': 'low'}),
  ('glm-5-3-flash-uncensored', 'mind', {'disable_thinking': True}, {}),
  ('venice-uncensored-role-play', 'think', {}, {}),
  ('venice-uncensored-1-2', 'think', {}, {}),
  ('aion-labs-aion-3-5-mini', 'think', {}, {}),
  ('aion-labs-aion-3-5-mini', 'mind', {}, {}),
  ('qwen-3-6-plus', 'think', {'disable_thinking': True}, {}),
  ('qwen-3-6-plus', 'mind', {'disable_thinking': True}, {}),
]
res = []
for model, tag, vp, extra in runs:
    body = {'model': model, 'messages': [{'role': 'system', 'content': SYS_T.replace('{T}', tag)}, {'role': 'user', 'content': USER}],
            'temperature': 0.9, 'top_p': 0.95, 'max_tokens': 400, 'stream': False,
            'venice_parameters': {'include_venice_system_prompt': False, 'enable_web_search': 'off', **vp}, **extra}
    t0 = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                   headers={'Content-Type': 'application/json'}), timeout=120)
        j = json.load(r); code = r.status
    except urllib.error.HTTPError as e:
        j = {'error': e.read().decode('utf-8', 'replace')[:400]}; code = e.code
    except Exception as e:
        j = {'error': repr(e)[:300]}; code = -1
    msg = ((j.get('choices') or [{}])[0].get('message') or {}) if isinstance(j, dict) else {}
    row = {'model': model, 'tag': tag, 'venice_parameters': vp, 'extra': extra, 'status': code, 'secs': round(time.time() - t0, 1),
           'content': msg.get('content'), 'reasoning_content': msg.get('reasoning_content') or msg.get('reasoning'),
           'usage': j.get('usage') if isinstance(j, dict) else None, 'error': j.get('error') if isinstance(j, dict) else None}
    res.append(row)
    print(json.dumps(row)[:900]); print()
json.dump(res, open(OUT, 'w'), indent=1)
