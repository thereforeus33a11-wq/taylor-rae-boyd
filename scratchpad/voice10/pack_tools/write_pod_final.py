import json, datetime
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
st = json.load(open(f'{S}/voice10/pack_work/status_after_stop1.json'))
t0 = datetime.datetime(2026, 12, 8, 11, 46, 59, tzinfo=datetime.timezone.utc)
t1 = datetime.datetime(2026, 12, 8, 14, 3, 22, tzinfo=datetime.timezone.utc)
h = (t1 - t0).total_seconds() / 3600
d = {
 'checked_utc': st['checked_utc'],
 'stage': 'voice10 PACK',
 'pods_used_this_round': {
  'mcqzj38h4ilxc9': {
   'name': 'taylor-voice-3',
   'gpu': 'RTX PRO 6000 Blackwell Server Edition 96 GB',
   'cost_per_h_usd': 2.69,
   'why': '30uguitjn0lb2h could not start (not enough free GPUs on its host; 8 tries 11:37-11:46 UTC, startretry method); mcqzj38h4ilxc9 (created in round 9 on the same network volume) started on the first try. No new pod was created.',
   'started_utc': '2026-12-08T11:46:59Z',
   'idle_check_before_stop': 'GPU 0 MiB, 0 %, no python jobs (14:03:08 UTC); /workspace/taylor/voice10 holds 2236 MB',
   'stop_sent_utc': '2026-12-08T14:03:19Z',
   'final_status': 'EXITED (GraphQL desiredStatus, checked %s)' % st['checked_utc'],
   'run_hours': round(h, 3),
   'approx_cost_usd': round(h * 2.69, 2)},
  '30uguitjn0lb2h': {
   'name': 'taylor-voice-2',
   'note': "start tried 8 times 11:37-11:46 UTC this round ('not enough free GPUs on the host machine'); never ran",
   'final_status': 'EXITED', 'run_hours': 0, 'approx_cost_usd': 0}},
 'not_touched': ['2xflndcnslwqgy (taylor-voice, EXITED)', 'xtwd3p8rp74p0b (yume-range-3, EXITED)',
                 'network volume pzgwdzite9 settings'],
 'status_query_result': {p['id']: p['desiredStatus'] for p in st['pods']},
 'approx_gpu_cost_round10_usd': round(h * 2.69, 2),
 'persists': 'network volume pzgwdzite9 (/workspace, incl. /workspace/taylor/voice10, 2.2 GB, and /workspace/taylor/voice9) keeps its small storage charge; the stopped pod container disk (/root/tl, engine installs) is wiped and must be reinstalled from /workspace/taylor/voice10/inst/ (inst_base.sh, then inst_{cbx,vox,ming,z3,help,dl}.sh) next time'}
json.dump(d, open(f'{S}/voice10/POD_FINAL.json', 'w'), indent=1)
print(json.dumps(d['pods_used_this_round']['mcqzj38h4ilxc9'], indent=1))
