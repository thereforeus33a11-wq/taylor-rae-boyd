import sys, zipfile, hashlib, os
S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
T = "/home/user/kyoko-agent/taylor"
newdoc = open(T + "/docs/Taylor_ID.txt", "rb").read()
live = T + "/live"
for name in ["taylor-live.zip", "taylor-live-full.zip"]:
    old = zipfile.ZipFile(f"{S}/live2/zips_before_idswap/{name}")
    new = zipfile.ZipFile(f"{T}/{name}")
    print("=====", name)
    print("testzip old:", old.testzip(), " new:", new.testzip())
    on = old.namelist(); nn = new.namelist()
    print("entries old/new", len(on), len(nn), "same names" if sorted(on) == sorted(nn) else "NAMES DIFFER", "same order" if on == nn else "order differs")
    print("dup names:", len(nn) - len(set(nn)))
    prefixes = set(n.split('/')[0] for n in nn)
    print("top-level prefixes:", prefixes)
    changed = []
    for n in nn:
        if n.endswith('/'):
            continue
        b = new.read(n)
        if n in on and old.read(n) != b:
            changed.append(n)
    print("changed:", changed)
    # find ID entry
    for n in nn:
        if n.endswith("persona/Taylor_ID.txt"):
            print("ID entry", n, "identical to new doc:", new.read(n) == newdoc)
    # compare each entry to live tree
    pre = os.path.commonprefix([x for x in nn])
    mism = []; missing = []
    for n in nn:
        if n.endswith('/'):
            continue
        rel = n.split('/', 1)[1] if '/' in n else n
        p = os.path.join(live, rel)
        if not os.path.exists(p):
            missing.append(n); continue
        if open(p, 'rb').read() != new.read(n):
            mism.append(n)
    print("entries missing from live tree:", missing)
    print("entries differing from live tree:", mism)
    # search contents
    bad = []
    for n in nn:
        low = n.lower()
        if any(k in low for k in ["venice_key", "key.txt", "canon", "archive", "__pycache__", ".pyc", "/data/", ".env", "secret"]):
            bad.append(("name", n))
        if n.endswith('/'):
            continue
        b = new.read(n)
        for pat in [b"f40c3bc3", b"55286", b"55,286", b"Canon_pack", b"Canon pack"]:
            if pat in b:
                bad.append((pat.decode(), n))
    print("suspicious:", bad)
