document.addEventListener('DOMContentLoaded', function () {
  // Mobile nav toggle
  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.nav-toggle');
  if (toggle && header) {
    toggle.addEventListener('click', function () {
      header.classList.toggle('open');
    });
  }

  // Active nav link
  var current = document.body.getAttribute('data-page');
  if (current) {
    document.querySelectorAll('.nav-links a[data-page]').forEach(function (a) {
      if (a.getAttribute('data-page') === current) a.classList.add('active');
    });
  }

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll-reveal — progressive enhancement only. A generous rootMargin
  // catches fast/instant scrolls, and a hard timeout guarantees nothing
  // ever stays invisible (deep links, back/forward cache, reduced-motion
  // edge cases, or a scroll that skips rendering intermediate frames).
  var revealEls = document.querySelectorAll('.reveal');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.01, rootMargin: '150px 0px 150px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });

    // Safety net: force-reveal anything still hidden after a short grace
    // period, so content can never be permanently stuck invisible.
    setTimeout(function () {
      revealEls.forEach(function (el) {
        if (!el.classList.contains('is-visible')) {
          el.classList.add('is-visible');
          io.unobserve(el);
        }
      });
    }, 1800);
  }

  // Count-up stat numbers: <span class="count-up" data-target="8" data-suffix="M+">
  var counters = document.querySelectorAll('.count-up');
  function animateCounter(el) {
    var target = parseFloat(el.getAttribute('data-target') || '0');
    var suffix = el.getAttribute('data-suffix') || '';
    var decimals = el.getAttribute('data-decimals') ? parseInt(el.getAttribute('data-decimals'), 10) : 0;
    if (reduceMotion) {
      el.textContent = target.toFixed(decimals) + suffix;
      return;
    }
    var duration = 1100;
    var start = null;
    function step(ts) {
      if (!start) start = ts;
      var progress = Math.min((ts - start) / duration, 1);
      var eased = 1 - Math.pow(1 - progress, 3);
      var val = target * eased;
      el.textContent = val.toFixed(decimals) + suffix;
      if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var countedFlags = new WeakSet();
  function markCounted(el) { countedFlags.add(el); animateCounter(el); }
  if (counters.length) {
    if (!('IntersectionObserver' in window)) {
      counters.forEach(markCounted);
    } else {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting && !countedFlags.has(entry.target)) {
            markCounted(entry.target);
            cio.unobserve(entry.target);
          }
        });
      }, { threshold: 0.01, rootMargin: '150px 0px 150px 0px' });
      counters.forEach(function (el) { cio.observe(el); });
      // Safety net: guarantee every counter reaches its final value.
      setTimeout(function () {
        counters.forEach(function (el) {
          if (!countedFlags.has(el)) { markCounted(el); cio.unobserve(el); }
        });
      }, 1800);
    }
  }

  // Animate bar-compare / funnel bar widths in from 0 on scroll
  var growEls = document.querySelectorAll('[data-grow-width]');
  var grownFlags = new WeakSet();
  function growBar(el) {
    grownFlags.add(el);
    requestAnimationFrame(function () {
      el.style.transition = 'width 1s cubic-bezier(.2,.7,.2,1)';
      el.style.width = el.getAttribute('data-grow-width');
    });
  }
  if (growEls.length) {
    if (!('IntersectionObserver' in window) || reduceMotion) {
      growEls.forEach(function (el) { el.style.width = el.getAttribute('data-grow-width'); });
    } else {
      var gio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting && !grownFlags.has(entry.target)) {
            growBar(entry.target);
            gio.unobserve(entry.target);
          }
        });
      }, { threshold: 0.01, rootMargin: '150px 0px 150px 0px' });
      growEls.forEach(function (el) { gio.observe(el); });
      // Safety net: guarantee every bar reaches its final width.
      setTimeout(function () {
        growEls.forEach(function (el) {
          if (!grownFlags.has(el)) { growBar(el); gio.unobserve(el); }
        });
      }, 1800);
    }
  }

  // Header shadow/opacity tweak on scroll (purely cosmetic)
  var hdr = document.querySelector('.site-header');
  if (hdr) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 8) hdr.style.boxShadow = '0 8px 24px -12px rgba(0,0,0,0.35)';
      else hdr.style.boxShadow = 'none';
    }, { passive: true });
  }
});
