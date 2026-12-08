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

  // Reading position, kept only in this browser (localStorage): where the reader stopped on each
  // page, which page they read last, and which pages they finished. Nothing leaves the device.
  var page = document.body.dataset.page;
  var base = document.body.dataset.root || '';
  var KEY = 'lmt:reading';
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY)) || { pages: {} }; } catch (e) { return { pages: {} }; }
  }
  function save(state) {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* storage full or disabled */ }
  }
  var heads = Array.prototype.slice.call(document.querySelectorAll('.content h2[id], .content h3[id]'));
  function position() {
    var max = document.body.scrollHeight - innerHeight;
    var ratio = max > 0 ? Math.min(1, scrollY / max) : 1;
    var at = null;
    for (var i = 0; i < heads.length; i++) {
      if (heads[i].getBoundingClientRect().top <= 120) at = heads[i]; else break;
    }
    return { ratio: ratio, id: at ? at.id : '', section: at ? at.textContent.trim() : '' };
  }
  var state = load();
  var saved = state.pages[page];
  var timer = 0;
  function remember() {
    var pos = position();
    var s = load();
    var prev = s.pages[page] || {};
    s.pages[page] = {
      ratio: pos.ratio,
      id: pos.id,
      section: pos.section,
      title: document.querySelector('.content h1') ? document.querySelector('.content h1').textContent.trim() : document.title,
      done: prev.done || pos.ratio > 0.92,
      at: Date.now(),
    };
    s.last = page;
    save(s);
  }
  // Only a page the reader actually scrolled is recorded: opening a page and leaving at once must
  // not overwrite where they really stopped.
  var moved = false;
  addEventListener('scroll', function () {
    if (scrollY > 200) moved = true;
    if (!moved) return;
    clearTimeout(timer);
    timer = setTimeout(remember, 400);
  }, { passive: true });
  addEventListener('pagehide', function () { if (moved) remember(); });

  // Finished pages get a tick in the chapter list; pages in progress show how far.
  document.querySelectorAll('.sidebar a[data-page]').forEach(function (a) {
    var p = state.pages[a.dataset.page];
    if (!p) return;
    if (p.done) a.classList.add('read');
    else if (p.ratio > 0.05) a.style.setProperty('--read', Math.round(p.ratio * 100) + '%'), a.classList.add('reading');
  });

  // "Continue where you left off" on this page (only when no anchor was asked for).
  var here = document.querySelector('.resume-here');
  if (saved && !location.hash && saved.ratio > 0.08 && !saved.done) {
    here.innerHTML = '<span>آخرین بار تا <strong></strong> خوانده بودی.</span><button type="button" class="resume-go">ادامه از همان‌جا</button><button type="button" class="resume-x" aria-label="بستن">×</button>';
    here.querySelector('strong').textContent = saved.section || Math.round(saved.ratio * 100) + '٪ این صفحه';
    here.hidden = false;
    here.querySelector('.resume-go').addEventListener('click', function () {
      var target = saved.id && document.getElementById(saved.id);
      if (target) target.scrollIntoView(); else scrollTo(0, saved.ratio * (document.body.scrollHeight - innerHeight));
      here.hidden = true;
    });
    here.querySelector('.resume-x').addEventListener('click', function () { here.hidden = true; });
  }

  // "Continue reading" link to the last page read, shown on the other pages.
  var last = state.last && state.last !== page ? state.pages[state.last] : null;
  var resume = document.querySelector('.resume');
  if (last && !last.done) {
    resume.href = base + state.last + (last.id ? '#' + encodeURIComponent(last.id) : '');
    resume.innerHTML = '<span>ادامه‌ی خواندن</span><strong></strong><small></small>';
    resume.querySelector('strong').textContent = last.title;
    resume.querySelector('small').textContent = last.section || '';
    resume.hidden = false;
  }

  // Fixed corner promo: appears after a short scroll or a few seconds, cycles through the course
  // slides, steps aside while an in-page ad or the footer is on screen, and stays closed for the
  // rest of the browser session once the reader closes it.
  var promo = document.querySelector('.promo');
  var PROMO_KEY = 'lmt:promo-closed';
  var closedAt = 0;
  try { closedAt = Number(sessionStorage.getItem(PROMO_KEY)) || 0; } catch (e) { /* storage disabled */ }
  if (promo && !closedAt) {
    var slides = promo.querySelectorAll('.promo-slide');
    var dots = promo.querySelectorAll('.promo-dots i');
    var current = 0, shown = false, promoTimer = 0;
    var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var hoverable = matchMedia('(hover: hover)').matches;
    // Held while the mouse rests on the card or a keyboard user is inside it (a click that only
    // leaves focus behind does not count, so the card never gets stuck after a click).
    var held = function () {
      try { return (hoverable && promo.matches(':hover')) || promo.matches(':has(:focus-visible)'); } catch (e) { return false; }
    };
    // Its own timer variable: sharing one with the reading-progress debounce let every scroll cancel it.
    var schedule = function (ms) {
      clearTimeout(promoTimer);
      promoTimer = setTimeout(function () {
        if (held() || document.hidden) return schedule(1000);
        go(current + 1);
        schedule(6000);
      }, ms);
    };
    var go = function (n) {
      slides[current].classList.remove('on');
      slides[current].setAttribute('aria-hidden', 'true');
      slides[current].tabIndex = -1;
      dots[current].classList.remove('on');
      current = n % slides.length;
      slides[current].classList.add('on');
      slides[current].removeAttribute('aria-hidden');
      slides[current].removeAttribute('tabindex');
      dots[current].classList.add('on');
    };
    var check = function (force) {
      var max = document.documentElement.scrollHeight - innerHeight;
      if (shown || !(force === true || max < 400 || scrollY / max > 0.1)) return;
      shown = true;
      removeEventListener('scroll', check);
      promo.hidden = false;
      requestAnimationFrame(function () { promo.classList.add('in'); space(); });
      if (!still && slides.length > 1) schedule(6000);
    };
    // Reserves room under the ToC for the card while it is on screen.
    var space = function () {
      var on = promo.isConnected && promo.classList.contains('in') && !promo.classList.contains('away');
      root.style.setProperty('--promo-h', on ? promo.offsetHeight + 28 + 'px' : '0px');
    };
    addEventListener('resize', space);
    addEventListener('scroll', check, { passive: true });
    setTimeout(function () { check(true); }, 4000);
    promo.querySelector('.promo-x').addEventListener('click', function () {
      clearTimeout(promoTimer);
      promo.remove();
      space();
      try { sessionStorage.setItem(PROMO_KEY, String(Date.now())); } catch (e) { /* storage disabled */ }
    });
    if ('IntersectionObserver' in window) {
      var onScreen = new Set();
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) onScreen.add(en.target); else onScreen.delete(en.target); });
        promo.classList.toggle('away', onScreen.size > 0);
        space();
      });
      document.querySelectorAll('.ad, .foot').forEach(function (el) { io.observe(el); });
    }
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
