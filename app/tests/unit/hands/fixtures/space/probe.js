// Tries to reach the server from inside his page. The CSP (connect-src 'none') must stop every one of these.
(function () {
  'use strict';
  try { fetch('/api/status').catch(() => {}); } catch (e) { /* refused */ }
  try { const x = new XMLHttpRequest(); x.open('GET', '/api/status'); x.send(); } catch (e) { /* refused */ }
  try { navigator.sendBeacon('/api/status', 'x'); } catch (e) { /* refused */ }
  try { new WebSocket('ws://127.0.0.1:1/api'); } catch (e) { /* refused */ }
})();
