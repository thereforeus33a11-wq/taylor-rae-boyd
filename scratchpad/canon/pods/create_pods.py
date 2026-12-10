"""Create the canon art pods (Pod A "canon-paint", Pod B "canon-views"): each with its own container disk plus a
host-local persistent art disk mounted at /root/art, and NO network volume. Never touches any other pod or volume.
Reuses a pod that already has the name (no duplicates). Prints short status only; the key is never printed.
  python3 -I create_pods.py A|B|AB"""
import json, sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/pods/PODS.json'
FORBID = {'2xflndcnslwqgy', 'xtwd3p8rp74p0b'}
ROLES = {'A': dict(name='canon-paint', disk=40, art=80), 'B': dict(name='canon-views', disk=40, art=150)}
GPUS = ["NVIDIA RTX PRO 6000 Blackwell Server Edition", "NVIDIA RTX PRO 6000 Blackwell Workstation Edition",
        "NVIDIA H200", "NVIDIA H100 80GB HBM3", "NVIDIA H100 NVL"]
DC_FIRST = ["EUR-IS-1", "EUR-IS-2", "EU-NL-1", "EU-CZ-1", "EUR-IS-3", "EUR-IS-4", "EUR-IS-5", "CA-MTL-3", "US-CO-1",
            "US-NC-2", "US-NC-3", "US-MO-2", "US-PA-1"]
IMAGE = "runpod/pytorch:2.1.0-cu1320-torch280-ubuntu2404"
SHOW = ('id', 'name', 'desiredStatus', 'costPerHr', 'dataCenterId', 'disk', 'mounts', 'gpu')


def show(p):
    return {k: p.get(k) for k in SHOW}


def load():
    try:
        return json.load(open(OUT))
    except Exception:
        return {}


def avail(dc):
    try:
        d = podio.call('GET', f'/catalog/datacenters/{dc}?include=GPU_AVAILABILITY', tries=3)
        return {g['id']: g['availability'] for g in d.get('gpuAvailability', [])}
    except Exception:
        return {}


def create(role):
    cfg = ROLES[role]
    pods = podio.call('GET', '/pods')
    pods = pods.get('pods', pods) if isinstance(pods, dict) else pods
    for p in pods:
        if p.get('name') == cfg['name']:
            assert p['id'] not in FORBID
            print('EXISTS', role, json.dumps(show(p)))
            return p
    for g in GPUS:
        for dc in DC_FIRST:
            if avail(dc).get(g, 'NONE') == 'NONE':
                continue
            body = {"name": cfg['name'], "image": IMAGE, "cloud": "SECURE", "dataCenterIds": [dc],
                    "gpu": {"id": g, "count": 1}, "disk": cfg['disk'],
                    "mounts": {"persistent": {"size": cfg['art'], "path": "/root/art"}}, "ports": []}
            try:
                p = podio.call('POST', '/pods', body, tries=3)
                print('CREATED', role, g, dc, json.dumps(show(p)), flush=True)
                return p
            except RuntimeError as e:
                msg = str(e)[:260]
                print('refused', role, g, dc, msg, flush=True)
                if 'HTTP 402' in msg or 'HTTP 400' in msg:
                    sys.exit(2)
    print('NONE-PLACED', role)
    return None


if __name__ == '__main__':
    have = load()
    for role in sys.argv[1]:
        p = create(role)
        if p:
            have[role] = dict(id=p['id'], name=p.get('name'), gpu=(p.get('gpu') or {}).get('id'), dc=p.get('dataCenterId'),
                              costPerHr=p.get('costPerHr'), disk=p.get('disk'), mounts=p.get('mounts'),
                              created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
            json.dump(have, open(OUT, 'w'), indent=1)
