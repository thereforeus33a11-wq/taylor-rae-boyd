"""Tiny pod B helper for the proxy work: exec / up / down through podio only (key never printed)."""
import sys, json
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
POD = 'k21ecz1u9w8oh1'   # canon-views (Pod B); never any other pod


def ex(cmd, t=25):
    r = podio.sh(POD, cmd, t)
    return r


if __name__ == '__main__':
    op = sys.argv[1]
    if op == 'exec':
        r = ex(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 25)
        sys.stdout.write(r.get('stdout', '')); sys.stderr.write(r.get('stderr', ''))
        print(f"[rc {r.get('exitCode')}]")
    elif op == 'up':
        assert sys.argv[3].startswith('/root/art/'), 'remote paths stay under /root/art'
        podio.upload(POD, sys.argv[2], sys.argv[3]); print('up ok')
    elif op == 'down':
        podio.download(POD, sys.argv[2], sys.argv[3]); print('down ok')
