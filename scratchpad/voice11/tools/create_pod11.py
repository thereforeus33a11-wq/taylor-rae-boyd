"""(voice11 copy) Create pod "taylor-voice-4" in EUR-IS-1 on the same network volume (pzgwdzite9 at /workspace).
Tries GPUs in preference order; stops at the first that places. Never touches any other pod. Prints status fields only."""
import json, sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
PREF = ["NVIDIA RTX PRO 6000 Blackwell Server Edition", "NVIDIA RTX PRO 6000 Blackwell Workstation Edition",
        "NVIDIA H200", "NVIDIA H200 NVL", "NVIDIA H100 80GB HBM3", "NVIDIA H100 NVL", "NVIDIA H100 PCIe",
        "NVIDIA A100-SXM4-80GB", "NVIDIA A100 80GB PCIe", "NVIDIA L40S", "NVIDIA RTX 6000 Ada Generation"]
NAME = 'taylor-voice-4'
SHOW = ('id', 'name', 'desiredStatus', 'costPerHr')


def show(p):
    return {k: p.get(k) for k in SHOW}


# no duplicate: reuse an existing pod with this name
pods = podio.call('GET', '/pods')
pods = pods.get('pods', pods) if isinstance(pods, dict) else pods
for p in pods:
    if p.get('name') == NAME:
        print('EXISTS', json.dumps(show(p))); sys.exit(0)
dc = podio.call('GET', '/catalog/datacenters/EUR-IS-1?include=GPU_AVAILABILITY')
avail = {g['id']: g['availability'] for g in dc.get('gpuAvailability', [])}
print('availability', {k: avail.get(k) for k in PREF if k in avail})
cands = [g for g in PREF if avail.get(g, 'NONE') != 'NONE']
last = None
for g in cands:
    body = {"name": NAME, "image": "runpod/pytorch:2.1.0-cu1320-torch280-ubuntu2404", "cloud": "SECURE",
            "dataCenterIds": ["EUR-IS-1"], "gpu": {"id": g, "count": 1}, "disk": 120,
            "mounts": {"network": [{"volumeId": "pzgwdzite9", "path": "/workspace"}]}, "ports": []}
    try:
        p = podio.call('POST', '/pods', body, tries=4)
        print('CREATED', g, json.dumps(show(p))); open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice11/POD.txt','w').write(p['id'] + '\n'); sys.exit(0)
    except RuntimeError as e:
        last = str(e)[:300]; print('refused', g, last)
        if 'HTTP 422' in last or 'HTTP 402' in last:
            sys.exit(2)
print('NONE-PLACED', last); sys.exit(1)
