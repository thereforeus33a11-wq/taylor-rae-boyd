// sixty chips, for the cap on touchables
(function () {
  'use strict';
  const box = document.getElementById('many');
  for (let i = 0; i < 60; i++) {
    const c = document.createElement('span');
    c.dataset.touch = 'chip';
    c.textContent = 'c' + i;
    box.append(c);
  }
  window.Space.wire();
})();
