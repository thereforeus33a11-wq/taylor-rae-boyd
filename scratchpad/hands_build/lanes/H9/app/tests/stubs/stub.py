#!/usr/bin/env python3
"""A stand-in for one Termux:API command (or getprop) in the tests (A8). It appends {cmd, args, stdin} to
$TAYLOR_STUB_DIR/calls.jsonl, answers from $TAYLOR_STUB_DIR/<cmd>.json ({stdout, code, sleep}) or a default, and writes
a 1-byte file where the command takes -f FILE or a positional output file. Nothing here reaches a phone or the network.

    tests/stubs/bin/<cmd> -> python3 tests/stubs/stub.py "$(basename "$0")" "$@"
"""
import json
import os
import select
import sys
import time

DEFAULTS = {
    'termux-battery-status': json.dumps({'health': 'GOOD', 'percentage': 80, 'plugged': 'UNPLUGGED',
                                         'status': 'DISCHARGING', 'temperature': 30.5, 'current': -300000}),
    'termux-sensor': '',
    'termux-notification-list': '[]',
    'termux-location': json.dumps({'latitude': 32.123456, 'longitude': -94.654321, 'altitude': 100.0, 'accuracy': 20.0,
                                   'provider': 'network'}),
    'termux-camera-info': json.dumps([{'id': '0', 'facing': 'back'}, {'id': '1', 'facing': 'front'}]),
    'termux-clipboard-get': '',
    'getprop': 'America/Chicago',
    # (hands slice 1, H9) the phone's settings: the streams with their levels, and the screen's brightness
    'termux-volume': json.dumps([{'stream': 'call', 'volume': 5, 'max_volume': 7},
                                 {'stream': 'system', 'volume': 7, 'max_volume': 15},
                                 {'stream': 'ring', 'volume': 7, 'max_volume': 15},
                                 {'stream': 'music', 'volume': 9, 'max_volume': 15},
                                 {'stream': 'alarm', 'volume': 11, 'max_volume': 15},
                                 {'stream': 'notification', 'volume': 7, 'max_volume': 15}]),
    'settings': '128\n',
}
# commands that write a file: the flag that names it, or True for "the last positional argument"
OUTPUT = {'termux-camera-photo': True, 'termux-microphone-record': '-f'}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'unknown'
    args = sys.argv[2:]
    d = os.environ.get('TAYLOR_STUB_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run')
    os.makedirs(d, exist_ok=True)
    data = ''
    try:
        if not sys.stdin.isatty() and select.select([sys.stdin], [], [], 0.5)[0]:
            data = sys.stdin.read()
    except (OSError, ValueError):
        data = ''
    with open(os.path.join(d, 'calls.jsonl'), 'a', encoding='utf-8') as f:
        f.write(json.dumps({'cmd': cmd, 'args': args, 'stdin': data, 'at': time.time()}, ensure_ascii=False) + '\n')
    ans = {}
    p = os.path.join(d, cmd + '.json')
    if os.path.exists(p):
        try:
            with open(p, encoding='utf-8') as f:
                ans = json.load(f)
        except ValueError:
            ans = {}
        # a list answers one call each, in order (the last one repeats)
        if isinstance(ans, list):
            n = sum(1 for line in open(os.path.join(d, 'calls.jsonl'), encoding='utf-8') if json.loads(line)['cmd'] == cmd)
            ans = ans[min(n - 1, len(ans) - 1)] if ans else {}
    if ans.get('sleep'):
        time.sleep(float(ans['sleep']))
    out = OUTPUT.get(cmd)
    target = None
    if out is True and args:
        target = args[-1]
    elif isinstance(out, str) and out in args and args.index(out) + 1 < len(args):
        target = args[args.index(out) + 1]
    if target and not ans.get('nofile'):
        with open(target, 'wb') as f:
            f.write(ans.get('file', 'x').encode('latin-1') if isinstance(ans.get('file'), str) else b'x')
    sys.stdout.write(ans['stdout'] if 'stdout' in ans else DEFAULTS.get(cmd, ''))
    sys.stdout.flush()
    sys.exit(int(ans.get('code', 0)))


if __name__ == '__main__':
    main()
