import os, re, sys
# run from a repo root: drop the default key-file path from the pod tools (RUNPOD_KEY_FILE becomes required)
EXIT = 'if not os.environ.get("RUNPOD_KEY_FILE"):\n    sys.exit("set RUNPOD_KEY_FILE to the file that holds the Runpod key")\n'
def fix(path, doc_old_re, doc_new):
    if not os.path.exists(path):
        return
    s = open(path).read()
    s2 = re.sub(doc_old_re, doc_new, s)
    s2 = re.sub(r'KEY = open\(os\.environ\.get\((["\'])RUNPOD_KEY_FILE\1, \1/tmp/claude-0/[^"\']*\1\)\)',
                lambda m: EXIT + 'KEY = open(os.environ["RUNPOD_KEY_FILE"])', s2)
    if s2 != s:
        open(path, 'w').write(s2)
fix('tools/voice/pod/podio.py',
    r'RUNPOD_KEY_FILE \(default /tmp/claude-0/[^ ]* in the cloud\nbuild container\); it is not printed\.',
    'RUNPOD_KEY_FILE (set in the build container);\nit is not printed.')
fix('tools/voice/pod/pod_status.py',
    r'RUNPOD_KEY_FILE \(default /tmp/claude-0/[^ ]* in the cloud build container\)\.',
    'RUNPOD_KEY_FILE (set in the build container).')
