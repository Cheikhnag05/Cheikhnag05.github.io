// Mobile nav toggle + active link highlighting
document.addEventListener('DOMContentLoaded', function () {
  var header = document.querySelector('.site-header');
  var toggle = document.querySelector('.nav-toggle');
  if (toggle && header) {
    toggle.addEventListener('click', function () {
      header.classList.toggle('open');
    });
  }

  // Highlight the current page's nav link based on data-page attribute
  var current = document.body.getAttribute('data-page');
  if (current) {
    document.querySelectorAll('.nav-links a[data-page]').forEach(function (a) {
      if (a.getAttribute('data-page') === current) {
        a.classList.add('active');
      }
    });
  }
});
