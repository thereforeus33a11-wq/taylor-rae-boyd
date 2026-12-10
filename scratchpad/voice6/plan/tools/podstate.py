"""Pod lifecycle for the bake-off worker: podstate.py status|start|stop <pod>. DRAFT (not run while planning).
Uses voice_pod/podio.py's API call (it reads the Runpod key from its file; nothing here reads or prints the key).
POST /v2/pods/{id}/action {"action": "start"|"stop"}; GET /v2/pods/{id}. Prints only state fields."""
import json, sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio

op, pod = sys.argv[1], sys.argv[2]


def state():
    p = podio.call('GET', f'/pods/{pod}')
    keep = ('id', 'name', 'desiredStatus', 'status', 'lastStatusChange', 'costPerHr', 'uptimeSeconds', 'actions')
    return {k: p.get(k) for k in keep if k in p}


if op in ('start', 'stop'):
    r = podio.call('POST', f'/pods/{pod}/action', {'action': op})
    print(op, 'sent;', json.dumps({k: r.get(k) for k in ('desiredStatus', 'status') if isinstance(r, dict) and k in r}))
    for _ in range(40 if op == 'start' else 20):
        s = state(); st = str(s.get('status') or s.get('desiredStatus'))
        if (op == 'start' and st == 'RUNNING') or (op == 'stop' and st in ('EXITED', 'STOPPED')): break
        time.sleep(15)
print(json.dumps(state()))
