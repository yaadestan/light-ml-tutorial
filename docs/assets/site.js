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
    else if (p.ratio > 0.05) {
      var pctRead = Math.round(p.ratio * 100);
      a.style.setProperty('--read', pctRead + '%');
      a.classList.add('reading');
      a.title = pctRead + '٪ از این صفحه را خوانده‌ای';
    }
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

  // Diagrams: zoom and pan. Buttons zoom, dragging pans, two fingers pinch, Ctrl/⌘ + wheel zooms
  // at the cursor (a plain wheel keeps scrolling the page), double-click resets, and the full-screen
  // button opens the diagram over the page.
  document.addEventListener('lmt:diagrams', function () {
    document.querySelectorAll('pre.mermaid').forEach(function (pre) {
      var svg = pre.querySelector('svg');
      if (!svg || pre.closest('.dg')) return;
      var box = document.createElement('figure');
      box.className = 'dg';
      box.innerHTML = '<div class="dg-bar" role="toolbar" aria-label="بزرگ‌نمایی نمودار">' +
        '<button type="button" data-z="in" aria-label="بزرگ‌تر">+</button>' +
        '<button type="button" data-z="out" aria-label="کوچک‌تر">−</button>' +
        '<button type="button" data-z="fit" aria-label="اندازه‌ی اول">⟲</button>' +
        '<button type="button" data-z="full" aria-label="تمام‌صفحه">⛶</button></div>' +
        '<div class="dg-view"></div><figcaption class="dg-hint">برای جابه‌جایی بکشید · Ctrl + چرخ موس یا دو انگشت برای زوم</figcaption>';
      pre.parentNode.insertBefore(box, pre);
      var view = box.querySelector('.dg-view');
      view.appendChild(pre);
      var s = 1, x = 0, y = 0;
      var apply = function () {
        svg.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
        box.classList.toggle('zoomed', s !== 1 || x !== 0 || y !== 0);
      };
      // Zooms by factor k around point (px, py) in view coordinates, keeping that point still.
      var zoom = function (k, px, py) {
        var r = view.getBoundingClientRect();
        if (px === undefined) { px = r.width / 2; py = r.height / 2; }
        var ns = Math.min(8, Math.max(0.5, s * k));
        var o = svg.getBoundingClientRect();
        var ox = o.left - r.left - x, oy = o.top - r.top - y; // the svg's untransformed offset
        x = px - ox - (px - ox - x) * (ns / s);
        y = py - oy - (py - oy - y) * (ns / s);
        s = ns;
        apply();
      };
      var fit = function () { s = 1; x = 0; y = 0; apply(); };
      svg.style.transformOrigin = '0 0';
      box.querySelector('.dg-bar').addEventListener('click', function (e) {
        var z = e.target.closest('button') && e.target.closest('button').dataset.z;
        if (z === 'in') zoom(1.3);
        else if (z === 'out') zoom(1 / 1.3);
        else if (z === 'fit') fit();
        else if (z === 'full') {
          if (document.fullscreenElement === box) document.exitFullscreen();
          else if (box.requestFullscreen) box.requestFullscreen().catch(function () { box.classList.toggle('dg-full'); });
          else box.classList.toggle('dg-full');
          fit();
        }
      });
      document.addEventListener('fullscreenchange', fit);
      view.addEventListener('wheel', function (e) {
        if (!e.ctrlKey && !e.metaKey && !document.fullscreenElement && !box.classList.contains('dg-full')) return;
        e.preventDefault();
        var r = view.getBoundingClientRect();
        zoom(Math.exp(-e.deltaY * 0.002), e.clientX - r.left, e.clientY - r.top);
      }, { passive: false });
      view.addEventListener('dblclick', fit);
      var pts = new Map(), last = null;
      var spread = function () {
        var p = Array.from(pts.values());
        return { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), cx: (p[0].x + p[1].x) / 2, cy: (p[0].y + p[1].y) / 2 };
      };
      view.addEventListener('pointerdown', function (e) {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        view.setPointerCapture(e.pointerId);
        pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
        last = pts.size === 2 ? spread() : null;
        box.classList.add('grab');
      });
      view.addEventListener('pointermove', function (e) {
        var p = pts.get(e.pointerId);
        if (!p) return;
        if (pts.size === 1) { x += e.clientX - p.x; y += e.clientY - p.y; apply(); }
        p.x = e.clientX; p.y = e.clientY;
        if (pts.size === 2 && last) {
          var now = spread(), r = view.getBoundingClientRect();
          x += now.cx - last.cx; y += now.cy - last.cy;
          zoom(now.d / last.d, now.cx - r.left, now.cy - r.top);
          last = now;
        }
      });
      var up = function (e) {
        pts.delete(e.pointerId);
        last = pts.size === 2 ? spread() : null;
        if (!pts.size) box.classList.remove('grab');
      };
      view.addEventListener('pointerup', up);
      view.addEventListener('pointercancel', up);
    });
  });

  // Opening a link to an anchor inside a closed <details> opens it.
  function openTarget() {
    if (!location.hash) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    for (var p = el; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    if (el) el.scrollIntoView();
  }
  addEventListener('hashchange', openTarget);
  openTarget();

  // Full-screen image lightbox modal with zoom in/out, pan, double-click, pinch, and keyboard controls.
  // Local query helpers: the viewer code below uses them, and nothing else in this file defines them.
  var $ = function (sel, rootEl) { return (rootEl || document).querySelector(sel); };
  var $$ = function (sel, rootEl) { return Array.prototype.slice.call((rootEl || document).querySelectorAll(sel)); };
  var imgs = $$('.content img');
  if (imgs.length) {
    var modal = document.createElement('div');
    modal.className = 'img-modal';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-label', 'نمای بزرگ تصویر');
    modal.innerHTML =
      '<div class="im-top">' +
        '<div class="im-controls" role="toolbar" aria-label="ابزار بزرگ‌نمایی تصویر">' +
          '<button class="im-btn" type="button" data-im="in" title="بزرگ‌نمایی (+)" aria-label="بزرگ‌نمایی">' +
            '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35M11 8v6M8 11h6"/></svg>' +
          '</button>' +
          '<button class="im-btn im-pct" type="button" data-im="fit" title="بازنشانی به اندازه‌ی اصلی (0)" aria-label="بازنشانی بزرگ‌نمایی">100%</button>' +
          '<button class="im-btn" type="button" data-im="out" title="کوچک‌نمایی (-)" aria-label="کوچک‌نمایی">' +
            '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35M8 11h6"/></svg>' +
          '</button>' +
          '<button class="im-btn" type="button" data-im="fit" title="تنظیم در صفحه (0)" aria-label="تنظیم در صفحه">بازنشانی</button>' +
        '</div>' +
        '<div class="im-close-wrap">' +
          '<button class="im-btn im-close" type="button" data-im="close" title="بستن (Esc)" aria-label="بستن">' +
            '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
          '</button>' +
        '</div>' +
      '</div>' +
      '<div class="im-stage"><div class="im-wrap"><img alt=""></div></div>' +
      '<div class="im-foot">' +
        '<div class="im-cap"></div>' +
        '<div class="im-hint">اسکرول برای زوم · دوبار کلیک برای بزرگ‌نمایی · کشیدن با موس برای جابه‌جایی · Esc برای بستن</div>' +
      '</div>';
    document.body.appendChild(modal);

    var stage = $('.im-stage', modal);
    var wrap = $('.im-wrap', modal);
    var pic = $('img', wrap);
    var pct = $('.im-pct', modal);
    var cap = $('.im-cap', modal);
    var closeBtn = $('.im-close', modal);
    var s = 1, x = 0, y = 0, triggerEl = null;

    function apply(animate) {
      wrap.classList.toggle('anim', !!animate);
      wrap.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
      pct.textContent = Math.round(s * 100) + '%';
    }
    function reset(animate) {
      s = 1; x = 0; y = 0;
      apply(animate);
    }
    function zoomAt(factor, px, py, animate) {
      wrap.classList.remove('anim');
      var r = stage.getBoundingClientRect();
      if (px === undefined) { px = r.width / 2; py = r.height / 2; }
      var ns = Math.min(6, Math.max(0.5, s * factor));
      var o = wrap.getBoundingClientRect();
      var ox = o.left - r.left - x;
      var oy = o.top - r.top - y;
      x = px - ox - (px - ox - x) * (ns / s);
      y = py - oy - (py - oy - y) * (ns / s);
      s = ns;
      apply(animate);
    }
    function openModal(img) {
      triggerEl = img;
      pic.src = img.currentSrc || img.src;
      pic.alt = img.alt || '';
      cap.textContent = img.alt || '';
      reset(false);
      modal.classList.add('open');
      document.body.classList.add('im-open');
      closeBtn.focus();
    }
    function closeModal() {
      if (!modal.classList.contains('open')) return;
      modal.classList.remove('open');
      document.body.classList.remove('im-open');
      if (triggerEl) triggerEl.focus();
      triggerEl = null;
    }

    imgs.forEach(function (img) {
      img.setAttribute('tabindex', '0');
      img.setAttribute('role', 'button');
      img.setAttribute('aria-label', img.alt ? 'بزرگ‌نمایی تصویر: ' + img.alt : 'بزرگ‌نمایی تصویر');
      img.addEventListener('click', function () { openModal(img); });
      img.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openModal(img); }
      });
    });

    modal.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-im]');
      if (!btn) return;
      var act = btn.dataset.im;
      if (act === 'in') zoomAt(1.3, undefined, undefined, true);
      else if (act === 'out') zoomAt(1 / 1.3, undefined, undefined, true);
      else if (act === 'fit') reset(true);
      else if (act === 'close') closeModal();
    });

    stage.addEventListener('wheel', function (e) {
      e.preventDefault();
      var r = stage.getBoundingClientRect();
      zoomAt(Math.exp(-e.deltaY * 0.0022), e.clientX - r.left, e.clientY - r.top, false);
    }, { passive: false });

    stage.addEventListener('dblclick', function (e) {
      var r = stage.getBoundingClientRect();
      if (s > 1.05) reset(true);
      else zoomAt(2.2, e.clientX - r.left, e.clientY - r.top, true);
    });

    var pts = new Map(), last = null, moved = false, downOnBackdrop = false;
    function spread() {
      var p = Array.from(pts.values());
      return { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), cx: (p[0].x + p[1].x) / 2, cy: (p[0].y + p[1].y) / 2 };
    }
    stage.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      stage.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      last = pts.size === 2 ? spread() : null;
      moved = false;
      // Pointer capture retargets pointerup to the stage, so remember where the press began:
      // only a click that starts on the dark backdrop (not on the picture) closes the viewer.
      if (pts.size === 1) downOnBackdrop = e.target === stage;
      stage.classList.add('grab');
    });
    stage.addEventListener('pointermove', function (e) {
      var p = pts.get(e.pointerId);
      if (!p) return;
      var dx = e.clientX - p.x, dy = e.clientY - p.y;
      if (Math.hypot(dx, dy) > 3) moved = true;
      if (pts.size === 1) { x += dx; y += dy; apply(false); }
      p.x = e.clientX; p.y = e.clientY;
      if (pts.size === 2 && last) {
        var now = spread(), r = stage.getBoundingClientRect();
        x += now.cx - last.cx; y += now.cy - last.cy;
        zoomAt(now.d / last.d, now.cx - r.left, now.cy - r.top, false);
        last = now;
      }
    });
    function pointerEnd(e) {
      pts.delete(e.pointerId);
      last = pts.size === 2 ? spread() : null;
      if (!pts.size) {
        stage.classList.remove('grab');
        if (!moved && downOnBackdrop) closeModal();
      }
    }
    stage.addEventListener('pointerup', pointerEnd);
    stage.addEventListener('pointercancel', pointerEnd);

    document.addEventListener('keydown', function (e) {
      if (!modal.classList.contains('open')) return;
      if (e.key === 'Escape') { e.preventDefault(); closeModal(); }
      else if (e.key === '+' || e.key === '=') { e.preventDefault(); zoomAt(1.3, undefined, undefined, true); }
      else if (e.key === '-') { e.preventDefault(); zoomAt(1 / 1.3, undefined, undefined, true); }
      else if (e.key === '0') { e.preventDefault(); reset(true); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); x += 60; apply(true); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); x -= 60; apply(true); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); y += 60; apply(true); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); y -= 60; apply(true); }
    });
  }

  // Interactive in-browser learning labs (progressive enhancement for <div class="lab" data-lab="...">)
  var labNodes = document.querySelectorAll('.lab[data-lab]');
  if (labNodes.length) {
    var fmt = function (n, d) { return Number(n).toFixed(d === undefined ? 2 : d); };
    var medianOf = function (arr) {
      var s = arr.slice().sort(function (a, b) { return a - b; });
      var m = Math.floor(s.length / 2);
      return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
    };
    var normalizeFa = function (s) {
      var map = {
        '\u064a': '\u06cc', '\u0649': '\u06cc', '\u0643': '\u06a9', '\u06c0': '\u0647',
        '\u0622': '\u0627', '\u0623': '\u0627', '\u0625': '\u0627', '\u0624': '\u0648', '\u0626': '\u06cc'
      };
      var digits = '\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9';
      var arDigits = '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669';
      var out = String(s || '').toLowerCase()
        .replace(/[\u064b-\u065f\u0670\u0640]/g, '')
        .replace(/[\u064a\u0649\u0643\u06c0\u0622\u0623\u0625\u0624\u0626]/g, function (c) { return map[c] || c; })
        .replace(/[\u06f0-\u06f9]/g, function (c) { return String(digits.indexOf(c)); })
        .replace(/[\u0660-\u0669]/g, function (c) { return String(arDigits.indexOf(c)); })
        .replace(/\u200c+/g, ' ')
        .replace(/[،؛؟٪-٭۔]/g, ' ')
        .replace(/[^\u0600-\u06ffa-z0-9\s]/g, ' ')
        .replace(/\s+/g, ' ')
        .trim();
      return out;
    };
    var fnvHash = function (str, buckets) {
      var h = 2166136261;
      for (var i = 0; i < str.length; i++) {
        h ^= str.charCodeAt(i);
        h = Math.imul(h, 16777619);
      }
      return (h >>> 0) % (buckets || 64);
    };
    var levDist = function (a, b) {
      var m = a.length, n = b.length;
      if (!m) return n;
      if (!n) return m;
      var prev = new Array(n + 1), curr = new Array(n + 1);
      for (var j = 0; j <= n; j++) prev[j] = j;
      for (var i = 1; i <= m; i++) {
        curr[0] = i;
        for (var k = 1; k <= n; k++) {
          var cost = a[i - 1] === b[k - 1] ? 0 : 1;
          curr[k] = Math.min(prev[k] + 1, curr[k - 1] + 1, prev[k - 1] + cost);
        }
        var tmp = prev; prev = curr; curr = tmp;
      }
      return prev[n];
    };
    var levRatio = function (a, b) {
      var tot = a.length + b.length;
      if (!tot) return 100;
      return Math.max(0, (1 - levDist(a, b) / Math.max(a.length, b.length)) * 100);
    };
    var charNgrams = function (text, n) {
      var s = ' ' + text + ' ';
      var set = new Set();
      if (s.length < n) { set.add(s); return set; }
      for (var i = 0; i <= s.length - n; i++) set.add(s.slice(i, i + n));
      return set;
    };

    var labs = {
      robust: function (el) {
        var base = [20, 22, 23, 25, 26, 28];
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: میانگین در برابر میانه و MAD</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">اسلایدر مقدار هفتم (داده پرت) را تکان بده و ببین چطور <strong>میانگین و انحراف معیار</strong> منفجر می‌شوند، اما <strong>میانه و MAD</strong> تکان نمی‌خورند.</p>' +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-v="25">حالت عادی (25)</button>' +
            '<button type="button" class="lab-chip" data-v="90">نویز ملایم (90)</button>' +
            '<button type="button" class="lab-chip" data-v="350">داده پرت شدید (350)</button>' +
          '</div>' +
          '<div class="lab-controls"><div class="lab-row">' +
            '<label for="lab-r-x">مقدار نقطه‌ی هفتم:</label>' +
            '<input id="lab-r-x" type="range" min="10" max="500" step="1" value="25">' +
            '<span class="lab-val" data-out="x">25</span>' +
          '</div></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric accent"><small>میانگین (Mean)</small><strong data-out="mean">0</strong></div>' +
            '<div class="lab-metric accent"><small>انحراف معیار (Std)</small><strong data-out="std">0</strong></div>' +
            '<div class="lab-metric brand"><small>میانه (Median)</small><strong data-out="med">0</strong></div>' +
            '<div class="lab-metric brand"><small>MAD (مقیاس‌دار 1.48×)</small><strong data-out="mad">0</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 600 96" role="img" aria-label="نمودار نقطه‌ای داده و میانگین در برابر میانه"></svg>';

        var slider = el.querySelector('input[type="range"]');
        var svg = el.querySelector('svg');
        var setOut = function (k, v) { el.querySelector('[data-out="' + k + '"]').textContent = v; };
        var render = function () {
          var x = Number(slider.value);
          var arr = base.concat([x]);
          var mean = arr.reduce(function (a, b) { return a + b; }, 0) / arr.length;
          var std = Math.sqrt(arr.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / arr.length);
          var med = medianOf(arr);
          var mad = medianOf(arr.map(function (v) { return Math.abs(v - med); })) * 1.4826;
          setOut('x', x);
          setOut('mean', fmt(mean, 1));
          setOut('std', fmt(std, 1));
          setOut('med', fmt(med, 1));
          setOut('mad', fmt(mad, 1));

          var maxV = Math.max(100, x + 20);
          var px = function (v) { return 30 + (v / maxV) * 540; };
          var dots = base.map(function (v) {
            return '<circle cx="' + fmt(px(v), 1) + '" cy="54" r="5" fill="var(--brand)" opacity="0.8"/>';
          }).join('');
          svg.innerHTML =
            '<line x1="30" y1="54" x2="570" y2="54" stroke="var(--line)" stroke-width="2"/>' +
            '<line x1="' + fmt(px(med), 1) + '" y1="16" x2="' + fmt(px(med), 1) + '" y2="82" stroke="var(--brand)" stroke-width="2.5"/>' +
            '<text x="' + fmt(px(med), 1) + '" y="13" text-anchor="middle" font-size="11" fill="var(--brand-ink)" font-weight="700">Median</text>' +
            '<line x1="' + fmt(px(mean), 1) + '" y1="24" x2="' + fmt(px(mean), 1) + '" y2="86" stroke="var(--accent)" stroke-width="2.5" stroke-dasharray="4 3"/>' +
            '<text x="' + fmt(px(mean), 1) + '" y="93" text-anchor="middle" font-size="11" fill="var(--accent)" font-weight="700">Mean</text>' +
            dots +
            '<circle cx="' + fmt(px(x), 1) + '" cy="54" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>';
        };
        slider.addEventListener('input', render);
        el.querySelectorAll('.lab-chip').forEach(function (b) {
          b.addEventListener('click', function () { slider.value = b.dataset.v; render(); });
        });
        render();
      },

      'normal-dist': function (el) {
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: توزیع نرمال و بازه‌های std</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">میانگین (وسط تپه)، <code>std</code> (اندازه‌ی هر قدم) و تعداد قدم‌ها را تغییر بده تا ببینی بازه‌ی رنگی روی منحنی زنگوله‌ای دقیقاً چه اعدادی را پوشش می‌دهد.</p>' +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="1" aria-pressed="true">±1 std (68%)</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="2" aria-pressed="false">±2 std (95%)</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="3" aria-pressed="false">±3 std (99.7%)</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            '<div class="lab-row"><label for="lab-n-mu">میانگین (mean):</label><input id="lab-n-mu" data-in="mu" type="range" min="140" max="200" step="1" value="170"><span class="lab-val" data-out="mu">170</span></div>' +
            '<div class="lab-row"><label for="lab-n-sd">انحراف معیار (std):</label><input id="lab-n-sd" data-in="sd" type="range" min="2" max="25" step="1" value="10"><span class="lab-val" data-out="sd">10</span></div>' +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>بازه‌ی پوششی</small><strong data-out="rng" dir="ltr">[160, 180]</strong></div>' +
            '<div class="lab-metric accent"><small>سهم داده‌های داخل بازه</small><strong data-out="pct">68.3%</strong></div>' +
            '<div class="lab-metric"><small>بیرونِ بازه (کمیاب)</small><strong data-out="out">31.7%</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 600 190" role="img" aria-label="منحنی زنگوله‌ای توزیع نرمال"></svg>';

        var inMu = el.querySelector('[data-in="mu"]');
        var inSd = el.querySelector('[data-in="sd"]');
        var svg = el.querySelector('svg');
        var k = 1;
        var pctMap = { 1: ['68.3%', '31.7%'], 2: ['95.4%', '4.6%'], 3: ['99.7%', '0.3%'] };
        var setOut = function (name, v) { el.querySelector('[data-out="' + name + '"]').textContent = v; };

        var render = function () {
          var mu = Number(inMu.value), sd = Number(inSd.value);
          var lo = mu - k * sd, hi = mu + k * sd;
          setOut('mu', mu);
          setOut('sd', sd);
          setOut('rng', '[' + lo + ', ' + hi + ']');
          setOut('pct', pctMap[k][0]);
          setOut('out', pctMap[k][1]);

          // Plot z in [-4, 4] mapped cleanly to x in [36, 564]
          var px = function (z) { return 300 + (z / 4) * 264; };
          var py = function (z) { return 152 - Math.exp(-0.5 * z * z) * 122; };
          var curve = [], area = [];
          for (var i = -80; i <= 80; i++) {
            var z = i / 20;
            curve.push((i === -80 ? 'M' : 'L') + fmt(px(z), 1) + ' ' + fmt(py(z), 1));
          }
          area.push('M' + fmt(px(-k), 1) + ' 152');
          for (var j = -k * 20; j <= k * 20; j++) {
            var zj = j / 20;
            area.push('L' + fmt(px(zj), 1) + ' ' + fmt(py(zj), 1));
          }
          area.push('L' + fmt(px(k), 1) + ' 152 Z');

          var ticks = [-3, -2, -1, 0, 1, 2, 3].map(function (t) {
            var tx = fmt(px(t), 1);
            var val = mu + t * sd;
            var bold = (t === 0 || t === -k || t === k) ? ' font-weight="700" fill="var(--ink)"' : ' fill="var(--muted)"';
            return '<line x1="' + tx + '" y1="152" x2="' + tx + '" y2="158" stroke="var(--line)" stroke-width="1.5"/>' +
              '<text x="' + tx + '" y="172" text-anchor="middle" font-size="11"' + bold + '>' + val + '</text>' +
              '<text x="' + tx + '" y="185" text-anchor="middle" direction="ltr" unicode-bidi="embed" font-size="10" fill="var(--muted)">' + (t === 0 ? 'mean' : (t > 0 ? '+' + t + 'σ' : t + 'σ')) + '</text>';
          }).join('');

          svg.innerHTML =
            '<path d="' + area.join(' ') + '" fill="var(--brand)" opacity="0.22"/>' +
            '<line x1="36" y1="152" x2="564" y2="152" stroke="var(--line)" stroke-width="1.5"/>' +
            '<line x1="300" y1="24" x2="300" y2="152" stroke="var(--brand)" stroke-width="1.5" stroke-dasharray="4 3"/>' +
            '<path d="' + curve.join(' ') + '" fill="none" stroke="var(--brand)" stroke-width="3"/>' +
            '<text x="300" y="96" text-anchor="middle" font-size="15" font-weight="700" fill="var(--brand-ink)">' + pctMap[k][0] + '</text>' +
            ticks;
        };

        inMu.addEventListener('input', render);
        inSd.addEventListener('input', render);
        el.querySelectorAll('.lab-chip').forEach(function (b) {
          b.addEventListener('click', function () {
            k = Number(b.dataset.k);
            el.querySelectorAll('.lab-chip').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
            render();
          });
        });
        render();
      },

      sigmoid: function (el) {
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: تبدیل Logit به احتمال با Sigmoid</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">امتیاز خطی مدل (<code>z</code> یا log-odds) را تغییر بده و ببین چطور sigmoid آن را همیشه بین ۰ و ۱ نگه می‌دارد.</p>' +
          '<div class="lab-controls"><div class="lab-row">' +
            '<label for="lab-s-z">امتیاز خطی (z):</label>' +
            '<input id="lab-s-z" type="range" min="-6" max="6" step="0.1" value="0">' +
            '<span class="lab-val" data-out="z">0.0</span>' +
          '</div></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>Log-Odds (z)</small><strong data-out="zv">0.0</strong></div>' +
            '<div class="lab-metric"><small>Odds = eᶻ</small><strong data-out="odds">1.00</strong></div>' +
            '<div class="lab-metric brand"><small>احتمال P = σ(z)</small><strong data-out="prob">50.0%</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 600 180" role="img" aria-label="منحنی تابع Sigmoid"></svg>';

        var slider = el.querySelector('input[type="range"]');
        var svg = el.querySelector('svg');
        var setOut = function (k, v) { el.querySelector('[data-out="' + k + '"]').textContent = v; };
        var pathPts = [];
        for (var i = -60; i <= 60; i += 2) {
          var zz = i / 10;
          var pp = 1 / (1 + Math.exp(-zz));
          var x0 = 40 + ((zz + 6) / 12) * 520;
          var y0 = 155 - pp * 130;
          pathPts.push((i === -60 ? 'M' : 'L') + fmt(x0, 1) + ' ' + fmt(y0, 1));
        }
        var curvePath = pathPts.join(' ');
        var render = function () {
          var z = Number(slider.value);
          var p = 1 / (1 + Math.exp(-z));
          var odds = Math.exp(z);
          setOut('z', fmt(z, 1));
          setOut('zv', fmt(z, 1));
          setOut('odds', odds > 100 ? fmt(odds, 0) : fmt(odds, 2));
          setOut('prob', fmt(p * 100, 1) + '%');

          var cx = 40 + ((z + 6) / 12) * 520;
          var cy = 155 - p * 130;
          svg.innerHTML =
            '<line x1="40" y1="155" x2="560" y2="155" stroke="var(--line)" stroke-width="1.5"/>' +
            '<line x1="300" y1="20" x2="300" y2="155" stroke="var(--line)" stroke-width="1.5" stroke-dasharray="4 4"/>' +
            '<line x1="40" y1="90" x2="560" y2="90" stroke="var(--line)" stroke-width="1" stroke-dasharray="3 3"/>' +
            '<text x="28" y="29" font-size="11" fill="var(--muted)">1.0</text>' +
            '<text x="28" y="94" font-size="11" fill="var(--muted)">0.5</text>' +
            '<text x="28" y="159" font-size="11" fill="var(--muted)">0.0</text>' +
            '<text x="300" y="172" text-anchor="middle" font-size="11" fill="var(--muted)">z = 0</text>' +
            '<path d="' + curvePath + '" fill="none" stroke="var(--brand)" stroke-width="3"/>' +
            '<line x1="' + fmt(cx, 1) + '" y1="155" x2="' + fmt(cx, 1) + '" y2="' + fmt(cy, 1) + '" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="3 3"/>' +
            '<line x1="40" y1="' + fmt(cy, 1) + '" x2="' + fmt(cx, 1) + '" y2="' + fmt(cy, 1) + '" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="3 3"/>' +
            '<circle cx="' + fmt(cx, 1) + '" cy="' + fmt(cy, 1) + '" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2.5"/>';
        };
        slider.addEventListener('input', render);
        render();
      },

      'persian-ngram': function (el) {
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: نرمال‌سازی فارسی، char_wb و Hashing</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">هر متن فارسی دلخواه (با نیم‌فاصله، ي/ك عربی، ارقام فارسی یا علائم) بنویس و خروجی <code>normalize_fa</code>، n-gramهای حرفی <code>char_wb(2..4)</code> و شماره‌ی سطل hash را زنده ببین.</p>' +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-t="می‌خوام کیک بخرم، شماره ۱۲۳۴۵">نیم‌فاصله و عدد</button>' +
            '<button type="button" class="lab-chip" data-t="يک کلمهٔ عربي و كیبرد فارسی">ي و ك عربی</button>' +
            '<button type="button" class="lab-chip" data-t="پیتزایِ داغ!!! ارسال خیلی دیر بود">علائم و اعراب</button>' +
          '</div>' +
          '<div class="lab-controls"><div class="lab-row">' +
            '<label for="lab-pn-in">متن ورودی:</label>' +
            '<input id="lab-pn-in" type="text" value="می‌خوام کیک بخرم، شماره ۱۲۳۴۵">' +
          '</div></div>' +
          '<div class="lab-out"><strong>متن نرمال‌شده: </strong><span data-out="norm"></span></div>' +
          '<p class="lab-note"><strong>نمونه‌ی n-gramهای <code>char_wb(2..4)</code> و سطل هش (mod 64)</strong> — مجموع: <strong data-out="cnt">0</strong> توکن</p>' +
          '<div class="lab-tags" data-out="tags"></div>';

        var inp = el.querySelector('input[type="text"]');
        var normEl = el.querySelector('[data-out="norm"]');
        var cntEl = el.querySelector('[data-out="cnt"]');
        var tagsEl = el.querySelector('[data-out="tags"]');
        var render = function () {
          var norm = normalizeFa(inp.value);
          normEl.textContent = norm || '(خالی)';
          var words = norm ? norm.split(' ') : [];
          var grams = [];
          words.forEach(function (w) {
            var padded = ' ' + w + ' ';
            for (var n = 2; n <= 4; n++) {
              for (var i = 0; i <= padded.length - n; i++) {
                grams.push(padded.slice(i, i + n));
              }
            }
          });
          cntEl.textContent = String(grams.length);
          tagsEl.innerHTML = '';
          grams.slice(0, 36).forEach(function (g) {
            var span = document.createElement('span');
            span.className = 'lab-tag';
            var txt = document.createElement('span');
            txt.textContent = g.replace(/ /g, '␣');
            var code = document.createElement('code');
            code.textContent = '#' + fnvHash(g, 64);
            span.appendChild(txt);
            span.appendChild(code);
            tagsEl.appendChild(span);
          });
        };
        inp.addEventListener('input', render);
        el.querySelectorAll('.lab-chip').forEach(function (b) {
          b.addEventListener('click', function () { inp.value = b.dataset.t; render(); });
        });
        render();
      },

      fuzzy: function (el) {
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: مقایسه‌ی معیارهای شباهت متنی</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">دو رشته‌ی فارسی را مقایسه کن تا ببینی چرا <code>ratio</code> ساده در برابر جابه‌جایی یا کلمه‌ی اضافه افت می‌کند، اما <code>token_sort</code> و <code>token_set</code> مقاومت می‌کنند.</p>' +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-a="کافه لمیز ولیعصر" data-b="ولیعصر کافه لمیز شعبه ۱">کلمه‌ی اضافه + جابه‌جایی</button>' +
            '<button type="button" class="lab-chip" data-a="رستوران شاندیز جردن" data-b="جردن رستوران شاندیز">جابه‌جایی کلمات</button>' +
            '<button type="button" class="lab-chip" data-a="داروخانه شبانه‌روزی رازی" data-b="داروخانه شبانه روزی راضی">تایپو + نیم‌فاصله</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            '<div class="lab-row"><label for="lab-f-a">رشته‌ی اول:</label><input id="lab-f-a" type="text" value="کافه لمیز ولیعصر"></div>' +
            '<div class="lab-row"><label for="lab-f-b">رشته‌ی دوم:</label><input id="lab-f-b" type="text" value="ولیعصر کافه لمیز شعبه ۱"></div>' +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>فاصله‌ی Levenshtein</small><strong data-out="dist">0</strong></div>' +
          '</div>' +
          '<div class="lab-bars" data-out="bars"></div>';

        var inA = el.querySelector('#lab-f-a');
        var inB = el.querySelector('#lab-f-b');
        var distEl = el.querySelector('[data-out="dist"]');
        var barsEl = el.querySelector('[data-out="bars"]');
        var render = function () {
          var a = normalizeFa(inA.value);
          var b = normalizeFa(inB.value);
          var dist = levDist(a, b);
          distEl.textContent = String(dist) + ' ویرایش';

          var rSimple = levRatio(a, b);
          var tokA = a ? a.split(' ') : [];
          var tokB = b ? b.split(' ') : [];
          var sortA = tokA.slice().sort().join(' ');
          var sortB = tokB.slice().sort().join(' ');
          var rSort = levRatio(sortA, sortB);

          var setA = new Set(tokA), setB = new Set(tokB);
          var inter = [], diffA = [], diffB = [];
          setA.forEach(function (t) { if (setB.has(t)) inter.push(t); else diffA.push(t); });
          setB.forEach(function (t) { if (!setA.has(t)) diffB.push(t); });
          inter.sort(); diffA.sort(); diffB.sort();
          var sInter = inter.join(' ');
          var s1 = (sInter + ' ' + diffA.join(' ')).trim();
          var s2 = (sInter + ' ' + diffB.join(' ')).trim();
          var rSet = Math.max(levRatio(sInter, s1), levRatio(sInter, s2), levRatio(s1, s2));

          var gA = charNgrams(a, 3), gB = charNgrams(b, 3);
          var gInter = 0;
          gA.forEach(function (g) { if (gB.has(g)) gInter++; });
          var gUnion = gA.size + gB.size - gInter;
          var rJac = gUnion ? (gInter / gUnion) * 100 : 100;

          var rows = [
            ['ratio', rSimple],
            ['token_sort_ratio', rSort],
            ['token_set_ratio', rSet],
            ['Jaccard 3-gram', rJac]
          ];
          barsEl.innerHTML = rows.map(function (r) {
            return '<div class="lab-bar-row">' +
              '<span class="lab-bar-label">' + r[0] + '</span>' +
              '<div class="lab-bar-track"><div class="lab-bar-fill" style="width:' + fmt(r[1], 1) + '%"></div></div>' +
              '<span class="lab-bar-num">' + fmt(r[1], 0) + '%</span>' +
            '</div>';
          }).join('');
        };
        inA.addEventListener('input', render);
        inB.addEventListener('input', render);
        el.querySelectorAll('.lab-chip').forEach(function (b) {
          b.addEventListener('click', function () { inA.value = b.dataset.a; inB.value = b.dataset.b; render(); });
        });
        render();
      },

      'ets-alpha': function (el) {
        var series = [42, 46, 39, 44, 41, 47, 40, 45, 43, 46, 41, 44, 78, 84, 75, 81, 86, 79, 83, 80, 85, 77, 82, 84];
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: اثر پارامتر α در هموارسازی نمایی (ETS)</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">در روز ۱۳ یک جهش سطح رخ می‌دهد. مقدار <code>α</code> را کم و زیاد کن تا تعادل بین «نرم بودن در برابر نویز» و «واکنش سریع به تغییر سطح» را با چشم ببینی.</p>' +
          '<div class="lab-controls"><div class="lab-row">' +
            '<label for="lab-e-a">پارامتر α (وزن امروز):</label>' +
            '<input id="lab-e-a" type="range" min="0.05" max="0.95" step="0.05" value="0.30">' +
            '<span class="lab-val" data-out="a">0.30</span>' +
          '</div></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>خطای ۱-گام (MAE)</small><strong data-out="mae">0</strong></div>' +
            '<div class="lab-metric"><small>نیمه‌عمر حافظه (روز)</small><strong data-out="hl">0</strong></div>' +
            '<div class="lab-metric accent"><small>رفتار مدل</small><strong data-out="mood">-</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 600 185" role="img" aria-label="نمودار سری زمانی و پیش‌بینی ETS"></svg>';

        var slider = el.querySelector('input[type="range"]');
        var svg = el.querySelector('svg');
        var setOut = function (k, v) { el.querySelector('[data-out="' + k + '"]').textContent = v; };
        var render = function () {
          var a = Number(slider.value);
          var level = series[0];
          var pred = [level];
          var errSum = 0;
          for (var i = 1; i < series.length; i++) {
            pred.push(level);
            errSum += Math.abs(series[i] - level);
            level = a * series[i] + (1 - a) * level;
          }
          var mae = errSum / (series.length - 1);
          var hl = Math.log(0.5) / Math.log(1 - a);
          setOut('a', fmt(a, 2));
          setOut('mae', fmt(mae, 2));
          setOut('hl', fmt(hl, 1));
          setOut('mood', a < 0.2 ? 'خیلی کند و نرم' : (a > 0.65 ? 'سریع ولی پرنویز' : 'متعادل'));

          var px = function (i) { return 36 + (i / (series.length - 1)) * 536; };
          var py = function (v) { return 160 - ((v - 30) / 65) * 135; };
          var pAct = series.map(function (v, i) { return (i ? 'L' : 'M') + fmt(px(i), 1) + ' ' + fmt(py(v), 1); }).join(' ');
          var pPrd = pred.map(function (v, i) { return (i ? 'L' : 'M') + fmt(px(i), 1) + ' ' + fmt(py(v), 1); }).join(' ');
          svg.innerHTML =
            '<line x1="36" y1="160" x2="572" y2="160" stroke="var(--line)" stroke-width="1.5"/>' +
            '<line x1="' + fmt(px(12), 1) + '" y1="18" x2="' + fmt(px(12), 1) + '" y2="160" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="4 4"/>' +
            '<text x="' + fmt(px(12) + 6, 1) + '" y="28" font-size="11" fill="var(--accent)">جهش سطح</text>' +
            '<path d="' + pAct + '" fill="none" stroke="var(--muted)" stroke-width="2" opacity="0.7"/>' +
            '<path d="' + pPrd + '" fill="none" stroke="var(--brand)" stroke-width="3"/>' +
            '<text x="42" y="176" font-size="11" fill="var(--muted)">خاکستری: مقدار واقعی | سبزآبی: پیش‌بینی ETS با α=' + fmt(a, 2) + '</text>';
        };
        slider.addEventListener('input', render);
        render();
      },

      'cost-threshold': function (el) {
        var samples = [
          [0.06, 0], [0.09, 0], [0.12, 0], [0.15, 0], [0.18, 1],
          [0.21, 0], [0.24, 0], [0.28, 1], [0.33, 0], [0.38, 1],
          [0.42, 0], [0.47, 1], [0.52, 0], [0.58, 1], [0.64, 1],
          [0.71, 0], [0.76, 1], [0.83, 1], [0.89, 1], [0.94, 1]
        ];
        var logits = [2.4, 1.1, 0.2];
        var labels = ['کلاس ۱ (z=2.4)', 'کلاس ۲ (z=1.1)', 'کلاس ۳ (z=0.2)'];
        el.innerHTML =
          '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: آستانه‌ی مبتنی بر هزینه و Temperature Scaling</h4><span class="lab-badge">آزمایش زنده</span></div>' +
          '<p class="lab-desc">هزینه‌ی از دست دادن یک مورد مثبت (<code>C_FN</code>) و هزینه‌ی هشدار اشتباه (<code>C_FP</code>) را عوض کن و ببین چرا آستانه‌ی بهینه تقریباً همیشه غیر از <code>0.50</code> است.</p>' +
          '<div class="lab-controls">' +
            '<div class="lab-row"><label for="lab-c-cfn">هزینه‌ی FN (C_FN):</label><input id="lab-c-cfn" data-in="cfn" type="range" min="1" max="20" step="1" value="5"><span class="lab-val" data-out="cfn">5</span></div>' +
            '<div class="lab-row"><label for="lab-c-cfp">هزینه‌ی FP (C_FP):</label><input id="lab-c-cfp" data-in="cfp" type="range" min="1" max="5" step="1" value="1"><span class="lab-val" data-out="cfp">1</span></div>' +
            '<div class="lab-row"><label for="lab-c-th">آستانه‌ی فعلی (t):</label><input id="lab-c-th" data-in="th" type="range" min="0.05" max="0.95" step="0.01" value="0.50"><span class="lab-val" data-out="th">0.50</span></div>' +
          '</div>' +
          '<div class="lab-chips"><button type="button" class="lab-chip" data-act="opt">تنظیم خودکار روی آستانه‌ی بهینه‌ی تئوری t*</button><button type="button" class="lab-chip" data-act="half">بازگشت به 0.50</button></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>آستانه‌ی بهینه t*</small><strong data-out="topt">0.17</strong></div>' +
            '<div class="lab-metric accent"><small>هزینه‌ی کل (با t فعلی)</small><strong data-out="cost">0</strong></div>' +
            '<div class="lab-metric"><small>هزینه در t=0.50</small><strong data-out="c50">0</strong></div>' +
            '<div class="lab-metric"><small>FP / FN</small><strong data-out="fpfn">0 / 0</strong></div>' +
          '</div>' +
          '<div class="lab-split">' +
            '<p class="lab-desc" style="margin-bottom:10px"><strong>تنظیم دما (Temperature Scaling):</strong> دمای <code>T</code> را تغییر بده؛ کلاس برنده عوض نمی‌شود اما میزان اعتمادِ مدل نرم یا تیز می‌شود.</p>' +
            '<div class="lab-controls"><div class="lab-row"><label for="lab-c-temp">دمای T:</label><input id="lab-c-temp" data-in="temp" type="range" min="0.3" max="3.0" step="0.1" value="1.0"><span class="lab-val" data-out="temp">1.0</span></div></div>' +
            '<div class="lab-bars" data-out="sbars"></div>' +
          '</div>';

        var inCfn = el.querySelector('[data-in="cfn"]');
        var inCfp = el.querySelector('[data-in="cfp"]');
        var inTh = el.querySelector('[data-in="th"]');
        var inTemp = el.querySelector('[data-in="temp"]');
        var setOut = function (k, v) { el.querySelector('[data-out="' + k + '"]').textContent = v; };
        var evalCost = function (th, cfn, cfp) {
          var fp = 0, fn = 0;
          samples.forEach(function (s) {
            var pred = s[0] >= th ? 1 : 0;
            if (pred === 1 && s[1] === 0) fp++;
            if (pred === 0 && s[1] === 1) fn++;
          });
          return { fp: fp, fn: fn, cost: fp * cfp + fn * cfn };
        };
        var render = function () {
          var cfn = Number(inCfn.value), cfp = Number(inCfp.value), th = Number(inTh.value), T = Number(inTemp.value);
          var topt = cfp / (cfp + cfn);
          var cur = evalCost(th, cfn, cfp);
          var ref = evalCost(0.5, cfn, cfp);
          setOut('cfn', cfn); setOut('cfp', cfp); setOut('th', fmt(th, 2)); setOut('temp', fmt(T, 1));
          setOut('topt', fmt(topt, 2)); setOut('cost', cur.cost); setOut('c50', ref.cost);
          setOut('fpfn', cur.fp + ' / ' + cur.fn);

          var exps = logits.map(function (z) { return Math.exp(z / T); });
          var sumE = exps.reduce(function (a, b) { return a + b; }, 0);
          el.querySelector('[data-out="sbars"]').innerHTML = exps.map(function (e, idx) {
            var pct = (e / sumE) * 100;
            return '<div class="lab-bar-row">' +
              '<span class="lab-bar-label">' + labels[idx] + '</span>' +
              '<div class="lab-bar-track"><div class="lab-bar-fill" style="width:' + fmt(pct, 1) + '%"></div></div>' +
              '<span class="lab-bar-num">' + fmt(pct, 1) + '%</span>' +
            '</div>';
          }).join('');
        };
        [inCfn, inCfp, inTh, inTemp].forEach(function (i) { i.addEventListener('input', render); });
        el.querySelector('[data-act="opt"]').addEventListener('click', function () {
          var cfn = Number(inCfn.value), cfp = Number(inCfp.value);
          inTh.value = fmt(cfp / (cfp + cfn), 2);
          render();
        });
        el.querySelector('[data-act="half"]').addEventListener('click', function () {
          inTh.value = '0.50';
          render();
        });
        render();
      }
    };

    labNodes.forEach(function (el) {
      var fn = labs[el.dataset.lab];
      if (fn) fn(el);
    });
  }
})();
