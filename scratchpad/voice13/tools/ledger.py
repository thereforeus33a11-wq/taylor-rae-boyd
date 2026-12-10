"""POD_LEDGER.json helper. ledger.py start <pod> <utc> <note> | stop <pod> <utc> <note> | show"""
import json, sys, os
from datetime import datetime
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/POD_LEDGER.json'
L = json.load(open(P)) if os.path.exists(P) else {'rate_usd_per_h': 2.69, 'sessions': [], 'caps_h': {'planned': 3.7, 'soft': 4.5, 'hard': 6.0, 'run': 8.0}}
def t(s): return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')
op = sys.argv[1]
if op == 'start':
    L['sessions'].append({'pod': sys.argv[2], 'start_request_utc': sys.argv[3], 'note': sys.argv[4]})
elif op == 'stop':
    s = [x for x in L['sessions'] if x['pod'] == sys.argv[2] and 'stop_sent_utc' not in x][-1]
    s['stop_sent_utc'] = sys.argv[3]; s['stop_note'] = sys.argv[4]
    s['hours'] = round((t(s['stop_sent_utc']) - t(s['start_request_utc'])).total_seconds() / 3600, 3)
    s['approx_usd'] = round(s['hours'] * L['rate_usd_per_h'], 2)
elif op == 'confirm':
    s = [x for x in L['sessions'] if x['pod'] == sys.argv[2]][-1]
    s.setdefault('exited_checks_utc', []).append(sys.argv[3])
now = datetime.utcnow()
tot = sum(x.get('hours', (now - t(x['start_request_utc'])).total_seconds() / 3600) for x in L['sessions'])
L['total_hours_so_far'] = round(tot, 3); L['approx_usd_so_far'] = round(tot * L['rate_usd_per_h'], 2)
json.dump(L, open(P, 'w'), indent=1)
print('ledger total h', L['total_hours_so_far'], '$', L['approx_usd_so_far'])
