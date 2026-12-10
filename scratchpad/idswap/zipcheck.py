import hashlib, sys, zipfile
L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2'
NEW = open('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
for n in ('taylor-live.zip', 'taylor-live-full.zip'):
    old = zipfile.ZipFile(f'{L}/zips_before_idswap/{n}'); new = zipfile.ZipFile(f'{L}/zips_idswap/{n}')
    assert new.testzip() is None
    on, nn = set(old.namelist()), set(new.namelist())
    changed = sorted(x for x in on & nn if not x.endswith('/') and old.getinfo(x).CRC != new.getinfo(x).CRC)
    idb = new.read('taylor-live/persona/Taylor_ID.txt')
    bad = [x for x in nn if 'venice_key' in x or 'canon' in x.lower() or '/persona/archive' in x or x.endswith('.pyc') or '__pycache__' in x
           or (x.startswith('taylor-live/data/') and x != 'taylor-live/data/')]
    print(n, 'entries', len(nn), 'same names as before', on == nn, 'added', sorted(nn - on), 'removed', sorted(on - nn))
    print('   changed files:', changed)
    print('   ID inside == new doc:', idb == NEW, sha(idb)[:8], len(idb), '| forbidden entries:', bad)
    cfg = new.read('taylor-live/js/config.js').decode()
    print('   config.js pins new sha:', sha(NEW) in cfg, '| old sha anywhere in text files:',
          any(b'f40c3bc3' in new.read(x) for x in nn if x.endswith(('.js', '.mjs', '.py', '.md', '.html', '.txt'))))
