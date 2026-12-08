// Small progressive enhancements; every page is fully readable without this script.
(function () {
  var root = document.documentElement;

  // Theme toggle (the initial theme is set inline in <head> to avoid a flash).
  document.querySelector('.theme').addEventListener('click', function () {
    var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    localStorage.setItem('theme', next);
  });

  // Mobile drawer for the chapter list.
  var menu = document.querySelector('.menu');
  var scrim = document.querySelector('.scrim');
  function drawer(open) {
    document.body.classList.toggle('drawer-open', open);
    menu.setAttribute('aria-expanded', String(open));
    scrim.hidden = !open;
  }
  menu.addEventListener('click', function () {
    drawer(!document.body.classList.contains('drawer-open'));
  });
  scrim.addEventListener('click', function () { drawer(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') drawer(false); });

  // Keep the active chapter visible in a long sidebar.
  var active = document.querySelector('.sidebar .active');
  if (active) active.scrollIntoView({ block: 'center' });

  // Copy buttons on code blocks.
  document.querySelectorAll('pre.code .copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var code = btn.parentElement.querySelector('code').innerText;
      navigator.clipboard.writeText(code).then(function () {
        btn.textContent = 'کپی شد';
        btn.classList.add('done');
        setTimeout(function () { btn.textContent = 'کپی'; btn.classList.remove('done'); }, 1500);
      });
    });
  });

  // Reading progress bar.
  var bar = document.querySelector('.progress span');
  function progress() {
    var max = document.body.scrollHeight - innerHeight;
    bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, scrollY / max) : 0) + ')';
  }
  addEventListener('scroll', progress, { passive: true });
  progress();

  // Highlight the section being read in the on-page table of contents.
  var links = Array.prototype.slice.call(document.querySelectorAll('.toc a'));
  if (links.length && 'IntersectionObserver' in window) {
    var byId = {};
    links.forEach(function (a) { byId[decodeURIComponent(a.hash.slice(1))] = a; });
    var current = null;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var a = byId[e.target.id];
        if (!a) return;
        if (current) current.classList.remove('on');
        current = a;
        a.classList.add('on');
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    Object.keys(byId).forEach(function (id) {
      var h = document.getElementById(id);
      if (h) observer.observe(h);
    });
  }

  // Opening a link to an anchor inside a closed <details> opens it.
  function openTarget() {
    if (!location.hash) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    for (var p = el; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    if (el) el.scrollIntoView();
  }
  addEventListener('hashchange', openTarget);
  openTarget();
})();
