"""Write voice12/POD_FINAL.json from the two status checks after the stop (python3 -I; no key use here)."""
import json, datetime
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice12'
st1 = json.load(open(f'{V}/pack_work/status_after_stop1.json'))
st2 = json.load(open(f'{V}/pack_work/status_after_stop2.json'))
UTC = datetime.timezone.utc
RATE = 2.69
# taylor-voice-2 (30uguitjn0lb2h): started by PREP 20:15:31 (start_any.log), RUNNING at PREP's check 20:30:18,
# already EXITED when start_any2 tried it at 20:34:32 -> stopped at the latest by 20:34:23 (POD_prep1.txt written then)
a0 = datetime.datetime(2026, 12, 8, 20, 15, 31, tzinfo=UTC)
a1_max = datetime.datetime(2026, 12, 8, 20, 34, 23, tzinfo=UTC)
# taylor-voice-4 (8qzmd1xtpmuebs): started 20:36:46 (start_any2.log), stop sent 21:34:56 (this stage), EXITED 21:35:01
b0 = datetime.datetime(2026, 12, 8, 20, 36, 46, tzinfo=UTC)
b1 = datetime.datetime(2026, 12, 8, 21, 35, 1, tzinfo=UTC)
ha = (a1_max - a0).total_seconds() / 3600
hb = (b1 - b0).total_seconds() / 3600
s1 = {p['id']: p['desiredStatus'] for p in st1['pods']}
s2 = {p['id']: p['desiredStatus'] for p in st2['pods']}
all_exited = all(v == 'EXITED' for v in s1.values()) and all(v == 'EXITED' for v in s2.values())
d = {
 'stage': 'voice12 PACK',
 'written_utc': datetime.datetime.now(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),
 'final_state': 'all pods EXITED' if all_exited else 'NOT ALL EXITED: check',
 'status_checks_after_stop': [
     {'checked_utc': st1['checked_utc'], 'desiredStatus': s1},
     {'checked_utc': st2['checked_utc'], 'desiredStatus': s2}],
 'pods_used_this_round': {
  '8qzmd1xtpmuebs': {
   'name': 'taylor-voice-4', 'gpu': 'RTX PRO 6000 Blackwell Server Edition 96 GB', 'cost_per_h_usd': RATE,
   'started_utc': '2026-12-08T20:36:46Z (resume; start_any2.log)',
   'used_by': 'installs re-run + smoke 2, build_nat, build_gruff, judge (gate 1, pitch, words, proxies)',
   'idle_check_before_stop': 'GPU 0 MiB, 0 %, no python/pip/install jobs (21:34:53 UTC); /workspace/taylor/voice12 holds 1196 MB',
   'stop_sent_utc': '2026-12-08T21:34:56Z', 'action': 'stop (not terminate)',
   'final_status': 'EXITED (GraphQL desiredStatus, checked %s and %s)' % (st1['checked_utc'], st2['checked_utc']),
   'run_hours': round(hb, 3), 'approx_cost_usd': round(hb * RATE, 2)},
  '30uguitjn0lb2h': {
   'name': 'taylor-voice-2', 'gpu': 'RTX PRO 6000 Blackwell Server Edition 96 GB', 'cost_per_h_usd': RATE,
   'started_utc': '2026-12-08T20:15:31Z (allowed fallback: 8qzmd1xtpmuebs had no free GPU on its host at 20:11-20:15)',
   'used_by': 'prep (installs, smoke tests, recipe checks)',
   'stopped': 'by an earlier stage between 20:30:18 (still RUNNING at the prep check) and 20:34:23 UTC (EXITED when the restart tried it); not by this stage',
   'final_status': 'EXITED (checked %s and %s)' % (st1['checked_utc'], st2['checked_utc']),
   'run_hours_at_most': round(ha, 3), 'approx_cost_usd_at_most': round(ha * RATE, 2)},
  'mcqzj38h4ilxc9': {
   'name': 'taylor-voice-3', 'note': "start tried 20:12-20:35 UTC ('not enough free GPUs on the host machine'); never ran this round",
   'final_status': 'EXITED', 'run_hours': 0, 'approx_cost_usd': 0}},
 'not_touched': ['2xflndcnslwqgy (taylor-voice, EXITED)', 'xtwd3p8rp74p0b (yume-range-3, EXITED)',
                 'network volume pzgwdzite9 settings'],
 'no_pod_created': True,
 'approx_gpu_hours_round12': round(ha + hb, 2),
 'approx_gpu_cost_round12_usd': round((ha + hb) * RATE, 2),
 'cost_note': 'taylor-voice-2 time is an upper bound (its exact stop time is not logged locally)',
 'persists': 'network volume pzgwdzite9 (/workspace, incl. /workspace/taylor/voice12, about 1.2 GB, and earlier rounds) keeps its small storage charge; '
             'the stopped pod container disk (/root/tl, engine installs) is wiped and must be reinstalled from /workspace/taylor/voice12/inst/ '
             '(launch12.sh: inst_base.sh, then inst_{cbx,vox,help,dl}.sh; run12.sh) next time'}
assert all_exited, 'not all pods EXITED'
json.dump(d, open(f'{V}/POD_FINAL.json', 'w'), indent=1)
print(json.dumps({'final_state': d['final_state'], 'hours': d['approx_gpu_hours_round12'], 'usd': d['approx_gpu_cost_round12_usd'],
                  'check2': s2}, indent=1))
