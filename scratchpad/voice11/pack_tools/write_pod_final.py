import json, datetime
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
st = json.load(open(f'{S}/voice11/pack_work/status_after_stop1.json'))
t0 = datetime.datetime(2026, 12, 8, 18, 21, 39, tzinfo=datetime.timezone.utc)   # create log written (pod created on request)
t1 = datetime.datetime(2026, 12, 8, 19, 45, 38, tzinfo=datetime.timezone.utc)   # EXITED confirmed
h = (t1 - t0).total_seconds() / 3600
d = {
 'checked_utc': st['checked_utc'],
 'stage': 'voice11 PACK',
 'pods_used_this_round': {
  '8qzmd1xtpmuebs': {
   'name': 'taylor-voice-4',
   'gpu': 'RTX PRO 6000 Blackwell Server Edition 96 GB',
   'cost_per_h_usd': 2.69,
   'why': "created at the user's request (\"make a new pod\") on the same network volume, after 30uguitjn0lb2h and mcqzj38h4ilxc9 could not start (not enough free GPUs on their host)",
   'created_utc': '2026-12-08T18:21:39Z (approx.; time the create call returned)',
   'exec_ok_from_utc': '2026-12-08T18:22Z',
   'used_by': 'prep (installs, smoke, partner 2), build lowher, build mix, judge',
   'idle_check_before_stop': 'GPU 0 MiB, 0 %, no python or install jobs (19:45:28 UTC); /workspace/taylor/voice11 holds 2142 MB',
   'stop_sent_utc': '2026-12-08T19:45:34Z',
   'action': 'stop (not terminate)',
   'final_status': 'EXITED (GraphQL desiredStatus, checked %s)' % st['checked_utc'],
   'run_hours': round(h, 3),
   'approx_cost_usd': round(h * 2.69, 2)},
  '30uguitjn0lb2h': {
   'name': 'taylor-voice-2',
   'note': "start tried repeatedly 17:36-18:21 UTC this round ('not enough free GPUs on the host machine'); never ran",
   'final_status': 'EXITED', 'run_hours': 0, 'approx_cost_usd': 0},
  'mcqzj38h4ilxc9': {
   'name': 'taylor-voice-3',
   'note': "start tried repeatedly 17:43-18:20 UTC this round ('not enough free GPUs on the host machine'); never ran",
   'final_status': 'EXITED', 'run_hours': 0, 'approx_cost_usd': 0}},
 'not_touched': ['2xflndcnslwqgy (taylor-voice, EXITED)', 'xtwd3p8rp74p0b (yume-range-3, EXITED)',
                 'network volume pzgwdzite9 settings'],
 'status_query_result': {p['id']: p['desiredStatus'] for p in st['pods']},
 'approx_gpu_cost_round11_usd': round(h * 2.69, 2),
 'persists': 'network volume pzgwdzite9 (/workspace, incl. /workspace/taylor/voice11, 2.1 GB, and earlier rounds) keeps its small storage charge; the stopped pod container disk (/root/tl, engine installs) is wiped and must be reinstalled from /workspace/taylor/voice11/inst/ (inst_base.sh, then inst_{dl,vox,help,cbx}.sh via run11.sh) next time'}
json.dump(d, open(f'{S}/voice11/POD_FINAL.json', 'w'), indent=1)
print(json.dumps(d['pods_used_this_round']['8qzmd1xtpmuebs'], indent=1))
