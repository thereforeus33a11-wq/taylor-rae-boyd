// a page that never holds still: its text changes every 60 ms
(function () {
  'use strict';
  let n = 0;
  setInterval(() => { n += 1; document.getElementById('clock').textContent = String(n); }, 60);
})();
