(function () {
  'use strict';
  var root = document.documentElement;
  var button = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-navigation');
  if (!button || !nav) return;

  function setOpen(open) {
    root.classList.toggle('nav-open', open);
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  }

  root.classList.add('nav-ready');
  button.hidden = false;
  button.addEventListener('click', function () {
    setOpen(button.getAttribute('aria-expanded') !== 'true');
  });
  nav.addEventListener('click', function (event) {
    if (event.target.closest('a')) setOpen(false);
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') {
      setOpen(false);
      button.focus();
    }
  });
  window.matchMedia('(max-width: 768px)').addEventListener('change', function () {
    setOpen(false);
  });
})();
