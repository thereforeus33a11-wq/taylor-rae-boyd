"""Pod-side weight fetcher (copied to /root/art/setup/fetch.py by the setup scripts).
  python fetch.py <repo> <dest|-cache> <pattern> [<pattern> ...]
Downloads only the matching files of one Hugging Face repo, into <dest> (a plain folder) or, with -cache, into the
HF cache under HF_HOME (for code that looks weights up by repo name). Prints one line: OK/FAIL, repo, GB, seconds.
Never stops the caller: a failed repo prints FAIL and exits 0, so the setup script carries on and logs it."""
import os, sys, time
from huggingface_hub import snapshot_download

repo, dest, pats = sys.argv[1], sys.argv[2], sys.argv[3:]
t0 = time.time()
try:
    kw = dict(repo_id=repo, allow_patterns=pats or None, max_workers=16)
    if dest != '-cache':
        os.makedirs(dest, exist_ok=True)
        kw['local_dir'] = dest
    p = snapshot_download(**kw)
    size = 0
    for root, _, files in os.walk(p):
        for f in files:
            fp = os.path.join(root, f)
            if os.path.isfile(fp):
                size += os.path.getsize(os.path.realpath(fp))
    print(f"FETCH OK {repo} {size / 1e9:.2f}GB {time.time() - t0:.0f}s -> {p}", flush=True)
except Exception as e:
    print(f"FETCH FAIL {repo} {time.time() - t0:.0f}s {type(e).__name__}: {str(e)[:200]}", flush=True)
