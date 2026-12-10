#!/usr/bin/env python3
"""Give Taylor a secret from Termux (SECRET_SPEC §2.4). Run from his folder:

    python tools/secret.py give            asks for it with echo off (one line from stdin when that isn't a terminal)
    python tools/secret.py list            ids, dates and how each was given; never the words
    python tools/secret.py replace <id>    asks for the new words
    python tools/secret.py take <id>
    python tools/secret.py take all
    --data FOLDER                          his data folder (default: data/ in his folder, as serve.py has it)

It needs no pairing: Termux is the owner's. Each change is written as one drop file in data/secret/drop/ (0600) that
serve.py applies within about two seconds; this waits up to five seconds for the answer. Nothing it prints holds the
words.
"""
import argparse
import getpass
import json
import os
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
WAIT_S = 5.0


def data_dir(arg):
    return os.path.abspath(arg) if arg else os.path.abspath(os.path.join(HERE, '..', 'data'))


def drop_dir(data):
    return os.path.join(data, 'secret', 'drop')


def write_drop(data, op):
    for d in (os.path.join(data, 'secret'), drop_dir(data)):
        os.makedirs(d, mode=0o700, exist_ok=True)
        os.chmod(d, 0o700)
    ns = '%d' % time.time_ns()
    path = os.path.join(drop_dir(data), ns + '.json')
    tmp = path + '.tmp'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(op, f, ensure_ascii=False)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    return ns


def wait_done(data, ns, wait_s=WAIT_S):
    p = os.path.join(drop_dir(data), ns + '.done')
    end = time.time() + wait_s
    while time.time() < end:
        if os.path.exists(p):
            try:
                with open(p, encoding='utf-8') as f:
                    res = json.load(f)
            except (OSError, ValueError):
                time.sleep(0.1)
                continue
            try:
                os.remove(p)
            except OSError:
                pass
            return res if isinstance(res, dict) else {}
        time.sleep(0.1)
    return None


def secrets_word(n):
    return '%d secret%s' % (n, '' if n == 1 else 's')


def clock(ms):
    try:
        d = datetime.fromtimestamp(int(ms) / 1000)
    except (TypeError, ValueError, OverflowError, OSError):
        return 'later'
    h = d.hour % 12 or 12
    return '%d:%02d %s' % (h, d.minute, 'am' if d.hour < 12 else 'pm')


REFUSED = {
    'kid': 'Not kept: that crosses his fixed line.',
    'minor': 'Not kept: that crosses his fixed line.',
    'empty': 'Not kept: there was nothing to keep.',
    'size': 'Not kept: a secret can be up to 16,000 characters.',
    'gone': "That one isn't there any more.",
    'text': "Not kept: those characters couldn't be read.",
}


def say(res, done_word):
    if res is None:
        return "He'll have it next time he's running."
    if res.get('ok'):
        n = res.get('n') if isinstance(res.get('n'), int) else 0
        return '%s (%s)' % (done_word, secrets_word(n))
    why = res.get('why')
    if why == 'kid' and res.get('until'):
        return "He's stepped away; he'll have it when he's back at %s." % clock(res['until'])
    return REFUSED.get(why, 'Not kept.')


def read_words(prompt, stdin=None):
    stdin = stdin or sys.stdin
    if stdin.isatty():
        return getpass.getpass(prompt)
    line = stdin.readline()
    return line[:-1] if line.endswith('\n') else line


def listing(data, out):
    p = os.path.join(data, 'secret', 'secrets.json')
    try:
        with open(p, encoding='utf-8') as f:
            v = json.load(f)
    except (OSError, ValueError):
        v = {}
    items = v.get('items') if isinstance(v, dict) and isinstance(v.get('items'), list) else []
    if not items:
        out.write('No secrets on file.\n')
        return 0
    for x in items:
        if not isinstance(x, dict):
            continue
        try:
            day = datetime.fromtimestamp(int(x.get('at') or 0) / 1000).strftime('%a %d %b %Y')
        except (TypeError, ValueError, OverflowError, OSError):
            day = '?'
        line = '%s  given %s  %s' % (x.get('id'), day, x.get('how') or '')
        if x.get('changed'):
            line += '  changed'
        line += '  told %d' % len(x.get('told') or [])
        out.write(line + '\n')
    return 0


def main(argv=None, stdin=None, out=None):
    out = out or sys.stdout
    ap = argparse.ArgumentParser(prog='secret.py', description='Give Taylor a secret, or take one back.')
    ap.add_argument('op', choices=('give', 'list', 'replace', 'take'))
    ap.add_argument('id', nargs='?')
    ap.add_argument('--data', default=None, help='his data folder (default: data/ in his folder)')
    a = ap.parse_args(argv)
    data = data_dir(a.data)
    if a.op == 'list':
        return listing(data, out)
    if a.op == 'give':
        text = read_words('Secret for Taylor: ', stdin)
        ns = write_drop(data, {'op': 'give', 'text': text, 'how': 'termux'})
        out.write(say(wait_done(data, ns), 'He has it.') + '\n')
        return 0
    if a.op == 'replace':
        if not a.id:
            out.write('Which one? python tools/secret.py list shows them.\n')
            return 2
        text = read_words('New words for it: ', stdin)
        ns = write_drop(data, {'op': 'replace', 'id': a.id, 'text': text})
        out.write(say(wait_done(data, ns), 'Changed.') + '\n')
        return 0
    if a.op == 'take':
        if not a.id:
            out.write('Which one? python tools/secret.py list shows them, or: take all\n')
            return 2
        op = {'op': 'take', 'all': True} if a.id == 'all' else {'op': 'take', 'id': a.id}
        ns = write_drop(data, op)
        out.write(say(wait_done(data, ns), 'Taken back.') + '\n')
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
