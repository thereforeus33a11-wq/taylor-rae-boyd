#!/bin/bash
# Upgrade simulation (verify_final, agent b): an owner who has the earlier (her) version follows README "Updating to him"
# literally. Everything happens under $SIM; live/ is never touched; no key file anywhere; no network needed.
set -u
SP=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
B=$SP/phone_swap/verify_final/indep_b
SIM=$B/upsim
OLDZIP=$SP/live2/zips_idswap/taylor-live.zip          # the earlier version (her doc e03b7d94...)
NEWZIP=$B/zips/taylor-live.zip                        # the slim zip built in this check
FIX=/home/user/kyoko-agent/taylor/live/tests/e2e/lib/her_era.json
PORT=${PORT:-48765}
mkdir -p "$SIM/home" "$SIM/sdcard/Download"
cp "$NEWZIP" "$SIM/sdcard/Download/taylor-live.zip"
export HOME="$SIM/home"
export PYTHONDONTWRITEBYTECODE=1
unset VENICE_API_KEY

echo "== 0. the earlier version, installed and used (her era) =="
cd ~ && unzip -q "$OLDZIP" && ls taylor-live | tr '\n' ' '; echo
python3 -I - "$FIX" "$HOME/taylor-live" <<'EOF'
import json, os, sys, hashlib
fix, root = sys.argv[1], sys.argv[2]
d = json.load(open(fix, encoding='utf-8'))
doc = open(os.path.join(root, 'persona/Taylor_ID.txt'), 'rb').read()
sha = hashlib.sha256(doc).hexdigest()
assert sha == d['herSha'], (sha, d['herSha'])
for rel, text in d['files'].items():
    p = os.path.join(root, 'data', *rel.split('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if rel.startswith('identity/'):
        open(p, 'wb').write(doc)          # her real doc bytes as the recorded copy (fixture has stand-in bytes)
    else:
        open(p, 'w', encoding='utf-8').write(text)
print('seeded her era; her doc sha', sha[:12])
EOF
( cd ~/taylor-live/data && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > "$SIM/her_data_before.sha256"
cat "$SIM/her_data_before.sha256"

echo "== README step 2: cd ~ && unzip -o /sdcard/Download/taylor-live.zip =="
cd ~ && unzip -o -q "$SIM/sdcard/Download/taylor-live.zip"; echo "unzip rc=$?"; echo "cwd now: $PWD"
( cd ~/taylor-live/data && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > "$SIM/her_data_after_unzip.sha256"
diff "$SIM/her_data_before.sha256" "$SIM/her_data_after_unzip.sha256" && echo "data/ untouched by unzip -o"
sha256sum ~/taylor-live/persona/Taylor_ID.txt | cut -c1-16
python3 -I -c "import json;print('rig subject', json.load(open('$HOME/taylor-live/rig/rig.json')).get('subject'))"

echo "== README step 3, literally (cwd is still ~): python serve.py =="
timeout 5 python3 serve.py --port $PORT 2>&1 | head -3; echo "rc=${PIPESTATUS[0]}"

echo "== step 3 from the app folder: cd ~/taylor-live && python serve.py =="
cd ~/taylor-live
python3 -B serve.py --port $PORT > "$SIM/serve1.log" 2>&1 &
SRV=$!
for i in $(seq 1 50); do curl -s --noproxy '*' -o /dev/null "http://127.0.0.1:$PORT/" -H "Host: 127.0.0.1:$PORT" && break; sleep 0.2; done
H=(-H "Host: 127.0.0.1:$PORT" -H "Origin: http://127.0.0.1:$PORT" -H "Content-Type: application/json")
echo "-- step 4: the page asks /api/boot --"
curl -s --noproxy '*' "http://127.0.0.1:$PORT/api/boot" "${H[@]}" > "$SIM/boot1.json"
python3 -I -c "
import json; b=json.load(open('$SIM/boot1.json')); i=b['identity']
print('status', i.get('status'), '| pendingSetAside', b.get('pendingSetAside'), '| recorded', (i.get('recorded') or {}).get('sha256','')[:12], '| current', (i.get('current') or {}).get('sha256','')[:12])"
HIS=$(sha256sum ~/taylor-live/persona/Taylor_ID.txt | cut -d' ' -f1)
echo "-- tap Accept him --"
curl -s --noproxy '*' -X POST "http://127.0.0.1:$PORT/api/identity/accept" "${H[@]}" -d "{\"sha256\":\"$HIS\"}" > "$SIM/accept.json"
python3 -I -c "
import json; a=json.load(open('$SIM/accept.json')); print('accept keys', sorted(a)[:12]); print('setAside', json.dumps(a.get('setAside'))[:400])"
curl -s --noproxy '*' "http://127.0.0.1:$PORT/api/boot" "${H[@]}" > "$SIM/boot2.json"
python3 -I -c "
import json; b=json.load(open('$SIM/boot2.json')); i=b['identity']; print('after accept: status', i.get('status'), '| pendingSetAside', b.get('pendingSetAside'))"
kill $SRV; wait $SRV 2>/dev/null
echo "== step 5: what went aside =="
ls ~/taylor-live/data ~/taylor-live/data/set_aside
F=$(ls ~/taylor-live/data/set_aside | head -1)
ls -la ~/taylor-live/data/set_aside/$F ~/taylor-live/data/set_aside/$F/identity
echo "-- README.txt --"; cat ~/taylor-live/data/set_aside/$F/README.txt
echo "-- new memory.json (kept) --"; python3 -I -c "import json;m=json.load(open('$HOME/taylor-live/data/memory.json'));print(json.dumps(m.get('them')), json.dumps(m.get('people')))"
echo "-- any HER marker left in live data (outside set_aside)? --"
grep -rl -E "HERLOG-|HERNOTE-|HERFIRST-|HERGOSSIP-|HERHIST-" ~/taylor-live/data --exclude-dir=set_aside || echo "none"

echo "== step 6: stop the server and run: python serve.py --put-back data/set_aside/<folder> =="
python3 -B serve.py --put-back data/set_aside/$F 2>&1 | tee "$SIM/putback.log"; echo "rc=${PIPESTATUS[0]}"
echo "-- after put-back --"
ls ~/taylor-live/data ~/taylor-live/data/set_aside
sha256sum ~/taylor-live/persona/Taylor_ID.txt | cut -c1-16; ls ~/taylor-live/persona/archive
( cd ~/taylor-live/data && find . -path ./set_aside -prune -o -type f -print0 | sort -z | xargs -0 sha256sum ) > "$SIM/her_data_after_putback.sha256"
diff "$SIM/her_data_before.sha256" "$SIM/her_data_after_putback.sha256"
echo "-- diary.jsonl: her bytes an exact prefix? --"
python3 -I - "$FIX" "$HOME/taylor-live/data/diary.jsonl" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))['files']['diary.jsonl'].encode('utf-8')
now = open(sys.argv[2], 'rb').read()
print('prefix:', now.startswith(d), '| extra lines:', now[len(d):].count(b'\n'), '|', now[len(d):][:200])
EOF
echo "== done =="
