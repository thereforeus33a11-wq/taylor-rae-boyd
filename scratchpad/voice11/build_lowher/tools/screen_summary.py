"""screen_summary.py OUT.json UNBLIND.json [OUT2.json UNBLIND2.json ...]: per-candidate summary of the cheap Venice screen
(man / woman / can't tell, forced bet, sureness 0-10, could be a teenager). Prints one line per candidate."""
import json, sys, statistics


def summ(calls):
    ok = [c for c in calls if 'error' not in c]
    if not ok: return {'n_calls': 0}
    return {'n_calls': len(ok), 'gender_read': [c['gender_read'] for c in ok],
            'man': sum(c['gender_read'] == 'man' for c in ok), 'woman': sum(c['gender_read'] == 'woman' for c in ok),
            'cant_tell': sum(c['gender_read'] == "can't tell" for c in ok),
            'bet_man': sum(c['bet'] == 'man' for c in ok), 'bet_woman': sum(c['bet'] == 'woman' for c in ok),
            'sure': [c['sure'] for c in ok], 'sure_mean': round(statistics.mean(c['sure'] for c in ok), 2),
            'teen_yes': sum(str(c['could_be_teenager']).lower().startswith('y') for c in ok),
            'one_line': [c['one_line'] for c in ok]}


def load(pairs):
    by = {}
    for i in range(0, len(pairs), 2):
        r = json.load(open(pairs[i])); ub = json.load(open(pairs[i + 1]))
        for k, v in r.items():
            by.setdefault(ub[k.split('|')[0]], []).append(v)
    return {n: summ(c) for n, c in by.items()}


if __name__ == '__main__':
    out = load(sys.argv[1:])
    for n, s in out.items():
        if not s['n_calls']: print(n, 'no calls'); continue
        print(f"{n:22s} read {s['gender_read']} bet M{s['bet_man']}/W{s['bet_woman']} sure {s['sure']} mean {s['sure_mean']} teen {s['teen_yes']}")
        for l in s['one_line']: print('    ', l[:200])
