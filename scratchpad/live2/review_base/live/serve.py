#!/usr/bin/env python3
"""Taylor live: the small local server that runs on your phone (Termux) or a computer.

It serves this folder to the browser and forwards Taylor's thinking, voice and hearing calls to Venice.
Your Venice key stays on this device, in venice_key.txt next to this file (or the VENICE_API_KEY
environment variable). It is never sent to the browser.

    python serve.py              then open http://localhost:8765 in Chrome on the same device
    python serve.py --port 9000

Only plain Python 3 is needed (no packages). Her memory is saved in data/memory.json.
"""
import argparse
import html
import http.server
import ipaddress
import json
import os
import re
import socket
import socketserver
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')
VENICE = 'https://api.venice.ai/api/v1'
ROUTES = {'/api/chat': '/chat/completions', '/api/speech': '/audio/speech', '/api/transcribe': '/audio/transcriptions'}
os.makedirs(DATA, exist_ok=True)


def venice_key():
    k = os.environ.get('VENICE_API_KEY', '').strip()
    if not k:
        p = os.path.join(ROOT, 'venice_key.txt')
        if os.path.exists(p):
            k = open(p, encoding='utf-8').read().strip()
    return k


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.mjs': 'text/javascript', '.js': 'text/javascript', '.wasm': 'application/wasm',
                      '.task': 'application/octet-stream', '.md': 'text/plain; charset=utf-8', '.json': 'application/json'}

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        if '/api/' in (args[0] if args else ''):
            sys.stderr.write('%s  %s\n' % (time.strftime('%H:%M:%S'), fmt % args))

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        # cross-origin isolation lets her on-phone voice use several CPU cores
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        super().end_headers()

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/api/status':
            return self._json(200, {'key': bool(venice_key()), 'time': time.time()})
        if path == '/api/memory':
            p = os.path.join(DATA, 'memory.json')
            if os.path.exists(p):
                return self._json(200, json.load(open(p, encoding='utf-8')))
            return self._json(200, {})
        if path.startswith('/data/') or path.endswith('venice_key.txt') or path.endswith('.py'):
            return self._json(404, {'error': 'not here'})
        return super().do_GET()

    def do_POST(self):
        path = self.path.split('?')[0]
        n = int(self.headers.get('Content-Length') or 0)
        body = self.rfile.read(n) if n else b''
        if path == '/api/memory':
            try:
                obj = json.loads(body.decode('utf-8'))
            except ValueError:
                return self._json(400, {'error': 'bad json'})
            p = os.path.join(DATA, 'memory.json')
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(obj, f, ensure_ascii=False, indent=1)
            os.replace(tmp, p)
            return self._json(200, {'ok': True})
        if path == '/api/diary':
            with open(os.path.join(DATA, 'diary.jsonl'), 'a', encoding='utf-8') as f:
                f.write(body.decode('utf-8', 'replace').strip() + '\n')
            return self._json(200, {'ok': True})
        if path == '/api/fetch':
            return self._fetch_page(body)
        if path not in ROUTES:
            return self._json(404, {'error': 'unknown route'})
        stream = False
        if path == '/api/chat':
            try:
                stream = bool(json.loads(body.decode('utf-8')).get('stream'))
            except ValueError:
                pass
        headers = {'Content-Type': self.headers.get('Content-Type', 'application/json')}
        k = venice_key()
        if k:
            headers['Authorization'] = 'Bearer ' + k
        req = urllib.request.Request(VENICE + ROUTES[path], data=body, headers=headers, method='POST')
        t0 = time.time()
        if stream:
            return self._stream(req, path, t0)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data, code, ctype = r.read(), r.status, r.headers.get('Content-Type', 'application/octet-stream')
        except urllib.error.HTTPError as e:
            data, code, ctype = e.read(), e.code, e.headers.get('Content-Type', 'application/json')
        except Exception as e:  # network down, timeout
            return self._json(502, {'error': str(e)})
        sys.stderr.write('%s  %s -> %d in %.1fs (%d bytes)\n' % (time.strftime('%H:%M:%S'), path, code, time.time() - t0, len(data)))
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


    def _stream(self, req, path, t0):
        # Pass Venice's server-sent events straight through, chunk by chunk, so she can start speaking early.
        try:
            r = urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header('Content-Type', e.headers.get('Content-Type', 'application/json'))
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        except Exception as e:
            return self._json(502, {'error': str(e)})
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', r.headers.get('Content-Type', 'text/event-stream'))
        self.end_headers()
        n = 0
        try:
            while True:
                chunk = r.read1(4096) if hasattr(r, 'read1') else r.read(1024)
                if not chunk:
                    break
                n += len(chunk)
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # she was interrupted and the page dropped the stream
        finally:
            r.close()
        sys.stderr.write('%s  %s (stream) %d bytes in %.1fs\n' % (time.strftime('%H:%M:%S'), path, n, time.time() - t0))

    def _fetch_page(self, body):
        # Lets her read a public web page. Only http(s), never this phone's own network.
        try:
            url = json.loads(body.decode('utf-8')).get('url', '')
        except ValueError:
            return self._json(400, {'error': 'bad json'})
        u = urllib.parse.urlparse(url)
        if u.scheme not in ('http', 'https') or not u.hostname:
            return self._json(400, {'error': 'only http(s) links'})
        try:
            for info in socket.getaddrinfo(u.hostname, None):
                ip = ipaddress.ip_address(info[4][0])
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                    return self._json(400, {'error': 'not a public address'})
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 14) TaylorReader/1.0'})
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read(2_000_000)
                ctype = r.headers.get('Content-Type', '')
                charset = r.headers.get_content_charset() or 'utf-8'
        except Exception as e:
            return self._json(502, {'error': str(e)[:200]})
        text = raw.decode(charset, 'replace')
        title = ''
        if 'html' in ctype or '<html' in text[:2000].lower():
            m = re.search(r'<title[^>]*>(.*?)</title>', text, re.S | re.I)
            title = html.unescape(m.group(1).strip()) if m else ''
            text = re.sub(r'(?is)<(script|style|noscript|svg|head)[^>]*>.*?</\1>', ' ', text)
            text = re.sub(r'(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr)>', '\n', text)
            text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
        text = re.sub(r'[ \t\r\f\v]+', ' ', text)
        text = re.sub(r'\n\s*\n+', '\n', text).strip()
        return self._json(200, {'url': url, 'title': title, 'text': text[:12000]})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--host', default='127.0.0.1', help='keep 127.0.0.1 so nobody else on your Wi-Fi can use your key')
    a = ap.parse_args()
    if not venice_key():
        print('Note: no Venice key found. Put it in venice_key.txt next to serve.py (one line), then restart.')
    print('Taylor is at http://localhost:%d  (Ctrl+C to stop)' % a.port)
    Server((a.host, a.port), Handler).serve_forever()


if __name__ == '__main__':
    main()
