/* =========================================================
   theme.js — dark/light theme toggle, persisted in localStorage.
   Dark is the default "signal" aesthetic; light swaps CSS
   variables defined under :root[data-theme="light"] in style.css.
   Runs before i18n.js/main.js so there's no flash of the wrong theme.
   ========================================================= */

(function () {
  function getTheme() {
    try {
      var stored = localStorage.getItem('cg_theme');
      if (stored === 'light' || stored === 'dark') return stored;
    } catch (e) {}
    return 'dark';
  }

  function setTheme(theme) {
    try { localStorage.setItem('cg_theme', theme); } catch (e) {}
    apply(theme);
  }

  function apply(theme) {
    if (theme === 'light') {
      document.documentElement.setAttribute('data-theme', 'light');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
    document.querySelectorAll('.theme-toggle button').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-theme') === theme);
    });
  }

  // Apply immediately (before DOMContentLoaded) to avoid a flash of dark
  // theme on a light-theme visitor's repeat visit.
  var initial = getTheme();
  if (initial === 'light') {
    document.documentElement.setAttribute('data-theme', 'light');
  }

  document.addEventListener('DOMContentLoaded', function () {
    apply(initial);
    document.querySelectorAll('.theme-toggle button').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setTheme(btn.getAttribute('data-theme'));
      });
    });
  });

  window.CG_THEME = { setTheme: setTheme, getTheme: getTheme };
})();
