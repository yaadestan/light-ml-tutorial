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
    // Mirror of code/ch02_common.py normalize_fa: Arabic letter variants to Persian, digits to ASCII, marks removed,
    // ZWNJ and the broken-byte sign to a space. Punctuation and Latin case are KEPT, exactly like the chapter says.
    var normalizeFa = function (s) {
      var map = {
        '\u064a': '\u06cc', '\u0649': '\u06cc', '\u0643': '\u06a9',
        '\u0623': '\u0627', '\u0625': '\u0627', '\u0624': '\u0648', '\u0629': '\u0647'
      };
      return String(s || '')
        .replace(/[\u064a\u0649\u0643\u0623\u0625\u0624\u0629]/g, function (c) { return map[c]; })
        .replace(/[\u06f0-\u06f9]/g, function (c) { return String(c.charCodeAt(0) - 0x06f0); })
        .replace(/[\u0660-\u0669]/g, function (c) { return String(c.charCodeAt(0) - 0x0660); })
        .replace(/[\u064b-\u065f\u0670\u0640]/g, '')
        .replace(/[\u200c\ufffd]/g, ' ')
        .replace(/\s+/g, ' ')
        .trim();
    };
    // 32-bit MurmurHash3 (seed 0) over UTF-8 bytes, the hash scikit-learn's HashingVectorizer uses; bucket = |h| mod n.
    var murmur3 = function (str) {
      var bytes = unescape(encodeURIComponent(str)), len = bytes.length, h = 0, i = 0, k, n4 = len - (len & 3);
      var c1 = 0xcc9e2d51, c2 = 0x1b873593;
      for (; i < n4; i += 4) {
        k = (bytes.charCodeAt(i) & 255) | ((bytes.charCodeAt(i + 1) & 255) << 8) | ((bytes.charCodeAt(i + 2) & 255) << 16) | ((bytes.charCodeAt(i + 3) & 255) << 24);
        k = Math.imul(k, c1); k = (k << 15) | (k >>> 17); k = Math.imul(k, c2);
        h ^= k; h = (h << 13) | (h >>> 19); h = (Math.imul(h, 5) + 0xe6546b64) | 0;
      }
      k = 0;
      switch (len & 3) {
        case 3: k ^= (bytes.charCodeAt(i + 2) & 255) << 16; // falls through
        case 2: k ^= (bytes.charCodeAt(i + 1) & 255) << 8; // falls through
        case 1: k ^= bytes.charCodeAt(i) & 255; k = Math.imul(k, c1); k = (k << 15) | (k >>> 17); k = Math.imul(k, c2); h ^= k;
      }
      h ^= len; h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
      return h | 0;
    };
    var hashBucket = function (str, buckets) { return Math.abs(murmur3(str)) % (buckets || 64); };
    // sklearn char_wb: every word is padded with one space on each side (counted in code points, like Python);
    // a word shorter than n yields its padded form once and ends the loop over n.
    var charWbGrams = function (words, nMin, nMax) {
      var grams = [];
      words.forEach(function (w) {
        var p = Array.from(' ' + w + ' '), n, off;
        for (n = nMin; n <= nMax; n++) {
          off = 0;
          grams.push(p.slice(0, n).join(''));
          while (off + n < p.length) { off++; grams.push(p.slice(off, off + n).join('')); }
          if (off === 0) break;
        }
      });
      return grams;
    };
    var levDist = function (a, b) {
      a = Array.from(a); b = Array.from(b); // code points, like Python strings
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
    var charNgrams = function (text, n) {
      var s = ' ' + text + ' ';
      var set = new Set();
      if (s.length < n) { set.add(s); return set; }
      for (var i = 0; i <= s.length - n; i++) set.add(s.slice(i, i + n));
      return set;
    };

    // ---- small shared helpers for the labs (all private to this block) ----
    // Numbers/Latin snippets inside Persian sentences get an LTR isolate so signs and punctuation stay in place.
    var b = function (v) { return /[؀-ۿ]/.test(String(v)) ? '<bdi>' + v + '</bdi>' : '<bdi dir="ltr">' + v + '</bdi>'; };
    var signed = function (d, n) { return (d >= 0 ? '+' : '-') + fmt(Math.abs(d), n === undefined ? 1 : n); };
    // Python's round() goes to the even neighbour on .5 (round(6.5) = 6); the chapter code uses it for the next date.
    var pyRound = function (v) { var f = Math.floor(v), d = v - f; return d < 0.5 ? f : (d > 0.5 ? f + 1 : (f % 2 === 0 ? f : f + 1)); };
    var clamp = function (v, lo, hi) { return Math.max(lo, Math.min(hi, v)); };
    var setOut = function (el, k, v) { var o = el.querySelector('[data-out="' + k + '"]'); if (o) o.textContent = v; };
    var setHtml = function (el, k, h) { var o = el.querySelector('[data-out="' + k + '"]'); if (o) o.innerHTML = h; };
    var listen = function (node, ev, fn) { if (node) node.addEventListener(ev, fn); };
    var inVal = function (el, k, d) {
      var n = el.querySelector('[data-in="' + k + '"]');
      var v = n ? Number(n.value) : d;
      return isFinite(v) ? v : d;
    };
    var setIn = function (el, k, v) { var n = el.querySelector('[data-in="' + k + '"]'); if (n) n.value = v; };
    // Toggle-style chips show their state with aria-pressed; pred decides which chip is "on".
    var setPressed = function (el, pred) {
      el.querySelectorAll('.lab-chip').forEach(function (c) { c.setAttribute('aria-pressed', String(!!pred(c))); });
    };
    var head = function (title, badge) {
      return '<div class="lab-head"><h4 class="lab-title">آزمایشگاه تعاملی: ' + title + '</h4>' +
        '<span class="lab-badge' + (badge === 'مثال ساختگی' ? ' toy' : '') + '">' + (badge || 'آزمایش زنده') + '</span></div>';
    };
    var tryLine = function (t) { return '<p class="lab-try"><strong>امتحان کن:</strong> ' + t + '</p>'; };
    var insightBox = '<div class="lab-insight" role="status" aria-live="polite" data-out="insight"></div>';
    var srcNote = function (t) { return '<p class="lab-note">' + t + '</p>'; };
    var curLab = ''; // name of the lab being built, so generated ids stay unique on a page
    var rangeRow = function (label, key, attrs, val) {
      var id = 'lab-' + curLab + '-' + key;
      return '<div class="lab-row"><label for="' + id + '">' + label + '</label>' +
        '<input id="' + id + '" data-in="' + key + '" type="range" ' + attrs + ' value="' + val + '">' +
        '<span class="lab-val" data-out="' + key + '">' + val + '</span></div>';
    };
    // SVG text that is Latin/numeric: force LTR so minus signs, sigma and digits never get reordered.
    var tx = function (x, y, s, o) {
      o = o || {};
      return '<text x="' + fmt(x, 1) + '" y="' + fmt(y, 1) + '" text-anchor="' + (o.a || 'middle') + '"' +
        (o.fa ? '' : ' direction="ltr" unicode-bidi="embed"') +
        ' font-size="' + (o.s || 12) + '" fill="' + (o.f || 'var(--muted)') + '"' + (o.w ? ' font-weight="' + o.w + '"' : '') + '>' + s + '</text>';
    };
    var ln = function (x1, y1, x2, y2, stroke, w, dash) {
      return '<line x1="' + fmt(x1, 1) + '" y1="' + fmt(y1, 1) + '" x2="' + fmt(x2, 1) + '" y2="' + fmt(y2, 1) + '" stroke="' + stroke + '" stroke-width="' + w + '"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>';
    };
    var meanOf = function (a) { return a.reduce(function (s, v) { return s + v; }, 0) / a.length; };
    var stdOf = function (a, ddof) {
      var m = meanOf(a);
      return Math.sqrt(a.reduce(function (s, v) { return s + (v - m) * (v - m); }, 0) / (a.length - (ddof || 0)));
    };
    // Linear-interpolation quantile (numpy default): position = q * (n - 1) on the sorted array.
    var quantileLin = function (arr, q) {
      var s = arr.slice().sort(function (a, c) { return a - c; });
      var pos = q * (s.length - 1), lo = Math.floor(pos), hi = Math.ceil(pos);
      return s[lo] + (pos - lo) * (s[hi] - s[lo]);
    };
    // Average ranks (ties share the mean rank, like scipy.stats.rankdata) and Pearson r; Spearman = Pearson on ranks.
    var ranksAvg = function (a) {
      var order = a.map(function (v, i) { return i; }).sort(function (i, j) { return a[i] - a[j]; });
      var r = new Array(a.length), i = 0, j, k, avg;
      while (i < order.length) {
        j = i;
        while (j + 1 < order.length && a[order[j + 1]] === a[order[i]]) j++;
        avg = (i + j) / 2 + 1;
        for (k = i; k <= j; k++) r[order[k]] = avg;
        i = j + 1;
      }
      return r;
    };
    var pearsonR = function (x, y) {
      var mx = meanOf(x), my = meanOf(y), sxy = 0, sxx = 0, syy = 0, i;
      for (i = 0; i < x.length; i++) { sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) * (x[i] - mx); syy += (y[i] - my) * (y[i] - my); }
      return sxx > 0 && syy > 0 ? sxy / Math.sqrt(sxx * syy) : 0;
    };
    var erf = function (x) { // Abramowitz-Stegun 7.1.26, abs error < 1.5e-7
      var sgn = x < 0 ? -1 : 1, a = Math.abs(x), t = 1 / (1 + 0.3275911 * a);
      var y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-a * a);
      return sgn * y;
    };
    var normCdf = function (z) { return 0.5 * (1 + erf(z / Math.SQRT2)); };
    var barRows = function (rows) {
      return rows.map(function (r) {
        return '<div class="lab-bar-row">' +
          '<span class="lab-bar-label">' + r[0] + '</span>' +
          '<div class="lab-bar-track"><div class="lab-bar-fill" style="width:' + fmt(clamp(r[1], 0, 100), 1) + '%"></div></div>' +
          '<span class="lab-bar-num">' + fmt(r[1], r[2] === undefined ? 0 : r[2]) + '%</span>' +
        '</div>';
      }).join('');
    };

    var labs = {
      robust: function (el) {
        var base = [20, 22, 23, 25, 26, 28];
        var stats = function (x) {
          var arr = base.concat([x]);
          var mean = meanOf(arr), med = medianOf(arr);
          return {
            mean: mean, std: stdOf(arr, 0), med: med,
            mad: medianOf(arr.map(function (v) { return Math.abs(v - med); })) * 1.4826
          };
        };
        var ref = stats(25);
        el.innerHTML =
          head('میانگین در برابر میانه و MAD', 'مثال ساختگی') +
          '<p class="lab-desc">شش مقدار عادی ثابت‌اند (20 تا 28) و فقط مقدار هفتم دست توست. ببین کدام آماره‌ها با یک داده‌ی خراب جابه‌جا می‌شوند.</p>' +
          tryLine('اسلایدر را تا 500 بکش: <strong>میانگین و std</strong> با داده‌ی پرت جلو می‌روند، اما <strong>میانه و MAD</strong> تقریباً سر جایشان می‌مانند.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-v="25" aria-pressed="false">حالت عادی (25)</button>' +
            '<button type="button" class="lab-chip" data-v="90" aria-pressed="false">نویز ملایم (90)</button>' +
            '<button type="button" class="lab-chip" data-v="350" aria-pressed="false">داده پرت شدید (350)</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('مقدار نقطه‌ی هفتم:', 'x', 'min="10" max="500" step="1"', 25) + '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric accent"><small>میانگین (mean)</small><strong data-out="mean">0</strong></div>' +
            '<div class="lab-metric accent"><small>انحراف معیار (std)</small><strong data-out="std">0</strong></div>' +
            '<div class="lab-metric brand"><small>میانه (median)</small><strong data-out="med">0</strong></div>' +
            '<div class="lab-metric brand"><small>MAD × 1.4826</small><strong data-out="mad">0</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 104" role="img" aria-label="نمودار نقطه‌ای داده، با خط میانگین و خط میانه"></svg>' +
          insightBox;

        var svg = el.querySelector('svg');
        var render = function () {
          var x = inVal(el, 'x', 25);
          var s = stats(x);
          setOut(el, 'x', x);
          setOut(el, 'mean', fmt(s.mean, 1));
          setOut(el, 'std', fmt(s.std, 1));
          setOut(el, 'med', fmt(s.med, 1));
          setOut(el, 'mad', fmt(s.mad, 1));
          setPressed(el, function (c) { return Number(c.dataset.v) === x; });
          setHtml(el, 'insight', 'میانگین از ' + b(fmt(ref.mean, 1)) + ' به ' + b(fmt(s.mean, 1)) + ' رفت (' + b(signed(s.mean - ref.mean)) + ')، اما میانه از ' +
            b(fmt(ref.med, 1)) + ' به ' + b(fmt(s.med, 1)) + ' (' + b(signed(s.med - ref.med)) + '). انحراف معیار ' + b(fmt(s.std, 1)) + ' شد ولی MAD فقط ' + b(fmt(s.mad, 1)) + '.');

          if (!svg) return;
          var maxV = Math.max(100, x + 20);
          var px = function (v) { return 28 + (v / maxV) * 424; };
          var dots = base.map(function (v) {
            return '<circle cx="' + fmt(px(v), 1) + '" cy="56" r="5" fill="var(--brand)" opacity="0.8"/>';
          }).join('');
          svg.innerHTML =
            ln(28, 56, 452, 56, 'var(--line)', 2) +
            ln(px(s.med), 18, px(s.med), 84, 'var(--brand)', 2.5) +
            tx(px(s.med), 13, 'Median', { f: 'var(--brand-ink)', w: 700 }) +
            ln(px(s.mean), 26, px(s.mean), 88, 'var(--accent)', 2.5, '4 3') +
            tx(px(s.mean), 101, 'Mean', { f: 'var(--accent)', w: 700 }) +
            dots +
            '<circle cx="' + fmt(px(x), 1) + '" cy="56" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>';
        };
        listen(el.querySelector('[data-in="x"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 'x', c.dataset.v); render(); });
        });
        render();
      },

      'normal-dist': function (el) {
        var pctMap = { 1: ['68.3%', '31.7%', 0.3173], 2: ['95.4%', '4.6%', 0.0455], 3: ['99.7%', '0.3%', 0.0027] };
        el.innerHTML =
          head('توزیع نرمال و بازه‌های std', 'مثال ساختگی') +
          '<p class="lab-desc">مثال: قد یک گروه بزرگ از آدم‌ها. میانگین (وسط تپه) و <code>std</code> (پهنای تپه) را تغییر بده؛ بازه‌ی رنگی همیشه همان سهم داده‌ها را می‌پوشاند.</p>' +
          tryLine('پهنای تپه (<code>std</code>) را عوض کن: اعداد بازه تغییر می‌کنند ولی درصدها <strong>ثابت</strong> می‌مانند. بعد x را بکش بالای 190 و z او را ببین.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="1" aria-pressed="true">±1 std (68%)</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="2" aria-pressed="false">±2 std (95%)</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-k="3" aria-pressed="false">±3 std (99.7%)</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            rangeRow('میانگین (mean):', 'mu', 'min="140" max="200" step="1"', 170) +
            rangeRow('انحراف معیار (std):', 'sd', 'min="2" max="25" step="1"', 10) +
            rangeRow('یک فرد با مقدار x:', 'x', 'min="110" max="230" step="1"', 190) +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>بازه‌ی پوششی</small><strong data-out="rng" dir="ltr">[160, 180]</strong></div>' +
            '<div class="lab-metric accent"><small>سهم داده‌های داخل بازه</small><strong data-out="pct">68.3%</strong></div>' +
            '<div class="lab-metric"><small>بیرون از بازه</small><strong data-out="out">31.7%</strong></div>' +
            '<div class="lab-metric"><small>z-score آن فرد</small><strong data-out="z">0.0</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 196" role="img" aria-label="منحنی زنگوله‌ای توزیع نرمال با بازه‌ی رنگی"></svg>' +
          insightBox;

        var svg = el.querySelector('svg');
        var k = 1;
        var render = function () {
          var mu = inVal(el, 'mu', 170), sd = inVal(el, 'sd', 10), xv = inVal(el, 'x', 190);
          var lo = mu - k * sd, hi = mu + k * sd;
          var z = (xv - mu) / sd;
          setOut(el, 'mu', mu); setOut(el, 'sd', sd); setOut(el, 'x', xv);
          setOut(el, 'rng', '[' + lo + ', ' + hi + ']');
          setOut(el, 'pct', pctMap[k][0]);
          setOut(el, 'out', pctMap[k][1]);
          setOut(el, 'z', signed(z, 1));
          setPressed(el, function (c) { return Number(c.dataset.k) === k; });
          var inside = Math.abs(z) <= k;
          setHtml(el, 'insight', 'بازه‌ی ' + b('±' + k + ' std') + ' یعنی ' + b('[' + lo + ', ' + hi + ']') + ' و ' + b(pctMap[k][0]) + ' داده‌ها داخل آن‌اند؛ حدود ' +
            b('1 از هر ' + Math.round(1 / pctMap[k][2])) + ' نفر بیرون می‌افتد. فرد ' + b(xv) + ' روی ' + b(signed(z, 1)) + ' std از میانگین است و ' +
            (inside ? 'داخل بازه' : '<strong>بیرون از بازه</strong>') + ' قرار دارد.');
          if (!svg) return;

          // z in [-4, 4] mapped to x in [30, 450]
          var px = function (zz) { return 240 + (zz / 4) * 210; };
          var py = function (zz) { return 150 - Math.exp(-0.5 * zz * zz) * 112; };
          var curve = [], area = [];
          for (var i = -80; i <= 80; i++) {
            var zi = i / 20;
            curve.push((i === -80 ? 'M' : 'L') + fmt(px(zi), 1) + ' ' + fmt(py(zi), 1));
          }
          area.push('M' + fmt(px(-k), 1) + ' 150');
          for (var j = -k * 20; j <= k * 20; j++) area.push('L' + fmt(px(j / 20), 1) + ' ' + fmt(py(j / 20), 1));
          area.push('L' + fmt(px(k), 1) + ' 150 Z');

          var ticks = [-3, -2, -1, 0, 1, 2, 3].map(function (t) {
            var tp = px(t), edge = (t === 0 || t === -k || t === k);
            return ln(tp, 150, tp, 156, 'var(--line)', 1.5) +
              tx(tp, 170, mu + t * sd, { f: edge ? 'var(--ink)' : 'var(--muted)', w: edge ? 700 : 0 }) +
              tx(tp, 186, t === 0 ? 'mean' : (t > 0 ? '+' + t + 'σ' : '-' + Math.abs(t) + 'σ'), { s: 11 });
          }).join('');
          var zc = clamp(z, -4, 4), mx = px(zc);
          svg.innerHTML =
            '<path d="' + area.join(' ') + '" fill="var(--brand)" opacity="0.22"/>' +
            ln(30, 150, 450, 150, 'var(--line)', 1.5) +
            ln(240, 24, 240, 150, 'var(--brand)', 1.5, '4 3') +
            '<path d="' + curve.join(' ') + '" fill="none" stroke="var(--brand)" stroke-width="3"/>' +
            tx(240, 92, pctMap[k][0], { s: 16, f: 'var(--brand-ink)', w: 700 }) +
            ln(mx, 30, mx, 150, 'var(--accent)', 2, '5 3') +
            '<circle cx="' + fmt(mx, 1) + '" cy="' + fmt(py(zc), 1) + '" r="6" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>' +
            tx(clamp(mx, 60, 420), 20, 'x = ' + xv, { f: 'var(--accent)', w: 700 }) +
            ticks;
        };
        listen(el.querySelector('[data-in="mu"]'), 'input', render);
        listen(el.querySelector('[data-in="sd"]'), 'input', render);
        listen(el.querySelector('[data-in="x"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { k = Number(c.dataset.k) || 1; render(); });
        });
        render();
      },

      sigmoid: function (el) {
        el.innerHTML =
          head('تبدیل Logit به احتمال با Sigmoid', 'آزمایش زنده') +
          '<p class="lab-desc">امتیاز خطی مدل (<code>z</code> یا log-odds) هر عددی می‌تواند باشد؛ sigmoid آن را همیشه به یک احتمال بین 0 و 1 می‌برد.</p>' +
          tryLine('z را به 0 برسان (احتمال دقیقاً 50%)، بعد تا +6 و -6 ببر. ببین منحنی در دو سر صاف می‌شود و «شیب» به صفر می‌رسد.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-z="-4" aria-pressed="false">z = -4</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-z="0" aria-pressed="false">z = 0</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-z="2" aria-pressed="false">z = 2</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-z="5" aria-pressed="false">z = 5</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('امتیاز خطی (z):', 'z', 'min="-6" max="6" step="0.1"', '0.0') + '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>Odds = e^z</small><strong data-out="odds">1.00</strong></div>' +
            '<div class="lab-metric brand"><small>احتمال P = σ(z)</small><strong data-out="prob">50.0%</strong></div>' +
            '<div class="lab-metric accent"><small>شیب منحنی P(1-P)</small><strong data-out="slope">0.250</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 180" role="img" aria-label="منحنی تابع Sigmoid با نقطه‌ی متحرک"></svg>' +
          insightBox;

        var svg = el.querySelector('svg');
        var X = function (zz) { return 40 + ((zz + 6) / 12) * 410; };
        var Y = function (p) { return 150 - p * 120; };
        var pathPts = [];
        for (var i = -60; i <= 60; i += 2) {
          var zz = i / 10;
          pathPts.push((i === -60 ? 'M' : 'L') + fmt(X(zz), 1) + ' ' + fmt(Y(1 / (1 + Math.exp(-zz))), 1));
        }
        var curvePath = pathPts.join(' ');
        var render = function () {
          var z = inVal(el, 'z', 0);
          var p = 1 / (1 + Math.exp(-z));
          var odds = Math.exp(z);
          setOut(el, 'z', fmt(z, 1));
          setOut(el, 'odds', odds > 100 ? fmt(odds, 0) : (odds < 0.01 ? fmt(odds, 4) : fmt(odds, 2)));
          setOut(el, 'prob', fmt(p * 100, 1) + '%');
          setOut(el, 'slope', fmt(p * (1 - p), 3));
          setPressed(el, function (c) { return Number(c.dataset.z) === z; });
          var msg;
          if (Math.abs(z) >= 4) msg = 'اشباع: ' + b('P = ' + fmt(p * 100, 1) + '%') + ' و شیب تقریباً صفر است؛ حتی اگر z را 1 واحد بیشتر کنی، احتمال تقریباً تکان نمی‌خورد.';
          else if (z > 0) msg = 'z مثبت یعنی احتمال بالاتر از 50%. هر +1 در z، odds را حدود ' + b('2.72') + ' برابر می‌کند (' + b('e') + ').';
          else if (z < 0) msg = 'z منفی یعنی احتمال پایین‌تر از 50%. هر -1 در z، odds را بر ' + b('2.72') + ' تقسیم می‌کند.';
          else msg = 'z = 0 یعنی odds برابر 1 و احتمال دقیقاً 50%: مدل هیچ ترجیحی ندارد. اینجا منحنی بیشترین شیب را دارد.';
          setHtml(el, 'insight', msg);
          if (!svg) return;
          var cx = X(z), cy = Y(p);
          svg.innerHTML =
            ln(40, 150, 450, 150, 'var(--line)', 1.5) +
            ln(X(0), 30, X(0), 150, 'var(--line)', 1.5, '4 4') +
            ln(40, Y(0.5), 450, Y(0.5), 'var(--line)', 1, '3 3') +
            tx(34, 34, '1.0', { a: 'end', s: 11 }) + tx(34, 94, '0.5', { a: 'end', s: 11 }) + tx(34, 154, '0.0', { a: 'end', s: 11 }) +
            tx(X(0), 170, 'z = 0', { s: 11 }) + tx(40, 170, '-6', { s: 11 }) + tx(450, 170, '+6', { s: 11 }) +
            '<path d="' + curvePath + '" fill="none" stroke="var(--brand)" stroke-width="3"/>' +
            ln(cx, 150, cx, cy, 'var(--accent)', 1.5, '3 3') +
            ln(40, cy, cx, cy, 'var(--accent)', 1.5, '3 3') +
            '<circle cx="' + fmt(cx, 1) + '" cy="' + fmt(cy, 1) + '" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2.5"/>';
        };
        listen(el.querySelector('[data-in="z"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 'z', c.dataset.z); render(); });
        });
        render();
      },

      'persian-ngram': function (el) {
        el.innerHTML =
          head('نرمال‌سازی فارسی، char_wb و Hashing', 'آزمایش زنده') +
          '<p class="lab-desc">هر متن فارسی دلخواه (با نیم‌فاصله، ي/ك عربی، ارقام فارسی یا علائم) بنویس و خروجی <code>normalize_fa</code>، n-gramهای حرفی <code>char_wb(2..4)</code> و شماره‌ی سطل hash (با MurmurHash3، مثل <code>HashingVectorizer</code>) را زنده ببین.</p>' +
          tryLine('یک بار «می‌خوام» را با نیم‌فاصله و یک بار «میخوام» را بدون آن بنویس؛ یا حرف «ی» را با «ي» عربی عوض کن. اگر متن نرمال‌شده یکی شد، n-gramها و سطل‌ها هم یکی می‌شوند. علامت نگارشی (مثل ویرگول و علامت تعجب) حذف نمی‌شود و به کلمه چسبیده می‌ماند، همان‌طور که فصل می‌گوید.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-t="می‌خوام کیک بخرم، شماره ۱۲۳۴۵">نیم‌فاصله و عدد</button>' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-t="يک کلمهٔ عربي و كیبرد فارسی">ي و ك عربی</button>' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-t="پیتزایِ داغ!!! ارسال خیلی دیر بود">علائم و اعراب</button>' +
          '</div>' +
          '<div class="lab-controls"><div class="lab-row">' +
            '<label for="lab-pn-in">متن ورودی:</label>' +
            '<input id="lab-pn-in" data-in="text" type="text" maxlength="400" value="می‌خوام کیک بخرم، شماره ۱۲۳۴۵">' +
          '</div></div>' +
          '<div class="lab-out"><strong>متن نرمال‌شده: </strong><span data-out="norm"></span></div>' +
          '<p class="lab-note"><strong>نمونه‌ی n-gramهای <code>char_wb(2..4)</code> و سطل هش (mod 64)</strong> — مجموع: <strong data-out="cnt">0</strong> توکن (حداکثر 36 تای اول نمایش داده می‌شود؛ <span dir="ltr">␣</span> یعنی فاصله)</p>' +
          '<div class="lab-tags" data-out="tags"></div>';

        var inp = el.querySelector('[data-in="text"]');
        var tagsEl = el.querySelector('[data-out="tags"]');
        var render = function () {
          var raw = inp ? inp.value : '';
          var norm = normalizeFa(raw);
          setOut(el, 'norm', norm || '(خالی)');
          var grams = charWbGrams(norm ? norm.split(' ') : [], 2, 4);
          setOut(el, 'cnt', String(grams.length));
          setPressed(el, function (c) { return c.dataset.t === raw; });
          if (!tagsEl) return;
          tagsEl.innerHTML = '';
          grams.slice(0, 36).forEach(function (g) {
            var span = document.createElement('span');
            span.className = 'lab-tag';
            var txt = document.createElement('span');
            txt.textContent = g.replace(/ /g, '␣');
            var code = document.createElement('code');
            code.textContent = '#' + hashBucket(g, 64);
            span.appendChild(txt);
            span.appendChild(code);
            tagsEl.appendChild(span);
          });
        };
        listen(inp, 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { if (inp) inp.value = c.dataset.t; render(); });
        });
        render();
      },

      fuzzy: function (el) {
        // rapidfuzz fuzz.ratio is the normalized Indel similarity: 2 * LCS / (len(a) + len(b)).
        var lcsLen = function (a, c) {
          var m = a.length, n = c.length, prev = [], curr = [], j, i, k, t;
          for (j = 0; j <= n; j++) prev[j] = 0;
          for (i = 1; i <= m; i++) {
            curr[0] = 0;
            for (k = 1; k <= n; k++) curr[k] = a[i - 1] === c[k - 1] ? prev[k - 1] + 1 : Math.max(prev[k], curr[k - 1]);
            t = prev; prev = curr; curr = t;
          }
          return prev[n];
        };
        var indelRatio = function (a, c) {
          a = Array.from(a); c = Array.from(c);
          var tot = a.length + c.length;
          return tot ? (200 * lcsLen(a, c)) / tot : 100;
        };
        el.innerHTML =
          head('مقایسه‌ی معیارهای شباهت متنی', 'آزمایش زنده') +
          '<p class="lab-desc">دو رشته‌ی فارسی را مقایسه کن (هر دو اول با <code>normalize_fa</code> تمیز می‌شوند). <code>ratio</code> به ترتیب کلمه‌ها و کلمه‌ی اضافه حساس است، اما <code>token_sort</code> و <code>token_set</code> مقاومت می‌کنند.</p>' +
          tryLine('نمونه‌ی «جابه‌جایی کلمات» را بزن: <code>ratio</code> پایین می‌آید ولی <code>token_sort</code> به 100 می‌رسد. بعد نمونه‌ی «کلمه‌ی اضافه» را بزن و <code>token_set</code> را ببین.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-a="کافه لمیز ولیعصر" data-b="ولیعصر کافه لمیز شعبه 1">کلمه‌ی اضافه + جابه‌جایی</button>' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-a="رستوران شاندیز جردن" data-b="جردن رستوران شاندیز">جابه‌جایی کلمات</button>' +
            '<button type="button" class="lab-chip" aria-pressed="false" data-a="داروخانه شبانه‌روزی رازی" data-b="داروخانه شبانه روزی راضی">تایپو + نیم‌فاصله</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            '<div class="lab-row"><label for="lab-f-a">رشته‌ی اول:</label><input id="lab-f-a" data-in="a" type="text" maxlength="300" value="کافه لمیز ولیعصر"></div>' +
            '<div class="lab-row"><label for="lab-f-b">رشته‌ی دوم:</label><input id="lab-f-b" data-in="b" type="text" maxlength="300" value="ولیعصر کافه لمیز شعبه 1"></div>' +
          '</div>' +
          '<div class="lab-out"><strong>بعد از نرمال‌سازی:</strong> <bdi data-out="na"></bdi> | <bdi data-out="nb"></bdi></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>فاصله‌ی Levenshtein (تعداد ویرایش)</small><strong data-out="dist">0</strong></div>' +
          '</div>' +
          '<div class="lab-bars" data-out="bars"></div>' +
          insightBox;

        var inA = el.querySelector('[data-in="a"]');
        var inB = el.querySelector('[data-in="b"]');
        var render = function () {
          var ra = inA ? inA.value : '', rb = inB ? inB.value : '';
          var a = normalizeFa(ra), c = normalizeFa(rb);
          setOut(el, 'na', a || '(خالی)'); setOut(el, 'nb', c || '(خالی)');
          setOut(el, 'dist', String(levDist(a, c)));
          var rSimple = indelRatio(a, c);
          var tokA = a ? a.split(' ') : [], tokB = c ? c.split(' ') : [];
          var rSort = indelRatio(tokA.slice().sort().join(' '), tokB.slice().sort().join(' '));

          var setA = new Set(tokA), setB = new Set(tokB);
          var inter = [], diffA = [], diffB = [];
          setA.forEach(function (t) { if (setB.has(t)) inter.push(t); else diffA.push(t); });
          setB.forEach(function (t) { if (!setA.has(t)) diffB.push(t); });
          inter.sort(); diffA.sort(); diffB.sort();
          var sInter = inter.join(' ');
          var s1 = (sInter + ' ' + diffA.join(' ')).trim();
          var s2 = (sInter + ' ' + diffB.join(' ')).trim();
          var rSet = Math.max(indelRatio(sInter, s1), indelRatio(sInter, s2), indelRatio(s1, s2));
          if (!inter.length) rSet = indelRatio(s1, s2);

          var gA = charNgrams(a, 3), gB = charNgrams(c, 3), gInter = 0;
          gA.forEach(function (g) { if (gB.has(g)) gInter++; });
          var gUnion = gA.size + gB.size - gInter;
          var rJac = gUnion ? (gInter / gUnion) * 100 : 100;

          setHtml(el, 'bars', barRows([['ratio', rSimple], ['token_sort_ratio', rSort], ['token_set_ratio', rSet], ['Jaccard 3-gram', rJac]]));
          setPressed(el, function (ch) { return ch.dataset.a === ra && ch.dataset.b === rb; });
          var msg;
          if (rSort - rSimple >= 15) msg = 'ترتیب کلمه‌ها <code>ratio</code> را از ' + b(fmt(rSort, 0)) + ' به ' + b(fmt(rSimple, 0)) + ' پایین آورده؛ <code>token_sort</code> ترتیب را کنار می‌گذارد.';
          else if (rSet - rSort >= 15) msg = 'کلمه‌ی اضافه روی یک طرف است: <code>token_set</code> ' + b(fmt(rSet, 0)) + ' می‌دهد چون فقط اشتراک را مقایسه می‌کند، اما <code>token_sort</code> فقط ' + b(fmt(rSort, 0)) + '.';
          else msg = 'سه معیار نزدیک‌اند (' + b(fmt(rSimple, 0)) + ' تا ' + b(fmt(Math.max(rSort, rSet), 0)) + '): ترتیب و کلمه‌ی اضافه مشکلی نمی‌سازند.';
          setHtml(el, 'insight', msg);
        };
        listen(inA, 'input', render);
        listen(inB, 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (ch) {
          ch.addEventListener('click', function () {
            if (inA) inA.value = ch.dataset.a;
            if (inB) inB.value = ch.dataset.b;
            render();
          });
        });
        render();
      },

      'ets-alpha': function (el) {
        var series = [42, 46, 39, 44, 41, 47, 40, 45, 43, 46, 41, 44, 78, 84, 75, 81, 86, 79, 83, 80, 85, 77, 82, 84];
        var JUMP = 12;
        var before = meanOf(series.slice(0, JUMP)), after = meanOf(series.slice(JUMP));
        var target = before + 0.9 * (after - before);
        var run = function (a) {
          var level = series[0], pred = [level], err = 0, react = -1;
          for (var i = 1; i < series.length; i++) {
            pred.push(level);
            err += Math.abs(series[i] - level);
            level = a * series[i] + (1 - a) * level;
            if (i >= JUMP && react < 0 && level >= target) react = i - JUMP + 1;
          }
          return { pred: pred, mae: err / (series.length - 1), react: react };
        };
        var best = { a: 0.05, mae: Infinity };
        for (var ai = 1; ai <= 19; ai++) {
          var cand = run(ai * 0.05);
          if (cand.mae < best.mae) best = { a: ai * 0.05, mae: cand.mae };
        }
        el.innerHTML =
          head('اثر پارامتر α در هموارسازی نمایی (ETS)', 'مثال ساختگی') +
          '<p class="lab-desc">در روز 13 سطح سری ناگهان از حدود 43 به حدود 81 می‌پرد. مقدار <code>α</code> را عوض کن تا تعادل «نرم بودن در برابر نویز» و «واکنش سریع به تغییر سطح» را ببینی.</p>' +
          tryLine('<code>α</code> را روی 0.05 بگذار و ببین مدل چند روز طول می‌کشد تا به سطح تازه برسد؛ بعد روی 0.95 بگذار و ببین پیش‌بینی با هر نوسان تکان می‌خورد.') +
          '<div class="lab-controls">' + rangeRow('پارامتر α (وزن امروز):', 'a', 'min="0.05" max="0.95" step="0.05"', '0.30') + '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>خطای یک‌گام (MAE)</small><strong data-out="mae">0</strong></div>' +
            '<div class="lab-metric"><small>بهترین α روی این سری</small><strong data-out="best">0</strong></div>' +
            '<div class="lab-metric accent"><small>روز تا رسیدن به 90% جهش</small><strong data-out="react">0</strong></div>' +
            '<div class="lab-metric"><small>نیمه‌عمر حافظه (روز)</small><strong data-out="hl">0</strong></div>' +
          '</div>' +
          '<div class="lab-legend"><span><i class="lg-actual"></i>مقدار واقعی</span><span><i class="lg-pred"></i>پیش‌بینی ETS</span><span><i class="lg-jump"></i>جهش سطح (روز 13)</span></div>' +
          '<svg class="lab-svg" viewBox="0 0 480 170" role="img" aria-label="نمودار سری زمانی و پیش‌بینی ETS"></svg>' +
          insightBox;

        var svg = el.querySelector('svg');
        var render = function () {
          var a = inVal(el, 'a', 0.3);
          var r = run(a);
          var hl = Math.log(0.5) / Math.log(1 - a);
          setOut(el, 'a', fmt(a, 2));
          setOut(el, 'mae', fmt(r.mae, 2));
          setOut(el, 'best', 'α=' + fmt(best.a, 2));
          setOut(el, 'react', r.react < 0 ? '> ' + (series.length - JUMP) : String(r.react));
          setOut(el, 'hl', fmt(hl, 1));
          var mood = a < 0.2 ? 'خیلی نرم، ولی دیر به جهش می‌رسد' : (a > 0.65 ? 'سریع، ولی با نوسان‌های کوچک هم می‌لرزد' : 'تعادل بین نرمی و سرعت');
          setHtml(el, 'insight', 'با ' + b('α = ' + fmt(a, 2)) + ' مدل ' + mood + '. کمترین خطای یک‌گام روی این سری ' + b('α ≈ ' + fmt(best.a, 2)) + ' است (' + b('MAE ' + fmt(best.mae, 2)) + ').');
          if (!svg) return;
          var px = function (i) { return 30 + (i / (series.length - 1)) * 420; };
          var py = function (v) { return 150 - ((v - 30) / 65) * 124; };
          var path = function (arr) { return arr.map(function (v, i) { return (i ? 'L' : 'M') + fmt(px(i), 1) + ' ' + fmt(py(v), 1); }).join(' '); };
          svg.innerHTML =
            ln(30, 150, 450, 150, 'var(--line)', 1.5) +
            ln(px(JUMP), 14, px(JUMP), 150, 'var(--accent)', 1.2, '4 4') +
            tx(30, 164, 'day 1', { a: 'start', s: 11 }) + tx(450, 164, 'day 24', { a: 'end', s: 11 }) +
            tx(30, 40, '85', { a: 'end', s: 11 }) + tx(30, 120, '45', { a: 'end', s: 11 }) +
            '<path d="' + path(series) + '" fill="none" stroke="var(--muted)" stroke-width="2" opacity="0.7"/>' +
            '<path d="' + path(r.pred) + '" fill="none" stroke="var(--brand)" stroke-width="3"/>';
        };
        listen(el.querySelector('[data-in="a"]'), 'input', render);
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
        var labels = ['class 1 · z=2.4', 'class 2 · z=1.1', 'class 3 · z=0.2'];
        el.innerHTML =
          head('آستانه‌ی مبتنی بر هزینه و Temperature Scaling', 'مثال ساختگی') +
          '<p class="lab-desc">20 نمونه‌ی ساختگی با احتمال پیش‌بینی‌شده و برچسب واقعی. هزینه‌ی از دست دادن یک مورد مثبت (<code>C_FN</code>) و هزینه‌ی هشدار اشتباه (<code>C_FP</code>) را عوض کن و ببین چرا آستانه‌ی بهینه تقریباً همیشه غیر از <code>0.50</code> است.</p>' +
          tryLine('<code>C_FN</code> را از 5 به 20 ببر: <code>t*</code> کوچک‌تر می‌شود و منحنی هزینه به سمت چپ می‌رود. بعد «آستانه‌ی بهینه» را بزن و هزینه را با <code>t = 0.50</code> مقایسه کن.') +
          '<div class="lab-controls">' +
            rangeRow('هزینه‌ی FN (C_FN):', 'cfn', 'min="1" max="20" step="1"', 5) +
            rangeRow('هزینه‌ی FP (C_FP):', 'cfp', 'min="1" max="5" step="1"', 1) +
            rangeRow('آستانه‌ی فعلی (t):', 'th', 'min="0.05" max="0.95" step="0.01"', '0.50') +
          '</div>' +
          '<div class="lab-chips"><button type="button" class="lab-chip" data-act="opt" aria-pressed="false">تنظیم روی آستانه‌ی بهینه‌ی تئوری t*</button><button type="button" class="lab-chip" data-act="half" aria-pressed="true">بازگشت به 0.50</button></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>آستانه‌ی بهینه t*</small><strong data-out="topt">0.17</strong></div>' +
            '<div class="lab-metric accent"><small>هزینه‌ی کل (با t فعلی)</small><strong data-out="cost">0</strong></div>' +
            '<div class="lab-metric"><small>هزینه در t=0.50</small><strong data-out="c50">0</strong></div>' +
            '<div class="lab-metric"><small>FP / FN</small><strong data-out="fpfn">0 / 0</strong></div>' +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 150" role="img" aria-label="هزینه‌ی کل بر حسب آستانه"></svg>' +
          insightBox +
          '<div class="lab-split">' +
            '<p class="lab-desc" style="margin-bottom:10px"><strong>تنظیم دما (Temperature Scaling):</strong> دمای <code>T</code> را تغییر بده؛ کلاس برنده عوض نمی‌شود اما میزان اعتمادِ مدل نرم یا تیز می‌شود.</p>' +
            tryLine('<code>T</code> را به 0.3 ببر (تیز، تقریباً همه‌ی احتمال برای کلاس 1) و بعد به 3.0 (نرم، احتمال‌ها به هم نزدیک می‌شوند).') +
            '<div class="lab-controls">' + rangeRow('دمای T:', 'temp', 'min="0.3" max="3.0" step="0.1"', '1.0') + '</div>' +
            '<div class="lab-bars" data-out="sbars"></div>' +
          '</div>';

        var svg = el.querySelector('svg');
        var evalCost = function (th, cfn, cfp) {
          var fp = 0, fn = 0;
          samples.forEach(function (s) {
            var pred = s[0] >= th - 1e-9 ? 1 : 0;
            if (pred === 1 && s[1] === 0) fp++;
            if (pred === 0 && s[1] === 1) fn++;
          });
          return { fp: fp, fn: fn, cost: fp * cfp + fn * cfn };
        };
        var render = function () {
          var cfn = inVal(el, 'cfn', 5), cfp = inVal(el, 'cfp', 1), th = inVal(el, 'th', 0.5), T = inVal(el, 'temp', 1);
          var topt = cfp / (cfp + cfn);
          var cur = evalCost(th, cfn, cfp), ref = evalCost(0.5, cfn, cfp);
          setOut(el, 'cfn', cfn); setOut(el, 'cfp', cfp); setOut(el, 'th', fmt(th, 2)); setOut(el, 'temp', fmt(T, 1));
          setOut(el, 'topt', fmt(topt, 2)); setOut(el, 'cost', cur.cost); setOut(el, 'c50', ref.cost);
          setOut(el, 'fpfn', cur.fp + ' / ' + cur.fn);
          el.querySelectorAll('[data-act]').forEach(function (c) {
            c.setAttribute('aria-pressed', String(Math.abs(th - (c.dataset.act === 'opt' ? Number(fmt(topt, 2)) : 0.5)) < 0.0051));
          });

          var curve = [], maxC = 1, bestT = 0.05, bestC = Infinity, t;
          for (var i = 5; i <= 95; i++) {
            t = i / 100;
            var cc = evalCost(t, cfn, cfp).cost;
            curve.push([t, cc]);
            maxC = Math.max(maxC, cc);
            if (cc < bestC) { bestC = cc; bestT = t; }
          }
          setHtml(el, 'insight', 'در ' + b('t = 0.50') + ' هزینه ' + b(ref.cost) + ' است؛ در آستانه‌ی تئوری ' + b('t* = ' + fmt(topt, 2)) + ' هزینه ' + b(evalCost(Number(fmt(topt, 2)), cfn, cfp).cost) +
            '. کمترین هزینه روی همین 20 نمونه ' + b(bestC) + ' است (حدود ' + b('t = ' + fmt(bestT, 2)) + '؛ با نمونه‌ی کم ممکن است کمی با فرمول فرق کند).');
          if (svg) {
            var X = function (tt) { return 30 + ((tt - 0.05) / 0.9) * 420; };
            var Y = function (c) { return 118 - (c / maxC) * 92; };
            var path = curve.map(function (p, idx) { return (idx ? 'L' : 'M') + fmt(X(p[0]), 1) + ' ' + fmt(Y(p[1]), 1); }).join(' ');
            svg.innerHTML =
              ln(30, 118, 450, 118, 'var(--line)', 1.5) +
              '<path d="' + path + '" fill="none" stroke="var(--brand)" stroke-width="2.5"/>' +
              ln(X(0.5), 24, X(0.5), 118, 'var(--muted)', 1.2, '3 3') + tx(X(0.5), 18, '0.50', { s: 11 }) +
              ln(X(topt), 30, X(topt), 118, 'var(--brand)', 1.5, '5 3') + tx(X(topt), 12, 't*', { f: 'var(--brand-ink)', w: 700, s: 11 }) +
              ln(X(th), 36, X(th), 118, 'var(--accent)', 2) + tx(X(th), 134, 't = ' + fmt(th, 2), { f: 'var(--accent)', w: 700 }) +
              tx(30, 134, '0.05', { a: 'start', s: 11 }) + tx(450, 134, '0.95', { a: 'end', s: 11 }) +
              tx(26, 30, maxC, { a: 'end', s: 11 }) + tx(26, 122, '0', { a: 'end', s: 11 });
          }
          var exps = logits.map(function (z) { return Math.exp(z / T); });
          var sumE = exps.reduce(function (a, c) { return a + c; }, 0);
          setHtml(el, 'sbars', barRows(exps.map(function (e, idx) { return [labels[idx], (e / sumE) * 100, 1]; })));
        };
        ['cfn', 'cfp', 'th', 'temp'].forEach(function (k) { listen(el.querySelector('[data-in="' + k + '"]'), 'input', render); });
        listen(el.querySelector('[data-act="opt"]'), 'click', function () {
          var cfn = inVal(el, 'cfn', 5), cfp = inVal(el, 'cfp', 1);
          setIn(el, 'th', fmt(cfp / (cfp + cfn), 2));
          render();
        });
        listen(el.querySelector('[data-act="half"]'), 'click', function () { setIn(el, 'th', '0.50'); render(); });
        render();
      },

      // ---------------- ch01: metrics, Bayes, overfitting, histogram ----------------
      confusion: function (el) {
        // The six scored messages of the chapter (score, really spam?)
        var items = [[0.90, 1], [0.60, 1], [0.35, 1], [0.70, 0], [0.30, 0], [0.10, 0]];
        el.innerHTML =
          head('آستانه، ماتریس درهم‌ریختگی، precision و recall', 'داده‌ی همین فصل') +
          '<p class="lab-desc">همان شش پیامک فصل (سه spam و سه ham) با احتمالی که مدل داده است. آستانه‌ی <code>threshold</code> را جابه‌جا کن و ببین هر پیام در کدام خانه‌ی ماتریس می‌افتد.</p>' +
          tryLine('آستانه را روی 0.80 بگذار: precision به 1.00 می‌رسد ولی recall به 0.33 می‌افتد. بعد روی 0.20 بگذار: recall 1.00 می‌شود ولی precision پایین می‌آید. این همان تعادل فصل است.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-t="0.2" aria-pressed="false">threshold 0.2</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-t="0.5" aria-pressed="false">threshold 0.5</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-t="0.8" aria-pressed="false">threshold 0.8</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('آستانه‌ی تصمیم:', 't', 'min="0.05" max="0.95" step="0.05"', '0.50') + '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 170" role="img" aria-label="شش پیامک روی محور امتیاز، با ناحیه‌ی پرچم‌خورده سمت راست آستانه"></svg>' +
          '<div class="lab-cm" dir="rtl">' +
            '<span></span><span class="cm-h">گفتیم spam</span><span class="cm-h">گفتیم ham</span>' +
            '<span class="cm-h">واقعاً spam</span><span class="cm-c ok"><small>TP</small><strong data-out="tp">0</strong></span><span class="cm-c bad"><small>FN</small><strong data-out="fn">0</strong></span>' +
            '<span class="cm-h">واقعاً ham</span><span class="cm-c bad"><small>FP</small><strong data-out="fp">0</strong></span><span class="cm-c ok"><small>TN</small><strong data-out="tn">0</strong></span>' +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>precision = TP / (TP + FP)</small><strong data-out="prec">0</strong></div>' +
            '<div class="lab-metric brand"><small>recall = TP / (TP + FN)</small><strong data-out="rec">0</strong></div>' +
            '<div class="lab-metric accent"><small>F1</small><strong data-out="f1">0</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('داده: شش پیامک بخش «آستانه و ROC-AUC» فصل؛ spam: <span dir="ltr">0.90, 0.60, 0.35</span> و ham: <span dir="ltr">0.70, 0.30, 0.10</span>. نتیجه‌ی آستانه‌های 0.2 و 0.5 و 0.8 با جدول همان بخش یکی است.');

        var svg = el.querySelector('svg');
        var render = function () {
          var t = inVal(el, 't', 0.5);
          setOut(el, 't', fmt(t, 2));
          var tp = 0, fp = 0, fn = 0, tn = 0;
          items.forEach(function (it) {
            var flag = it[0] >= t - 1e-9;
            if (flag && it[1]) tp++; else if (flag) fp++; else if (it[1]) fn++; else tn++;
          });
          var prec = tp + fp ? tp / (tp + fp) : null, rec = tp + fn ? tp / (tp + fn) : 0;
          var f1 = prec !== null && prec + rec > 0 ? (2 * prec * rec) / (prec + rec) : 0;
          setOut(el, 'tp', tp); setOut(el, 'fp', fp); setOut(el, 'fn', fn); setOut(el, 'tn', tn);
          setOut(el, 'prec', prec === null ? '—' : fmt(prec, 2));
          setOut(el, 'rec', fmt(rec, 2));
          setOut(el, 'f1', fmt(f1, 2));
          setPressed(el, function (c) { return Math.abs(Number(c.dataset.t) - t) < 1e-9; });
          var msg = 'آستانه ' + b(fmt(t, 2)) + ': ' + b(tp + fp) + ' پیام پرچم خورد. ';
          if (prec === null) msg += 'هیچ پیامی پرچم نخورد، پس precision تعریف‌نشده است و recall صفر است.';
          else if (fn === 0 && fp > 0) msg += 'هیچ spamی از دست نرفت (recall 1.00) ولی ' + b(fp) + ' پیام عادی اشتباهاً پرچم خورد.';
          else if (fp === 0 && fn > 0) msg += 'هیچ هشدار اشتباهی نیست (precision 1.00) ولی ' + b(fn) + ' spam از دست رفت.';
          else msg += 'هم ' + b(fp) + ' هشدار اشتباه و هم ' + b(fn) + ' spam از دست رفته داریم؛ پایین‌تر بردن آستانه recall را بالا و precision را معمولاً پایین می‌برد.';
          setHtml(el, 'insight', msg);
          if (!svg) return;
          var X = function (s) { return 30 + s * 420; };
          var out = '<rect x="' + fmt(X(t), 1) + '" y="14" width="' + fmt(450 - X(t) + 18, 1) + '" height="132" rx="6" fill="var(--brand)" opacity="0.1"/>' +
            ln(X(t), 14, X(t), 146, 'var(--brand)', 2) +
            tx(clamp(X(t), 40, 440), 10, 't = ' + fmt(t, 2), { f: 'var(--brand-ink)', w: 700, s: 11 }) +
            tx(30, 38, 'really spam', { a: 'start', s: 11 }) + tx(30, 108, 'really ham', { a: 'start', s: 11 }) +
            ln(30, 156, 450, 156, 'var(--line)', 1.5) + tx(30, 168, '0', { s: 11 }) + tx(240, 168, 'score', { s: 11 }) + tx(450, 168, '1', { s: 11 });
          items.forEach(function (it) {
            var flag = it[0] >= t - 1e-9, spam = it[1] === 1;
            var tag = flag ? (spam ? 'TP' : 'FP') : (spam ? 'FN' : 'TN');
            var good = tag === 'TP' || tag === 'TN';
            var cy = spam ? 62 : 132, col = good ? 'var(--brand)' : 'var(--accent)';
            out += spam
              ? '<circle cx="' + fmt(X(it[0]), 1) + '" cy="' + cy + '" r="9" fill="' + col + '"/>'
              : '<rect x="' + fmt(X(it[0]) - 8, 1) + '" y="' + (cy - 8) + '" width="16" height="16" rx="3" fill="none" stroke="' + col + '" stroke-width="3"/>';
            out += tx(X(it[0]), cy + 26, tag, { f: col, w: 700, s: 12 }) + tx(X(it[0]), cy - 14, fmt(it[0], 2), { s: 10 });
          });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="t"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 't', c.dataset.t); render(); });
        });
        render();
      },

      bayes: function (el) {
        // Numbers from the chapter: 5574 messages, 747 spam, 265 contain "free", 199 are spam AND contain "free".
        var LS = 199 / 747, LH = (265 - 199) / (5574 - 747), PS = 747 / 5574, N = 100000;
        var prior = PS;
        var toSlider = function (p) { return (Math.log(p) / Math.LN10 + 3) / (Math.log(0.6) / Math.LN10 + 3) * 100; };
        var fromSlider = function (v) { return Math.pow(10, -3 + (v / 100) * (Math.log(0.6) / Math.LN10 + 3)); };
        el.innerHTML =
          head('قضیه‌ی Bayes و نقش prior', 'داده‌ی همین فصل') +
          '<p class="lab-desc">کلمه‌ی «free» نشانه‌ی قوی spam است: در 26.6% پیام‌های spam دیده می‌شود ولی فقط در 1.4% پیام‌های عادی. این دو عدد از داده‌ی فصل‌اند و ثابت می‌مانند. تو فقط <strong>prior</strong>، یعنی سهم spam در ترافیک، را عوض می‌کنی.</p>' +
          tryLine('prior را روی 13.4% بگذار (فیلتر فصل): posterior حدود 75% است. بعد روی 0.1% ببر: همان کلمه‌ی «قوی» دیگر فقط حدود 2% احتمال spam می‌دهد.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-p="0.001" aria-pressed="false">prior 0.1%</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-p="0.01" aria-pressed="false">prior 1%</button>' +
            '<button type="button" class="lab-chip" data-p="' + PS + '" aria-pressed="false">prior <bdi dir="ltr">13.4%</bdi> (فصل)</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-p="0.5" aria-pressed="false">prior 50%</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('prior = P(spam):', 'p', 'min="0" max="100" step="0.1"', fmt(toSlider(PS), 1)) + '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>P(free | spam)</small><strong data-out="ls">0</strong></div>' +
            '<div class="lab-metric"><small>P(free | ham)</small><strong data-out="lh">0</strong></div>' +
            '<div class="lab-metric accent"><small>prior = P(spam)</small><strong data-out="pr">0</strong></div>' +
            '<div class="lab-metric brand"><small>posterior = P(spam | free)</small><strong data-out="post">0</strong></div>' +
          '</div>' +
          '<p class="lab-note"><strong>همین را با شمارش ببین:</strong> از <span dir="ltr" data-out="nn"></span> پیام، آن‌هایی که کلمه‌ی free دارند:</p>' +
          '<div class="lab-stack" data-out="stack" role="img" aria-label="سهم spam و ham در میان پیام‌های دارای کلمه‌ی free"></div>' +
          insightBox +
          srcNote('عددها از فصل: <span dir="ltr">P(free | spam) = 199/747</span> و <span dir="ltr">P(free | ham) = 66/4827</span> و prior فصل <span dir="ltr">747/5574 = 0.134</span>. posterior در prior فصل 0.75 و در prior 50% برابر 0.95 است، مثل متن فصل. بقیه‌ی priorها «اگر ترافیک این‌طور بود» هستند.');

        var render = function () {
          var post = (LS * prior) / (LS * prior + LH * (1 - prior));
          var fs = N * prior * LS, fh = N * (1 - prior) * LH, tot = fs + fh;
          setOut(el, 'ls', fmt(LS, 3)); setOut(el, 'lh', fmt(LH, 4));
          setOut(el, 'pr', fmt(prior * 100, prior < 0.01 ? 2 : 1) + '%');
          setOut(el, 'post', fmt(post * 100, 1) + '%');
          setOut(el, 'p', fmt(prior * 100, prior < 0.01 ? 2 : 1) + '%');
          setOut(el, 'nn', N.toLocaleString('en-US'));
          setPressed(el, function (c) { return Math.abs(Number(c.dataset.p) - prior) < 1e-9; });
          setHtml(el, 'stack',
            '<span class="st-spam" style="flex-grow:' + fmt(Math.max(fs / tot, 0.0001) * 1000, 2) + '">spam: ' + Math.round(fs).toLocaleString('en-US') + '</span>' +
            '<span class="st-ham" style="flex-grow:' + fmt(Math.max(fh / tot, 0.0001) * 1000, 2) + '">ham: ' + Math.round(fh).toLocaleString('en-US') + '</span>');
          setHtml(el, 'insight', 'نسبت درست‌نمایی ' + b('P(free|spam) / P(free|ham) ≈ ' + fmt(LS / LH, 1)) + ' همیشه ثابت است، ولی posterior با prior می‌چرخد: از هر ' + b(Math.round(tot).toLocaleString('en-US')) +
            ' پیام دارای free تعداد ' + b(Math.round(fs).toLocaleString('en-US')) + ' تا واقعاً spam است (' + b(fmt(post * 100, 1) + '%') + '). ' +
            (post < 0.5 ? 'وقتی spam کمیاب است، بیشتر پرچم‌ها اشتباه‌اند.' : 'وقتی spam فراوان است، همین کلمه‌ی free بیشتر وقت‌ها درست خبر می‌دهد.'));
        };
        listen(el.querySelector('[data-in="p"]'), 'input', function () { prior = fromSlider(inVal(el, 'p', toSlider(PS))); render(); });
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { prior = Number(c.dataset.p) || PS; setIn(el, 'p', fmt(toSlider(prior), 1)); render(); });
        });
        render();
      },

      overfit: function (el) {
        // Deterministic toy data: 20 noisy points of a sine (train) and 40 fresh noisy points (validation).
        var seed = 11;
        var rnd = function () { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
        var gauss = function () { return Math.sqrt(-2 * Math.log(Math.max(rnd(), 1e-9))) * Math.cos(2 * Math.PI * rnd()); };
        var truth = function (x) { return Math.sin(Math.PI * x); };
        var make = function (n) {
          var xs = [], i;
          for (i = 0; i < n; i++) xs.push(-1 + (2 * (i + 0.1 + 0.8 * rnd())) / n); // stratified: every stretch of [-1, 1] has points
          return xs.map(function (x) { return [x, truth(x) + 0.3 * gauss()]; });
        };
        var train = make(20), val = make(40);
        var MAXD = 15;
        // Polynomial least squares in the Chebyshev basis (well conditioned on [-1, 1]); normal equations + tiny ridge.
        var basis = function (x, d) {
          var row = [], k, xc = clamp(x, -1, 1);
          for (k = 0; k <= d; k++) row.push(Math.cos(k * Math.acos(xc)));
          return row;
        };
        var fit = function (d) {
          var m = d + 1, A = [], y = [], i, j, k, r;
          for (i = 0; i < m; i++) { A.push([]); y.push(0); for (j = 0; j < m; j++) A[i].push(i === j ? 1e-9 : 0); }
          train.forEach(function (p) {
            var phi = basis(p[0], d);
            for (i = 0; i < m; i++) { y[i] += phi[i] * p[1]; for (j = 0; j < m; j++) A[i][j] += phi[i] * phi[j]; }
          });
          for (i = 0; i < m; i++) { // Gaussian elimination with partial pivoting
            var piv = i;
            for (r = i + 1; r < m; r++) if (Math.abs(A[r][i]) > Math.abs(A[piv][i])) piv = r;
            var tA = A[i]; A[i] = A[piv]; A[piv] = tA; var tY = y[i]; y[i] = y[piv]; y[piv] = tY;
            for (r = i + 1; r < m; r++) {
              var f = A[r][i] / A[i][i];
              for (k = i; k < m; k++) A[r][k] -= f * A[i][k];
              y[r] -= f * y[i];
            }
          }
          var w = new Array(m);
          for (i = m - 1; i >= 0; i--) {
            var s = y[i];
            for (j = i + 1; j < m; j++) s -= A[i][j] * w[j];
            w[i] = s / A[i][i];
          }
          return function (x) { var phi = basis(x, d); return phi.reduce(function (a, v, idx) { return a + v * w[idx]; }, 0); };
        };
        var mae = function (f, pts) { return meanOf(pts.map(function (p) { return Math.abs(p[1] - f(p[0])); })); };
        var models = [], res = [], bestD = 1, d;
        for (d = 1; d <= MAXD; d++) {
          var f = fit(d);
          models.push(f);
          res.push({ tr: mae(f, train), va: mae(f, val) });
          if (res[d - 1].va < res[bestD - 1].va) bestD = d;
        }
        el.innerHTML =
          head('overfitting: درجه‌ی مدل، خطای train و validation', 'مثال ساختگی') +
          '<p class="lab-desc">20 نقطه‌ی نویزی از یک منحنی sin (train) و 40 نقطه‌ی نویزی تازه (validation). یک مدل چندجمله‌ای با <strong>درجه‌ی</strong> دلخواه به train برازش می‌شود؛ خطا با MAE سنجیده می‌شود.</p>' +
          tryLine('درجه را از 1 تا 15 ببر: خطای train تقریباً همیشه پایین‌تر می‌آید (گاهی چند درجه ثابت می‌ماند)، اما خطای validation اول پایین می‌آید و بعد دوباره بالا می‌رود. نقطه‌ی میانی همان جایی است که validation کمترین است.') +
          '<div class="lab-controls">' + rangeRow('درجه‌ی چندجمله‌ای:', 'deg', 'min="1" max="' + MAXD + '" step="1"', 3) + '</div>' +
          '<div class="lab-legend"><span><i class="lg-train"></i>train</span><span><i class="lg-val"></i>validation</span><span><i class="lg-model"></i>مدل برازش‌شده</span><span><i class="lg-true"></i>منحنی واقعی</span></div>' +
          '<svg class="lab-svg" data-out="fitsvg" viewBox="0 0 480 190" role="img" aria-label="نقطه‌های train و validation با منحنی چندجمله‌ای برازش‌شده"></svg>' +
          '<svg class="lab-svg" data-out="errsvg" viewBox="0 0 480 150" role="img" aria-label="خطای train و validation بر حسب درجه"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>خطای train (MAE)</small><strong data-out="tr">0</strong></div>' +
            '<div class="lab-metric accent"><small>خطای validation (MAE)</small><strong data-out="va">0</strong></div>' +
            '<div class="lab-metric"><small>فاصله (val - train)</small><strong data-out="gap">0</strong></div>' +
            '<div class="lab-metric"><small>کمترین validation در درجه‌ی</small><strong data-out="bd">0</strong></div>' +
          '</div>' +
          insightBox;

        var fitSvg = el.querySelector('[data-out="fitsvg"]'), errSvg = el.querySelector('[data-out="errsvg"]');
        var render = function () {
          var deg = clamp(Math.round(inVal(el, 'deg', 3)), 1, MAXD), r = res[deg - 1], f = models[deg - 1];
          setOut(el, 'deg', deg);
          setOut(el, 'tr', fmt(r.tr, 3)); setOut(el, 'va', fmt(r.va, 3)); setOut(el, 'gap', signed(r.va - r.tr, 3)); setOut(el, 'bd', bestD);
          var msg;
          if (deg < bestD - 1) msg = 'خطای train و validation هر دو بالاست: مدل برای این الگو زیادی ساده است (' + b('underfitting') + ').';
          else if (deg > bestD + 2 && r.va - r.tr > 0.04) msg = 'train خیلی پایین است ولی validation ' + b(fmt(r.va - r.tr, 3)) + ' بالاتر: مدل نویز train را حفظ کرده (' + b('overfitting') + ') و روی داده‌ی تازه بدتر است.';
          else msg = 'نزدیک نقطه‌ی میانی: validation ' + b(fmt(r.va, 3)) + ' و کمترین مقدار آن در درجه‌ی ' + b(bestD) + ' است.';
          setHtml(el, 'insight', msg);
          if (fitSvg) {
            var X = function (x) { return 30 + ((x + 1) / 2) * 420; };
            var Y = function (v) { return 95 - clamp(v, -2.4, 2.4) / 2.4 * 80; };
            var pts = [], tp = [], i;
            for (i = 0; i <= 120; i++) { var xx = -1 + i / 60; pts.push((i ? 'L' : 'M') + fmt(X(xx), 1) + ' ' + fmt(Y(f(xx)), 1)); tp.push((i ? 'L' : 'M') + fmt(X(xx), 1) + ' ' + fmt(Y(truth(xx)), 1)); }
            fitSvg.innerHTML =
              ln(30, 95, 450, 95, 'var(--line)', 1) +
              '<path d="' + tp.join(' ') + '" fill="none" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="4 3"/>' +
              val.map(function (p) { return '<circle cx="' + fmt(X(p[0]), 1) + '" cy="' + fmt(Y(p[1]), 1) + '" r="3" fill="none" stroke="var(--accent)" stroke-width="1.5"/>'; }).join('') +
              '<path d="' + pts.join(' ') + '" fill="none" stroke="var(--ink)" stroke-width="3"/>' +
              train.map(function (p) { return '<circle cx="' + fmt(X(p[0]), 1) + '" cy="' + fmt(Y(p[1]), 1) + '" r="4" fill="var(--brand)"/>'; }).join('') +
              tx(30, 186, '-1', { s: 11 }) + tx(450, 186, '+1', { s: 11 }) + tx(240, 186, 'x', { s: 11 });
          }
          if (errSvg) {
            var maxE = 1.5;
            var EX = function (dd) { return 40 + ((dd - 1) / (MAXD - 1)) * 400; };
            var EY = function (e) { return 118 - clamp(e, 0, maxE) / maxE * 96; };
            var line = function (key) { return res.map(function (q, idx) { return (idx ? 'L' : 'M') + fmt(EX(idx + 1), 1) + ' ' + fmt(EY(q[key]), 1); }).join(' '); };
            errSvg.innerHTML =
              ln(40, 118, 440, 118, 'var(--line)', 1.5) +
              '<path d="' + line('tr') + '" fill="none" stroke="var(--brand)" stroke-width="2.5"/>' +
              '<path d="' + line('va') + '" fill="none" stroke="var(--accent)" stroke-width="2.5"/>' +
              ln(EX(bestD), 22, EX(bestD), 118, 'var(--muted)', 1, '3 3') + tx(EX(bestD), 16, 'best val', { s: 11 }) +
              ln(EX(deg), 22, EX(deg), 118, 'var(--ink)', 2) +
              '<circle cx="' + fmt(EX(deg), 1) + '" cy="' + fmt(EY(r.tr), 1) + '" r="5" fill="var(--brand)"/>' +
              '<circle cx="' + fmt(EX(deg), 1) + '" cy="' + fmt(EY(r.va), 1) + '" r="5" fill="var(--accent)"/>' +
              tx(40, 136, '1', { s: 11 }) + tx(440, 136, String(MAXD), { s: 11 }) + tx(240, 144, 'degree', { s: 11 }) + tx(36, 26, String(maxE), { a: 'end', s: 11 }) + tx(36, 122, '0', { a: 'end', s: 11 });
          }
        };
        listen(el.querySelector('[data-in="deg"]'), 'input', render);
        render();
      },

      'hist-bins': function (el) {
        // The 12 comments of the chapter: number of words per comment.
        var data = [2, 3, 3, 4, 6, 7, 8, 9, 12, 15, 22, 41];
        var mean = meanOf(data), med = medianOf(data);
        el.innerHTML =
          head('پهنای سطل در histogram', 'داده‌ی همین فصل') +
          '<p class="lab-desc">همان 12 عدد «تعداد کلمه‌ی هر نظر» فصل. پهنای هر سطل (bin) را عوض کن و ببین شکل توزیع چطور پیدا یا گم می‌شود.</p>' +
          tryLine('پهنا را روی 1 بگذار: تقریباً هر عدد تنها می‌ماند. روی 45: همه در یک میله‌اند. روی 5 بگذار و دُم راست و فاصله‌ی mean با median را ببین.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-w="1" aria-pressed="false">پهنا 1</button>' +
            '<button type="button" class="lab-chip" data-w="5" aria-pressed="false">پهنا 5 (فصل)</button>' +
            '<button type="button" class="lab-chip" data-w="20" aria-pressed="false">پهنا 20</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('پهنای هر سطل (کلمه):', 'w', 'min="1" max="45" step="1"', 5) + '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 180" role="img" aria-label="histogram تعداد کلمه‌ی نظرها"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric"><small>تعداد سطل‌ها</small><strong data-out="nb">0</strong></div>' +
            '<div class="lab-metric brand"><small>بلندترین میله</small><strong data-out="mx">0</strong></div>' +
            '<div class="lab-metric"><small>سطل‌های خالی</small><strong data-out="emp">0</strong></div>' +
            '<div class="lab-metric accent"><small>mean / median</small><strong dir="ltr">' + fmt(mean, 1) + ' / ' + fmt(med, 1) + '</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('داده: 12 نظر بخش «توزیع‌ها و histogram»: ' + '<span dir="ltr">[2, 3, 3, 4, 6, 7, 8, 9, 12, 15, 22, 41]</span>. عدد مرزی به سطل بعدی می‌رود.');

        var svg = el.querySelector('svg');
        var render = function () {
          var w = clamp(Math.round(inVal(el, 'w', 5)), 1, 45);
          var nb = Math.floor(Math.max.apply(null, data) / w) + 1, counts = [], i;
          for (i = 0; i < nb; i++) counts.push(0);
          data.forEach(function (v) { counts[Math.floor(v / w)]++; });
          var mx = Math.max.apply(null, counts), empty = counts.filter(function (c) { return c === 0; }).length;
          setOut(el, 'w', w); setOut(el, 'nb', nb); setOut(el, 'mx', mx); setOut(el, 'emp', empty);
          setPressed(el, function (c) { return Number(c.dataset.w) === w; });
          var msg;
          if (w <= 2) msg = 'سطل‌ها خیلی باریک‌اند (' + b(nb) + ' سطل، ' + b(empty) + ' خالی): هر عدد تقریباً تنها است و شکل کلی دیده نمی‌شود.';
          else if (w >= 20) msg = 'سطل‌ها خیلی پهن‌اند: ' + b(nb) + ' میله فقط، و تفاوت «بیشتر نظرها کوتاه‌اند» پنهان می‌ماند.';
          else msg = 'پهنای مناسب: ' + b(data.filter(function (v) { return v < 10; }).length) + ' از 12 نظر در سطل‌های زیر 10 کلمه‌اند و دُم راست پیداست؛ mean (' + b(fmt(mean, 1)) + ') بالاتر از median (' + b(fmt(med, 1)) + ') است.';
          setHtml(el, 'insight', msg);
          if (!svg) return;
          var end = nb * w, X = function (v) { return 30 + (v / end) * 420; }, bw = (420 / nb);
          var out = ln(30, 140, 450, 140, 'var(--line)', 1.5);
          counts.forEach(function (c, idx) {
            var h = (c / mx) * 90;
            if (c) out += '<rect x="' + fmt(X(idx * w) + 0.5, 1) + '" y="' + fmt(140 - h, 1) + '" width="' + fmt(Math.max(bw - 1.5, 1), 1) + '" height="' + fmt(h, 1) + '" rx="2" fill="var(--brand)" opacity="0.75"/>';
            if (c && bw >= 9) out += tx(X(idx * w) + bw / 2, 134 - h, c, { s: 12, f: 'var(--ink)', w: 700 });
          });
          var step = [1, 5, 10, 20, 50].filter(function (s) { return end / s <= 9; })[0] || 50;
          for (i = 0; i <= end; i += step) out += ln(X(i), 140, X(i), 145, 'var(--line)', 1.5) + tx(X(i), 160, i, { s: 11 });
          out += ln(X(med), 24, X(med), 140, 'var(--accent)', 2, '4 3') + tx(X(med) - 4, 20, 'median ' + fmt(med, 1), { a: 'end', s: 11, f: 'var(--accent)', w: 700 }) +
            ln(X(mean), 36, X(mean), 140, 'var(--ink)', 1.5, '2 3') + tx(X(mean) + 4, 36, 'mean ' + fmt(mean, 0), { a: 'start', s: 11, f: 'var(--ink)', w: 700 });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="w"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 'w', c.dataset.w); render(); });
        });
        render();
      },

      // ---------------- ch04: classic z vs robust z ----------------
      'zscore-mad': function (el) {
        var base = [10, 11, 9, 10, 12, 10, 11];
        el.innerHTML =
          head('z-score کلاسیک در برابر robust z (MAD)', 'داده‌ی همین فصل') +
          '<p class="lab-desc">هشت عدد PM2.5 فصل: هفت مقدار عادی و یک مقدار آخر که تو تعیین می‌کنی (در فصل 95 است). کدام روش آن را «پرت» می‌بیند؟</p>' +
          tryLine('مقدار آخر را روی 95 بگذار: z کلاسیک فقط 2.47 است و زیر 3 می‌ماند (پنهان شد)، ولی robust z حدود 114 است. بعد آستانه را به 2.4 بیاور و ببین z کلاسیک هم بالاخره می‌گیردش.') +
          '<div class="lab-controls">' +
            rangeRow('مقدار هشتم (x):', 'x', 'min="10" max="300" step="1"', 95) +
            rangeRow('آستانه‌ی |z|:', 'tau', 'min="2" max="5" step="0.1"', '3.0') +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric accent"><small>z کلاسیک برای x</small><strong data-out="zc">0</strong></div>' +
            '<div class="lab-metric brand"><small>robust z برای x</small><strong data-out="zr">0</strong></div>' +
            '<div class="lab-metric"><small>mean / std</small><strong data-out="ms">0</strong></div>' +
            '<div class="lab-metric"><small>median / MAD×1.4826</small><strong data-out="mm">0</strong></div>' +
          '</div>' +
          '<div class="lab-tablewrap"><table class="lab-table" dir="ltr"><thead><tr><th>x</th><th>classic z</th><th>robust z</th><th>flag</th></tr></thead><tbody data-out="rows"></tbody></table></div>' +
          insightBox +
          srcNote('داده: <span dir="ltr">[10, 11, 9, 10, 12, 10, 11, 95]</span> از بخش «z-score کلاسیک و مشکلش». std با تقسیم بر <span dir="ltr">n-1</span> (پیش‌فرض pandas) است؛ بیشینه‌ی z کلاسیک برای 8 نمونه <span dir="ltr">(n-1)/√n = 2.47</span> است.');

        var render = function () {
          var x = inVal(el, 'x', 95), tau = inVal(el, 'tau', 3);
          var arr = base.concat([x]);
          var mean = meanOf(arr), sd = stdOf(arr, 1), med = medianOf(arr);
          var mad = medianOf(arr.map(function (v) { return Math.abs(v - med); })) * 1.4826;
          var zc = function (v) { return (v - mean) / sd; };
          var zr = function (v) { return mad > 0 ? (v - med) / mad : NaN; };
          setOut(el, 'x', x); setOut(el, 'tau', fmt(tau, 1));
          setOut(el, 'zc', fmt(zc(x), 2));
          setOut(el, 'zr', mad > 0 ? fmt(zr(x), 1) : 'n/a');
          setOut(el, 'ms', fmt(mean, 1) + ' / ' + fmt(sd, 1));
          setOut(el, 'mm', fmt(med, 1) + ' / ' + fmt(mad, 2));
          setHtml(el, 'rows', arr.map(function (v, i) {
            var c = Math.abs(zc(v)) >= tau, r = mad > 0 && Math.abs(zr(v)) >= tau;
            var flag = (c ? 'C' : '') + (c && r ? ' + ' : '') + (r ? 'R' : '') || '-';
            return '<tr' + (i === arr.length - 1 ? ' class="hl"' : '') + '><td>' + v + '</td><td>' + fmt(zc(v), 2) + '</td><td>' + (mad > 0 ? fmt(zr(v), 1) : 'n/a') + '</td><td>' + flag + '</td></tr>';
          }).join(''));
          var cFlag = Math.abs(zc(x)) >= tau, rFlag = mad > 0 && Math.abs(zr(x)) >= tau;
          var msg;
          if (x <= 12) msg = 'مقدار ' + b(x) + ' داخل محدوده‌ی عادی است؛ هیچ‌کدام از دو روش آن را پرت نمی‌بیند. مقدار x را بالا ببر.';
          else if (!cFlag && rFlag) msg = '<strong>پنهان‌شدگی (masking):</strong> z کلاسیک ' + b(fmt(zc(x), 2)) + ' کمتر از آستانه‌ی ' + b(fmt(tau, 1)) + ' است، چون خود x میانگین و std را بالا کشیده؛ robust z برابر ' + b(fmt(zr(x), 1)) + ' آن را درست می‌گیرد. (C: کلاسیک، R: robust در ستون flag)';
          else if (cFlag && rFlag) msg = 'هر دو روش x را پرت می‌دانند (آستانه ' + b(fmt(tau, 1)) + '). ولی اگر x را بزرگ‌تر کنی، z کلاسیک از ' + b('2.47') + ' بالاتر نمی‌رود.';
          else msg = 'در این تنظیم هیچ‌کدام آن را پرت نمی‌بینند؛ x را بیشتر کن یا آستانه را پایین بیاور.';
          setHtml(el, 'insight', msg);
        };
        listen(el.querySelector('[data-in="x"]'), 'input', render);
        listen(el.querySelector('[data-in="tau"]'), 'input', render);
        render();
      },

      // ---------------- ch06: recurring-event cadence ----------------
      cadence: function (el) {
        var presets = [
          { name: 'مشتری هفتگی (9 سفارش)', gaps: [7, 8, 6, 7, 7, 9, 7, 21] },
          { name: 'مشتری نامنظم', gaps: [30, 45, 14, 60, 28, 75, 31, 16] },
          { name: 'نامنظم (7 رویداد)', gaps: [20, 35, 10, 50, 28, 70] },
          { name: 'فقط 4 رویداد', gaps: [7, 7, 7] }
        ];
        var gaps = presets[0].gaps.slice(), cur = 0;
        var START = Date.UTC(2025, 0, 6);
        el.innerHTML =
          head('فاصله، دوره، تلورانس و تاریخ بعدی', 'داده‌ی همین فصل') +
          '<p class="lab-desc">از روی فاصله‌ی بین رویدادها، <strong>دوره</strong> (median)، <strong>تلورانس</strong> (از MAD، با کف 2 روز و سقف 25% دوره)، <strong>سهم سر وقت</strong> و <strong>دروازه</strong> را حساب می‌کنیم؛ اگر دروازه باز باشد، تاریخ بعدی پیش‌بینی می‌شود.</p>' +
          tryLine('مشتری هفتگی را انتخاب کن و «آخرین فاصله» را از 21 به 7 ببر: سهم سر وقت 1.0 می‌شود و تاریخ بعدی عوض می‌شود، چون آخرین رویداد زودتر افتاده. بعد سراغ «مشتری نامنظم» برو و ببین چرا دروازه می‌گوید «نه».') +
          '<div class="lab-chips">' + presets.map(function (p, i) { return '<button type="button" class="lab-chip" data-i="' + i + '" aria-pressed="false">' + p.name + '</button>'; }).join('') + '</div>' +
          '<div class="lab-controls">' + rangeRow('آخرین فاصله (روز):', 'last', 'min="1" max="90" step="1"', 21) + '</div>' +
          '<svg class="lab-svg" data-out="svg" viewBox="0 0 480 220" role="img" aria-label="فاصله‌های بین رویدادها با بازه‌ی سر وقت"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>دوره (median)</small><strong data-out="period">0</strong></div>' +
            '<div class="lab-metric"><small>sigma = 1.4826 × MAD</small><strong data-out="sigma">0</strong></div>' +
            '<div class="lab-metric brand"><small>تلورانس (روز)</small><strong data-out="tol">0</strong></div>' +
            '<div class="lab-metric accent"><small>سهم سر وقت</small><strong data-out="share">0</strong></div>' +
            '<div class="lab-metric"><small>confidence = share × n/(n+2)</small><strong data-out="conf">0</strong></div>' +
            '<div class="lab-metric accent"><small>تاریخ بعدی</small><strong class="fa" data-out="next">-</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('داده: مشتری‌های بخش «شهود» و «تلورانس» (تاریخ اول 2025-01-06 برای مشتری اول فصل؛ برای بقیه فقط برای نمایش است). دروازه: کمتر از 5 رویداد، دوره‌ی کمتر از 5 روز یا سهم سر وقت زیر 0.6 یعنی «نه».');

        var svg = el.querySelector('[data-out="svg"]');
        var render = function () {
          var last = clamp(Math.round(inVal(el, 'last', gaps[gaps.length - 1])), 1, 90);
          gaps[gaps.length - 1] = last;
          setOut(el, 'last', last);
          var n = gaps.length, period = medianOf(gaps);
          var mad = medianOf(gaps.map(function (g) { return Math.abs(g - period); }));
          var sigma = 1.4826 * mad;
          var capV = 0.25 * period, raw = 2 * sigma;
          var tol = Math.max(2, Math.min(raw, capV));
          var onTime = gaps.map(function (g) { return Math.abs(g - period) <= tol + 1e-9; });
          var share = onTime.filter(Boolean).length / n, conf = share * n / (n + 2);
          var why = null;
          if (n + 1 < 5) why = 'کمتر از 5 رویداد (' + (n + 1) + ' رویداد)';
          else if (period < 5) why = 'دوره کمتر از 5 روز';
          else if (share < 0.6) why = 'سهم سر وقت کمتر از 0.6';
          var lastDate = START + gaps.reduce(function (s, g) { return s + g; }, 0) * 86400000;
          var nextDate = new Date(lastDate + pyRound(period) * 86400000).toISOString().slice(0, 10);
          setOut(el, 'period', fmt(period, 1)); setOut(el, 'sigma', fmt(sigma, 2)); setOut(el, 'tol', fmt(tol, 1));
          setOut(el, 'share', onTime.filter(Boolean).length + '/' + n + ' = ' + fmt(share, 3));
          setOut(el, 'conf', fmt(conf, 2)); setOut(el, 'next', why ? 'نه (abstain)' : nextDate);
          setPressed(el, function (c) { return Number(c.dataset.i) === cur; });
          var rule = tol === 2 && (raw < 2 || capV < 2) ? 'کف 2 روز اعمال شد' : (tol === capV && capV < raw ? 'سقف 25% دوره اعمال شد' : '2 × sigma بدون کف و سقف');
          setHtml(el, 'insight', 'بازه‌ی سر وقت: ' + b((period - tol).toFixed(1) + ' تا ' + (period + tol).toFixed(1) + ' روز') + ' (' + rule + '). ' +
            (why ? '<strong>دروازه می‌گوید «نه»:</strong> ' + why + '؛ پیش‌بینی نشان داده نمی‌شود.' : 'دروازه باز است؛ تاریخ بعدی = آخرین رویداد + دوره = ' + b(nextDate) + '.'));
          if (!svg) return;
          var maxD = Math.max(20, Math.ceil(Math.max.apply(null, gaps.concat([period + tol])) / 10) * 10 + 5);
          var X = function (v) { return 40 + (v / maxD) * 410; };
          var rowH = 20, top = 22, hgt = top + n * rowH + 28;
          svg.setAttribute('viewBox', '0 0 480 ' + hgt);
          var out = '<rect x="' + fmt(X(Math.max(0, period - tol)), 1) + '" y="' + (top - 6) + '" width="' + fmt(X(period + tol) - X(Math.max(0, period - tol)), 1) + '" height="' + (n * rowH + 8) + '" fill="var(--brand)" opacity="0.14"/>' +
            ln(X(period), top - 8, X(period), top + n * rowH + 4, 'var(--brand)', 2, '4 3') + tx(X(period), 12, 'period ' + fmt(period, 1), { s: 11, f: 'var(--brand-ink)', w: 700 });
          gaps.forEach(function (g, i) {
            var y = top + i * rowH, col = onTime[i] ? 'var(--brand)' : 'var(--accent)';
            out += '<rect x="40" y="' + y + '" width="' + fmt(X(g) - 40, 1) + '" height="14" rx="3" fill="' + col + '" opacity="0.85"/>' +
              tx(X(g) + 5, y + 12, g, { a: 'start', s: 12, f: 'var(--ink)', w: 700 }) + tx(34, y + 12, i + 1, { a: 'end', s: 10 });
          });
          var ay = top + n * rowH + 10;
          out += ln(40, ay, 450, ay, 'var(--line)', 1.5);
          for (var v = 0; v <= maxD; v += (maxD > 60 ? 20 : 10)) out += ln(X(v), ay, X(v), ay + 4, 'var(--line)', 1.5) + tx(X(v), ay + 17, v, { s: 11 });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="last"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () {
            cur = Number(c.dataset.i) || 0;
            gaps = presets[cur].gaps.slice();
            setIn(el, 'last', gaps[gaps.length - 1]);
            render();
          });
        });
        render();
      },

      // ---------------- ch07: quantile cap ----------------
      quantile: function (el) {
        var history = [52, 48, 55, 50, 4, 51, 49, 53, 47, 54]; // weekly kWh, the 5th is a holiday week (chapter)
        var heldOut = [49, 52, 50, 53, 47, 55, 51, 48, 56, 50, 52, 54, 6, 49, 51, 53, 50, 47, 52, 57, 48, 51, 54, 50]; // toy
        var hMean = meanOf(history), hStd = stdOf(history, 1), m2s = hMean + 2 * hStd;
        var niceCeil = function (x) { // same rule as code/ch07_nice.py
          if (!isFinite(x) || x <= 0) return 0;
          var raw = x / 10, exp = Math.floor(Math.log(raw) / Math.LN10), base = raw / Math.pow(10, exp);
          var step = Math.max.apply(null, [1, 2, 5].filter(function (m) { return m <= base + 1e-12; })) * Math.pow(10, exp);
          return Math.ceil(x / step - 1e-9) * step;
        };
        var exceed = function (cap) { return heldOut.filter(function (v) { return v > cap; }).length; };
        el.innerHTML =
          head('سقف پیشنهادی با quantile و نرخ عبور', 'مثال ساختگی') +
          '<p class="lab-desc">سقف مصرف هفتگی را از <strong>تاریخچه‌ی 10 هفته‌ای</strong> فصل (هفته‌ی پنجم تعطیلات بود) با <code>P_q</code> (درون‌یابی linear) می‌سازیم و روی 24 هفته‌ی بعدی (<strong>held-out</strong>، داده‌ی ساختگی) می‌سنجیم چند هفته از آن بالاتر رفت.</p>' +
          tryLine('q را از 0.50 به 0.99 ببر: سقف بالا می‌رود و نرخ عبور پایین می‌آید. ببین نرخ عبور واقعی دقیقاً برابر <code>1 - q</code> (هدف) نیست (نمونه‌ی کم)، و فرمول <code>mean + 2×std</code> سقف را بی‌دلیل خیلی بالا می‌برد.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-q="50" aria-pressed="false">q = 0.50</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-q="80" aria-pressed="false">q = 0.80</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-q="90" aria-pressed="false">q = 0.90</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-q="95" aria-pressed="false">q = 0.95</button>' +
          '</div>' +
          '<div class="lab-controls">' + rangeRow('quantile (q):', 'q', 'min="50" max="99" step="1"', 80) + '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 150" role="img" aria-label="هفته‌های تاریخچه و held-out روی محور مصرف، با خط سقف quantile و خط میانگین + 2 std"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>سقف P_q</small><strong data-out="pq">0</strong></div>' +
            '<div class="lab-metric brand"><small>گرد‌شده به بالا</small><strong data-out="nice">0</strong></div>' +
            '<div class="lab-metric accent"><small>نرخ عبور روی held-out</small><strong data-out="exc">0</strong></div>' +
            '<div class="lab-metric"><small>نرخ عبور هدف</small><strong data-out="tgt">0</strong></div>' +
            '<div class="lab-metric"><small>سقف mean + 2std</small><strong data-out="m2s">0</strong></div>' +
            '<div class="lab-metric"><small>نرخ عبور آن سقف</small><strong data-out="m2e">0</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('تاریخچه: ده هفته‌ی مصرف kWh فصل <span dir="ltr">[4, 47, 48, 49, 50, 51, 52, 53, 54, 55]</span> (P80 = 53.2 و mean + 2 std = 76.47 مثل خروجی فصل). 24 هفته‌ی held-out ساختگی است.');

        var svg = el.querySelector('svg');
        var render = function () {
          var qp = clamp(Math.round(inVal(el, 'q', 80)), 50, 99), q = qp / 100;
          var pq = quantileLin(history, q), nc = niceCeil(pq);
          var k = exceed(pq), k2 = exceed(m2s), nH = heldOut.length;
          setOut(el, 'q', fmt(q, 2));
          setOut(el, 'pq', fmt(pq, 2)); setOut(el, 'nice', fmt(nc, 0));
          setOut(el, 'exc', k + '/' + nH + ' = ' + fmt((k / nH) * 100, 0) + '%'); setOut(el, 'tgt', fmt((1 - q) * 100, 0) + '%');
          setOut(el, 'm2s', fmt(m2s, 2)); setOut(el, 'm2e', k2 + '/' + nH + ' = ' + fmt((k2 / nH) * 100, 0) + '%');
          setPressed(el, function (c) { return Number(c.dataset.q) === qp; });
          setHtml(el, 'insight', 'سقف ' + b('P' + qp + ' = ' + fmt(pq, 1)) + ' (گرد‌شده ' + b(fmt(nc, 0)) + ') را ' + b(k + ' از ' + nH) + ' هفته‌ی بعدی رد کردند، یعنی ' + b(fmt((k / nH) * 100, 0) + '%') +
            ' در برابر هدف ' + b(fmt((1 - q) * 100, 0) + '%') + ' (با نمونه‌ی کم، فاصله‌ی چند درصدی عادی است). فرمول mean + 2×std سقف را تا ' + b(fmt(m2s, 1)) + ' می‌برد، چون هفته‌ی تعطیل std را باد کرده؛ هیچ هفته‌ای به آن نمی‌رسد.');
          if (!svg) return;
          var X = function (v) { return 30 + (v / 80) * 420; };
          var out = ln(30, 118, 450, 118, 'var(--line)', 1.5);
          [0, 20, 40, 60, 80].forEach(function (t) { out += ln(X(t), 118, X(t), 123, 'var(--line)', 1.5) + tx(X(t), 138, t, { s: 11 }); });
          history.forEach(function (v) { out += '<circle cx="' + fmt(X(v), 1) + '" cy="82" r="5" fill="var(--brand)" opacity="0.85"/>'; });
          heldOut.forEach(function (v, i) {
            out += '<circle cx="' + fmt(X(v), 1) + '" cy="' + (100 - (i % 2) * 0) + '" r="3.5" fill="' + (v > pq ? 'var(--accent)' : 'none') + '" stroke="var(--accent)" stroke-width="1.5"/>';
          });
          out += tx(30, 60, 'history', { a: 'start', s: 11, f: 'var(--brand-ink)', w: 700 }) + tx(450, 60, 'held-out (toy)', { a: 'end', s: 11, f: 'var(--accent)', w: 700 }) +
            ln(X(pq), 24, X(pq), 118, 'var(--brand)', 2.5) + tx(X(pq), 18, 'P' + qp + ' = ' + fmt(pq, 1), { s: 11, f: 'var(--brand-ink)', w: 700 }) +
            ln(X(m2s), 40, X(m2s), 118, 'var(--muted)', 2, '4 3') + tx(X(m2s), 34, 'mean+2sd ' + fmt(m2s, 0), { s: 11 });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="q"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 'q', c.dataset.q); render(); });
        });
        render();
      },

      // ---------------- ch01: one outlier vs Pearson and Spearman ----------------
      'pearson-outlier': function (el) {
        // Same data as figures/ch01_pearson_outlier.png (code/make_figures.py): five clean days plus one movable day.
        var T0 = [20, 24, 28, 32, 36], S0 = [30, 45, 50, 70, 85];
        var stat = function (x, y) {
          var t = T0.concat([x]), s = S0.concat([y]);
          return { t: t, s: s, r: pearsonR(t, s), rho: pearsonR(ranksAvg(t), ranksAvg(s)), rank: ranksAvg(s)[5] };
        };
        el.innerHTML =
          head('یک نقطه‌ی پرت در برابر Pearson و Spearman', 'مثال ساختگی') +
          '<p class="lab-desc">پنج روز تمیز (دما و تعداد بستنی فروخته‌شده، همان داده‌ی شکل فصل) و <strong>یک روز ششم</strong> که تو جابه‌جایش می‌کنی. هر بار <strong>Pearson</strong> (به مقدار حساس است) و <strong>Spearman</strong> (فقط به رتبه حساس است) از نو حساب می‌شوند.</p>' +
          tryLine('فروش روز ششم را روی 500 بگذار (اشتباه تایپی فصل): Pearson از حدود 0.99 به حدود <bdi dir="ltr">-0.30</bdi> می‌افتد و Spearman روی 0.43 می‌ماند. بعد فروش را از 100 تا 550 ببر: Spearman اصلاً تکان نمی‌خورد، ولی Pearson ادامه می‌دهد.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" dir="ltr" data-y="500" aria-pressed="false">typo: 22 C, sales 500</button>' +
            '<button type="button" class="lab-chip" dir="ltr" data-y="50" aria-pressed="false">fixed: 22 C, sales 50</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            rangeRow('فروش روز ششم:', 'y', 'min="0" max="550" step="1"', 500) +
            rangeRow('دمای روز ششم:', 'x', 'min="17" max="39" step="1"', 22) +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 220" role="img" aria-label="نمودار پراکندگی شش روز: دما در برابر فروش بستنی، با خط رگرسیون"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>Pearson (شش نقطه)</small><strong data-out="r">0</strong></div>' +
            '<div class="lab-metric accent"><small>Spearman (شش نقطه)</small><strong data-out="rho">0</strong></div>' +
            '<div class="lab-metric"><small>Pearson پنج روز تمیز</small><strong data-out="r5">0</strong></div>' +
            '<div class="lab-metric"><small>رتبه‌ی فروش روز ششم (از 6)</small><strong data-out="rk">0</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('پنج روز: دما <span dir="ltr">[20, 24, 28, 32, 36]</span> و فروش <span dir="ltr">[30, 45, 50, 70, 85]</span>. روز ششم در فصل <span dir="ltr">(22, 500)</span> است. Spearman همان Pearson روی رتبه‌هاست و رتبه‌های مساوی میانگین می‌گیرند. عددها با <span dir="ltr">scipy.stats.pearsonr / spearmanr</span> یکی‌اند.');

        var svg = el.querySelector('svg');
        var r5 = pearsonR(T0, S0);
        var render = function () {
          var y = clamp(Math.round(inVal(el, 'y', 500)), 0, 550), x = clamp(Math.round(inVal(el, 'x', 22)), 17, 39);
          var st = stat(x, y), hiEnd = stat(x, 550), yy, lo = { r: 9, s: 9 }, hi = { r: -9, s: -9 }, sw;
          for (yy = 0; yy <= 550; yy += 5) {
            sw = stat(x, yy);
            lo.r = Math.min(lo.r, sw.r); hi.r = Math.max(hi.r, sw.r); lo.s = Math.min(lo.s, sw.rho); hi.s = Math.max(hi.s, sw.rho);
          }
          setOut(el, 'y', y); setOut(el, 'x', x);
          setOut(el, 'r', fmt(st.r, 2)); setOut(el, 'rho', fmt(st.rho, 2)); setOut(el, 'r5', fmt(r5, 2)); setOut(el, 'rk', fmt(st.rank, st.rank % 1 ? 1 : 0)); // tied sales share a half rank, e.g. 3.5
          setPressed(el, function (c) { return Number(c.dataset.y) === y && x === 22; });
          setHtml(el, 'insight', 'الان ' + b('Pearson = ' + fmt(st.r, 2)) + ' و ' + b('Spearman = ' + fmt(st.rho, 2)) + '. اگر همین نقطه را روی کل محور فروش (0 تا 550) بچرخانی، Pearson از ' + b(fmt(lo.r, 2)) + ' تا ' + b(fmt(hi.r, 2)) +
            ' می‌رود (پهنای ' + b(fmt(hi.r - lo.r, 2)) + ') ولی Spearman فقط از ' + b(fmt(lo.s, 2)) + ' تا ' + b(fmt(hi.s, 2)) + ' (پهنای ' + b(fmt(hi.s - lo.s, 2)) + '). ' +
            (st.rank === 6 ? 'این نقطه از همه بالاتر است و رتبه‌اش ثابت است، پس بالاتر بردنش Spearman را عوض نمی‌کند ولی ' + (hiEnd.r < st.r - 0.005 ? 'Pearson را باز هم پایین می‌کشد (تا ' + b(fmt(hiEnd.r, 2)) + ' در فروش 550).' : hiEnd.r > st.r + 0.005 ? 'Pearson هنوز بالا می‌رود (تا ' + b(fmt(hiEnd.r, 2)) + ' در فروش 550)، چون دمای این روز هم بالاست.' : 'Pearson تقریباً ثابت است.') : 'این نقطه هنوز بالاتر از همه نیست و رتبه‌اش با حرکت عوض می‌شود، برای همین Spearman هم کمی تکان می‌خورد؛ فقط وقتی از بقیه رد شد ثابت می‌ماند.'));
          if (!svg) return;
          var X = function (v) { return 40 + ((v - 16) / 24) * 420; }, Y = function (v) { return 180 - (v / 560) * 160; };
          var mt = meanOf(st.t), ms = meanOf(st.s), sxy = 0, sxx = 0, i;
          for (i = 0; i < 6; i++) { sxy += (st.t[i] - mt) * (st.s[i] - ms); sxx += (st.t[i] - mt) * (st.t[i] - mt); }
          var slope = sxy / sxx, icpt = ms - slope * mt;
          var out = '<clipPath id="lab-pearson-outlier-clip"><rect x="40" y="16" width="420" height="168"/></clipPath>' +
            ln(40, 180, 460, 180, 'var(--line)', 1.5) + ln(40, 20, 40, 180, 'var(--line)', 1.5);
          [20, 25, 30, 35, 40].forEach(function (t) { out += ln(X(t), 180, X(t), 185, 'var(--line)', 1.5) + tx(X(t), 200, t, { s: 11 }); });
          [0, 250, 500].forEach(function (v) { out += ln(36, Y(v), 40, Y(v), 'var(--line)', 1.5) + tx(34, Y(v) + 4, v, { a: 'end', s: 11 }); });
          out += '<g clip-path="url(#lab-pearson-outlier-clip)">' + ln(X(16), Y(slope * 16 + icpt), X(40), Y(slope * 40 + icpt), 'var(--muted)', 2, '5 4') + '</g>';
          for (i = 0; i < 5; i++) out += '<circle cx="' + fmt(X(st.t[i]), 1) + '" cy="' + fmt(Y(st.s[i]), 1) + '" r="5" fill="var(--brand)"/>';
          out += '<circle cx="' + fmt(X(x), 1) + '" cy="' + fmt(Y(y), 1) + '" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>' +
            tx(250, 214, 'temperature (C)', { s: 11 }) + tx(44, 14, 'sales', { a: 'start', s: 11 });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="y"]'), 'input', render);
        listen(el.querySelector('[data-in="x"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (c) {
          c.addEventListener('click', function () { setIn(el, 'y', c.dataset.y); setIn(el, 'x', 22); render(); });
        });
        render();
      },

      // ---------------- ch07: pinball loss and the q-quantile ----------------
      'pinball-q': function (el) {
        var weeks = [52, 48, 55, 50, 4, 51, 49, 53, 47, 54]; // the chapter's ten weekly kWh values (week 5 is a holiday)
        var sorted = weeks.slice().sort(function (a, c) { return a - c; }), n = weeks.length;
        var pinball = function (q, c) { // mean over weeks of q*(y-c) if y>=c, else (1-q)*(c-y); same as code/make_figures.py
          return meanOf(weeks.map(function (v) { return Math.max(q * (v - c), (q - 1) * (v - c)); }));
        };
        // Exact minimisers: q*n whole -> every c between two neighbouring sorted weeks; otherwise one week value.
        var minSet = function (qp) {
          var k = (qp * n) / 100;
          return k === Math.round(k) ? { lo: sorted[k - 1], hi: sorted[k], flat: true } : { lo: sorted[Math.ceil(k) - 1], hi: sorted[Math.ceil(k) - 1], flat: false };
        };
        el.innerHTML =
          head('زیان pinball و چرا کمینه‌اش همان quantile است', 'مثال ساختگی') +
          '<p class="lab-desc">ده هفته‌ی مصرف برق فصل (هفته‌ی پنجم تعطیلات بود). برای سقف <code>c</code> زیان pinball را روی همه‌ی هفته‌ها میانگین می‌گیریم: هفته‌ای که از سقف بالاتر رفته <code>q × فاصله</code> و هفته‌ای که پایین‌تر مانده <code>(1 - q) × فاصله</code> جریمه می‌دهد. منحنی زیان را بر حسب <code>c</code> می‌بینی.</p>' +
          tryLine('q را روی 0.80 بگذار و c را بکش: کمترین زیان درست جایی است که c بین 53 و 54 است و <code>P80 = 53.2</code> (numpy) همان‌جاست. بعد q را روی 0.75 ببر: کمینه یک نقطه‌ی تنها (53) می‌شود و P75 از numpy کمی کنارش است.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-act="pq" aria-pressed="false">c = <bdi dir="ltr">P_q</bdi> (numpy)</button>' +
            '<button type="button" class="lab-chip" data-act="min" aria-pressed="false">c = وسط کمینه‌ی دقیق</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            rangeRow('سطح quantile (q):', 'q', 'min="10" max="90" step="5"', 80) +
            rangeRow('سقف پیشنهادی (c):', 'c', 'min="40" max="60" step="0.1"', 50) +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 190" role="img" aria-label="منحنی میانگین زیان pinball بر حسب سقف c، با نشانه‌ی کمینه و c فعلی"></svg>' +
          '<div class="lab-legend"><span><i class="lg-model"></i>زیان pinball</span><span><i class="lg-train"></i>کمینه‌ی دقیق</span><span><i class="lg-jump"></i>c فعلی</span></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric accent"><small>زیان میانگین در c</small><strong data-out="loss">0</strong></div>' +
            '<div class="lab-metric"><small>زیان کل (10 هفته)</small><strong data-out="tot">0</strong></div>' +
            '<div class="lab-metric brand"><small>کمترین زیان میانگین</small><strong data-out="min">0</strong></div>' +
            '<div class="lab-metric brand"><small>جای کمینه‌ی دقیق</small><strong data-out="where">0</strong></div>' +
            '<div class="lab-metric"><small>P_q با numpy</small><strong data-out="pq">0</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('هفته‌ها: <span dir="ltr">[52, 48, 55, 50, 4, 51, 49, 53, 47, 54] kWh</span>، همان داده‌ی شکل <span dir="ltr">ch07_pinball.png</span>. محور c از 40 شروع می‌شود، پس هفته‌ی 4 پیدا نیست ولی در زیان حساب می‌شود. P_q همان <span dir="ltr">np.quantile(weeks, q)</span> (درون‌یابی linear) است.');

        var svg = el.querySelector('svg');
        var render = function () {
          var qp = clamp(Math.round(inVal(el, 'q', 80) / 5) * 5, 10, 90), q = qp / 100, c = clamp(inVal(el, 'c', 50), 40, 60);
          var pq = quantileLin(weeks, q), ms = minSet(qp), loss = pinball(q, c), lmin = pinball(q, ms.lo);
          var pts = [], ymax = 0, v, i;
          for (v = 40; v <= 60.0001; v += 0.25) { pts.push([v, pinball(q, v)]); ymax = Math.max(ymax, pts[pts.length - 1][1]); }
          ymax *= 1.08;
          setOut(el, 'q', fmt(q, 2)); setOut(el, 'c', fmt(c, 1));
          setOut(el, 'loss', fmt(loss, 3)); setOut(el, 'tot', fmt(loss * n, 2)); setOut(el, 'min', fmt(lmin, 3));
          setOut(el, 'where', ms.flat ? '[' + ms.lo + ', ' + ms.hi + ']' : String(ms.lo)); setOut(el, 'pq', fmt(pq, 2));
          setPressed(el, function (ch) { return Math.abs(c - (ch.dataset.act === 'pq' ? pq : (ms.lo + ms.hi) / 2)) < 0.05; });
          var inside = pq >= ms.lo - 1e-9 && pq <= ms.hi + 1e-9, lpq = pinball(q, pq);
          setHtml(el, 'insight', (ms.flat
            ? b('q × 10 = ' + fmt(q * n, 0)) + ' عدد صحیح است، پس کمینه یک <strong>بازه</strong> است: هر سقف بین ' + b(ms.lo) + ' و ' + b(ms.hi) + ' زیان یکسان ' + b(fmt(lmin, 3)) + ' دارد (در آن بازه جریمه‌ی هفته‌های بالا و پایین سقف دقیقاً هم را خنثی می‌کنند). ' + b('P' + qp + ' = ' + fmt(pq, 2)) + ' از numpy درون همین بازه است.'
            : b('q × 10 = ' + fmt(q * n, 1)) + ' عدد صحیح نیست، پس کمینه فقط <strong>یک نقطه</strong> است: خود هفته‌ی ' + b(ms.lo) + ' با زیان ' + b(fmt(lmin, 3)) + '. numpy با درون‌یابی ' + b('P' + qp + ' = ' + fmt(pq, 2)) + ' می‌دهد که ' + (inside ? 'درون کمینه است' : 'کمی کنار آن است و زیانش ' + b(fmt(lpq, 3)) + ' (فقط ' + b(fmt(lpq - lmin, 3)) + ' بیشتر) است') + '؛ یعنی quantile درون‌یابی‌شده و کمینه‌ی دقیق حداکثر یک فاصله‌ی بین دو هفته‌ی کنار هم فرق دارند.') +
            ' سقف فعلی ' + b('c = ' + fmt(c, 1)) + ' زیان ' + b(fmt(loss, 3)) + ' دارد' + (loss > lmin + 1e-9 ? ' (' + b(fmt(loss - lmin, 3)) + ' بالاتر از کمینه)' : ' و روی کمینه است') + '.');
          if (!svg) return;
          var X = function (cv) { return 40 + ((cv - 40) / 20) * 420; }, Y = function (l) { return 150 - (l / ymax) * 125; };
          var out = ln(40, 150, 460, 150, 'var(--line)', 1.5);
          [40, 45, 50, 55, 60].forEach(function (t) { out += ln(X(t), 150, X(t), 155, 'var(--line)', 1.5) + tx(X(t), 172, t, { s: 11 }); });
          weeks.forEach(function (w) { if (w >= 40) out += ln(X(w), 143, X(w), 150, 'var(--muted)', 1.5); });
          out += '<polyline fill="none" stroke="var(--ink)" stroke-width="2.2" points="' + pts.map(function (p) { return fmt(X(p[0]), 1) + ',' + fmt(Y(p[1]), 1); }).join(' ') + '"/>';
          var a = Math.max(ms.lo, 40), z = Math.min(ms.hi, 60);
          out += ln(X(a), Y(lmin), X(z), Y(lmin), 'var(--brand)', 6) + '<circle cx="' + fmt(X(a), 1) + '" cy="' + fmt(Y(lmin), 1) + '" r="5" fill="var(--brand)"/>' +
            tx(X((a + z) / 2), Y(lmin) - 12, 'min', { s: 11, f: 'var(--brand-ink)', w: 700 }) +
            ln(X(c), 20, X(c), 150, 'var(--accent)', 2, '4 3') + '<circle cx="' + fmt(X(c), 1) + '" cy="' + fmt(Y(loss), 1) + '" r="5.5" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>' +
            tx(460, 16, 'q = ' + fmt(q, 2), { a: 'end', s: 11, w: 700 }) + tx(44, 16, 'loss', { a: 'start', s: 11 });
          svg.innerHTML = out;
        };
        listen(el.querySelector('[data-in="q"]'), 'input', render);
        listen(el.querySelector('[data-in="c"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (ch) {
          ch.addEventListener('click', function () {
            var qp = clamp(Math.round(inVal(el, 'q', 80) / 5) * 5, 10, 90), ms = minSet(qp);
            var target = ch.dataset.act === 'pq' ? quantileLin(weeks, qp / 100) : (ms.lo + ms.hi) / 2;
            setIn(el, 'c', fmt(clamp(target, 40, 60), 1)); render();
          });
        });
        render();
      },

      // ---------------- ch08: reliability diagram, Brier, ECE, AUC and temperature scaling ----------------
      reliability: function (el) {
        // 400 deterministic toy predictions: true logit z ~ N(0, 1.5^2); the outcome is drawn from sigmoid(z).
        // The model reports sigmoid(k * z / T): k > 1 is overconfidence, T is the post-hoc temperature (1 = none).
        var seed = 8;
        var rnd = function () { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
        var gauss = function () { return Math.sqrt(-2 * Math.log(Math.max(rnd(), 1e-9))) * Math.cos(2 * Math.PI * rnd()); };
        var sig = function (u) { return 1 / (1 + Math.exp(-u)); };
        var zs = [], ys = [], N = 400, i, z;
        for (i = 0; i < N; i++) { z = gauss() * 1.5; zs.push(z); ys.push(rnd() < sig(z) ? 1 : 0); }
        var T = 1, before = null;
        var logLoss = function (kk, tt) { // stable softplus form of the mean negative log-likelihood
          var s = 0, u;
          for (var j = 0; j < N; j++) { u = (zs[j] * kk) / tt; s += Math.max(u, 0) + Math.log(1 + Math.exp(-Math.abs(u))) - ys[j] * u; }
          return s / N;
        };
        var metrics = function (kk, tt, nb) {
          var u = zs.map(function (v) { return (v * kk) / tt; }), p = u.map(sig), j, brier = 0;
          for (j = 0; j < N; j++) brier += (p[j] - ys[j]) * (p[j] - ys[j]);
          var edges = []; // same equal-width bins as ece() in the chapter code: digitize against linspace(0, 1, n_bins + 1)[1:-1]
          for (j = 1; j < nb; j++) edges.push(j / nb);
          var cnt = [], sp = [], sy = [];
          for (j = 0; j < nb; j++) { cnt.push(0); sp.push(0); sy.push(0); }
          p.forEach(function (pv, m) {
            var bi = 0; while (bi < edges.length && pv >= edges[bi]) bi++;
            cnt[bi]++; sp[bi] += pv; sy[bi] += ys[m];
          });
          var ece = 0, bins = [];
          for (j = 0; j < nb; j++) if (cnt[j]) { // weighted mean gap over non-empty bins
            bins.push({ x: sp[j] / cnt[j], y: sy[j] / cnt[j], n: cnt[j], i: j });
            ece += (cnt[j] / N) * Math.abs(sy[j] / cnt[j] - sp[j] / cnt[j]);
          }
          var rk = ranksAvg(u), np = 0, rs = 0;
          ys.forEach(function (yv, m) { if (yv) { np++; rs += rk[m]; } });
          var auc = (rs - (np * (np + 1)) / 2) / (np * (N - np)); // Mann-Whitney U / (pos * neg); only the order of u matters
          return { brier: brier / N, ece: ece, auc: auc, ll: logLoss(kk, tt), bins: bins, cnt: cnt };
        };
        el.innerHTML =
          head('نمودار reliability، ECE و AUC با calibrate', 'مثال ساختگی') +
          '<p class="lab-desc">400 پیش‌بینی ساختگی که نتیجه‌ی واقعی هرکدام از «احتمال درست» خودش قرعه‌کشی شده. مدل احتمال را با ضریب «بیش‌اطمینانی» روی logit می‌گوید: ضریب 1 یعنی درست، بیشتر از 1 یعنی بیش‌ازحد مطمئن. هر نقطه‌ی نمودار یک سطل است: میانگین پیش‌بینی (افقی) در برابر سهم واقعی (عمودی).</p>' +
          tryLine('ضریب بیش‌اطمینانی را روی 3 بگذار: نقطه‌ها از خط قطری جدا می‌شوند و ECE بالا می‌رود. بعد «calibrate» را بزن: نقطه‌ها به قطر برمی‌گردند، Brier و ECE پایین می‌آیند، ولی AUC یک رقم هم عوض نمی‌شود.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-act="cal" aria-pressed="false">calibrate: دمای T را با log loss پیدا کن</button>' +
            '<button type="button" class="lab-chip" data-act="raw" aria-pressed="true">مدل خام (T = 1)</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            rangeRow('بیش‌اطمینانی (ضریب logit):', 'k', 'min="1" max="4" step="0.1"', 2.5) +
            rangeRow('تعداد سطل‌ها:', 'nb', 'min="3" max="20" step="1"', 10) +
          '</div>' +
          '<svg class="lab-svg" viewBox="0 0 480 250" role="img" aria-label="نمودار reliability: میانگین پیش‌بینی هر سطل در برابر سهم واقعی، با خط قطری و تعداد نمونه‌ی هر سطل"></svg>' +
          '<div class="lab-legend"><span><i class="lg-train"></i>سطل‌ها</span><span><i class="lg-true"></i>قطر (کالیبره)</span><span><i class="lg-jump"></i>فاصله‌ی سطل از قطر</span></div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>Brier</small><strong data-out="brier">0</strong></div>' +
            '<div class="lab-metric accent"><small>ECE</small><strong data-out="ece">0</strong></div>' +
            '<div class="lab-metric"><small>AUC</small><strong data-out="auc">0</strong></div>' +
            '<div class="lab-metric"><small>log loss</small><strong data-out="ll">0</strong></div>' +
            '<div class="lab-metric"><small>دمای T</small><strong data-out="t">0</strong></div>' +
          '</div>' +
          insightBox +
          srcNote('داده: 400 نمونه با PRNG ثابت (<span dir="ltr">seed 8</span>)، logit واقعی <span dir="ltr">N(0, 1.5²)</span>. ECE مثل تابع <span dir="ltr">ece()</span> فصل است: سطل‌های هم‌عرض، میانگین وزنی <span dir="ltr">|سهم واقعی - میانگین پیش‌بینی|</span> با وزن سهم نمونه‌های هر سطل (سطل خالی کنار می‌رود). calibrate: جست‌وجوی شبکه‌ای T از 0.2 تا 6 با گام 0.01 که log loss را کمینه می‌کند.');

        var svg = el.querySelector('svg');
        var render = function () {
          var kk = clamp(inVal(el, 'k', 2.5), 1, 4), nb = clamp(Math.round(inVal(el, 'nb', 10)), 3, 20);
          var m = metrics(kk, T, nb), j;
          setOut(el, 'k', fmt(kk, 1)); setOut(el, 'nb', nb);
          setOut(el, 'brier', fmt(m.brier, 4)); setOut(el, 'ece', fmt(m.ece, 4)); setOut(el, 'auc', fmt(m.auc, 4)); setOut(el, 'll', fmt(m.ll, 4)); setOut(el, 't', fmt(T, 2));
          setPressed(el, function (c) { return (c.dataset.act === 'raw') === (T === 1); });
          if (T !== 1 && before) {
            setHtml(el, 'insight', 'calibrate دمای ' + b('T = ' + fmt(T, 2)) + ' را پیدا کرد (ضریب بیش‌اطمینانی ' + b(fmt(kk, 1)) + ' بود). ' + b('ECE: ' + fmt(before.ece, 4) + ' ← ' + fmt(m.ece, 4)) + ' و ' + b('Brier: ' + fmt(before.brier, 4) + ' ← ' + fmt(m.brier, 4)) +
              '، ولی ' + b('AUC: ' + fmt(before.auc, 4) + ' ← ' + fmt(m.auc, 4)) + ' <strong>تغییر نکرد</strong>: تقسیم logit بر عدد ثابت ترتیب نمونه‌ها را عوض نمی‌کند و AUC فقط ترتیب را می‌بیند. calibrate اعتماد به عدد را درست می‌کند، نه توان جداسازی را. ECE هم صفر نمی‌شود، چون با 400 نمونه و ' + b(nb) + ' سطل نویز دارد (سطل بیشتر، نویز بیشتر).' + (m.ece > before.ece ? ' این‌جا ECE حتی کمی بالاتر رفت: مدل از قبل تقریباً کالیبره بود و T فقط log loss را کمینه می‌کند، نه ECE را.' : ''));
          } else if (kk === 1) {
            setHtml(el, 'insight', 'با ضریب ' + b('1.0') + ' مدل از ابتدا کالیبره است: ' + b('ECE = ' + fmt(m.ece, 4)) + ' فقط نویز نمونه‌ی 400تایی است. ضریب را بالا ببر تا بیش‌اطمینانی را ببینی.');
          } else {
            setHtml(el, 'insight', 'سطل‌های بالای 0.5 زیر قطر و سطل‌های پایین 0.5 بالای آن‌اند: مدل بیش‌ازحد مطمئن است. ' + b('ECE = ' + fmt(m.ece, 4)) + ' یعنی احتمال‌ها به‌طور متوسط ' + b(fmt(m.ece * 100, 1)) + ' واحد درصد از واقعیت دورند، در حالی که ' + b('AUC = ' + fmt(m.auc, 4)) + ' (فقط ترتیب) با بیش‌اطمینانی عوض نمی‌شود. «calibrate» را بزن.');
          }
          if (!svg) return;
          var X = function (v) { return 50 + v * 200; }, Y = function (v) { return 220 - v * 200; };
          var out = ln(50, 220, 250, 220, 'var(--line)', 1.5) + ln(50, 20, 50, 220, 'var(--line)', 1.5);
          [0, 0.5, 1].forEach(function (t) { out += ln(X(t), 220, X(t), 225, 'var(--line)', 1.5) + tx(X(t), 240, fmt(t, 1), { s: 11 }) + ln(45, Y(t), 50, Y(t), 'var(--line)', 1.5) + tx(43, Y(t) + 4, fmt(t, 1), { a: 'end', s: 11 }); });
          out += ln(X(0), Y(0), X(1), Y(1), 'var(--muted)', 2, '5 4');
          m.bins.forEach(function (bn) { out += ln(X(bn.x), Y(bn.x), X(bn.x), Y(bn.y), 'var(--accent)', 2); });
          out += '<polyline fill="none" stroke="var(--brand)" stroke-width="1.5" points="' + m.bins.map(function (bn) { return fmt(X(bn.x), 1) + ',' + fmt(Y(bn.y), 1); }).join(' ') + '"/>';
          m.bins.forEach(function (bn) { out += '<circle cx="' + fmt(X(bn.x), 1) + '" cy="' + fmt(Y(bn.y), 1) + '" r="' + fmt(3 + Math.sqrt(bn.n / N) * 9, 1) + '" fill="var(--brand)" opacity="0.85" stroke="var(--surface)" stroke-width="1.5"/>'; });
          var mx = Math.max.apply(null, m.cnt), w = 190 / nb;
          out += tx(270, 16, 'count per bin', { a: 'start', s: 11 }) + ln(270, 220, 460, 220, 'var(--line)', 1.5);
          for (j = 0; j < nb; j++) if (m.cnt[j]) out += '<rect x="' + fmt(270 + j * w + 0.5, 1) + '" y="' + fmt(220 - (m.cnt[j] / mx) * 180, 1) + '" width="' + fmt(Math.max(w - 1, 1), 1) + '" height="' + fmt((m.cnt[j] / mx) * 180, 1) + '" fill="var(--brand)" opacity="0.35"/>';
          out += tx(270, 240, '0', { a: 'start', s: 11 }) + tx(460, 240, '1', { a: 'end', s: 11 }) + tx(150, 14, 'actual vs predicted', { s: 11 });
          svg.innerHTML = out;
        };
        var onChange = function () { T = 1; before = null; render(); }; // a new model: the old temperature no longer fits
        listen(el.querySelector('[data-in="k"]'), 'input', onChange);
        listen(el.querySelector('[data-in="nb"]'), 'input', render);
        listen(el.querySelector('[data-act="cal"]'), 'click', function () {
          var kk = clamp(inVal(el, 'k', 2.5), 1, 4), nb = clamp(Math.round(inVal(el, 'nb', 10)), 3, 20), best = 1, bl = Infinity, t, l;
          before = metrics(kk, 1, nb);
          for (t = 20; t <= 600; t++) { l = logLoss(kk, t / 100); if (l < bl) { bl = l; best = t / 100; } }
          T = best; render();
        });
        listen(el.querySelector('[data-act="raw"]'), 'click', function () { T = 1; before = null; render(); });
        render();
      },

      // ---------------- ch09: PSI drift ----------------
      psi: function (el) {
        // 10 reference deciles of a standard normal score; the "new" scores are Normal(shift, scale).
        var cuts = [], i;
        var inv = function (p) { var lo = -8, hi = 8, m, k; for (k = 0; k < 60; k++) { m = (lo + hi) / 2; if (normCdf(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; };
        for (i = 1; i < 10; i++) cuts.push(inv(i / 10));
        var shares = function (shift, scale) {
          var cdfs = [0].concat(cuts.map(function (c) { return normCdf((c - shift) / scale); })).concat([1]);
          return cdfs.slice(1).map(function (v, idx) { return v - cdfs[idx]; });
        };
        el.innerHTML =
          head('رانش داده و PSI', 'مثال ساختگی') +
          '<p class="lab-desc">امتیازهای مرجع به 10 bin هم‌سهم (هر کدام 10%) تقسیم شده‌اند. توزیع امتیازهای تازه را جابه‌جا یا پهن کن و ببین <code>PSI = Σ (c - r) · ln(c / r)</code> چطور بالا می‌رود. مرجع و داده‌ی تازه هر دو ساختگی (نرمال) هستند.</p>' +
          tryLine('میانگین امتیاز تازه را کم‌کم بالا ببر (مثل یک کمپین اسپم): PSI از 0.1 (زیر نظر) رد می‌شود و به 0.25 (بررسی) می‌رسد. بعد فقط پهنا را عوض کن: حتی بدون جابه‌جایی میانگین هم PSI بالا می‌رود.') +
          '<div class="lab-chips">' +
            '<button type="button" class="lab-chip" data-s="0" data-c="1" aria-pressed="false">بدون تغییر</button>' +
            '<button type="button" class="lab-chip" data-s="0.2" data-c="1" aria-pressed="false">جابه‌جایی کم</button>' +
            '<button type="button" class="lab-chip" data-s="0.45" data-c="1" aria-pressed="false">جابه‌جایی متوسط</button>' +
            '<button type="button" class="lab-chip" data-s="0.9" data-c="1" aria-pressed="false">کمپین اسپم</button>' +
            '<button type="button" class="lab-chip" data-s="0" data-c="1.8" aria-pressed="false">فقط پهن‌تر</button>' +
          '</div>' +
          '<div class="lab-controls">' +
            rangeRow('جابه‌جایی میانگین (واحد std):', 'shift', 'min="-1.5" max="2" step="0.05"', '0.00') +
            rangeRow('پهنای توزیع تازه (ضریب):', 'scale', 'min="0.5" max="2" step="0.05"', '1.00') +
          '</div>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric accent"><small>PSI کل</small><strong data-out="psi">0</strong></div>' +
            '<div class="lab-metric brand"><small>وضعیت</small><strong class="fa" data-out="state" dir="rtl">-</strong></div>' +
          '</div>' +
          '<div class="lab-legend"><span><i class="lg-train"></i>سهم مرجع r (همیشه 10%)</span><span><i class="lg-val"></i>سهم تازه c</span></div>' +
          '<svg class="lab-svg" data-out="bins" viewBox="0 0 480 208" role="img" aria-label="سهم داده‌ی تازه در هر یک از ده bin"></svg>' +
          '<svg class="lab-svg" data-out="gauge" viewBox="0 0 480 72" role="img" aria-label="PSI روی مقیاس با مرزهای 0.1 و 0.25"></svg>' +
          insightBox +
          srcNote('قاعده‌ی سرانگشتی فصل: PSI زیر 0.1 پایدار، 0.1 تا 0.25 زیر نظر، بالای 0.25 بررسی. مرزهای bin از امتیازهای مرجع ساخته می‌شوند، نه از داده‌ی تازه.');

        var binsSvg = el.querySelector('[data-out="bins"]'), gSvg = el.querySelector('[data-out="gauge"]');
        var render = function () {
          var shift = inVal(el, 'shift', 0), scale = inVal(el, 'scale', 1);
          var c = shares(shift, scale), r = 0.1, parts = c.map(function (cv) { var cc = Math.max(cv, 1e-4); return (cc - r) * Math.log(cc / r); });
          var total = parts.reduce(function (a, v) { return a + v; }, 0);
          setOut(el, 'shift', signed(shift, 2)); setOut(el, 'scale', fmt(scale, 2));
          setOut(el, 'psi', fmt(total, 3));
          var state = total < 0.1 ? 'پایدار' : (total < 0.25 ? 'زیر نظر' : 'بررسی');
          setOut(el, 'state', state);
          setPressed(el, function (ch) { return Math.abs(Number(ch.dataset.s) - shift) < 1e-9 && Math.abs(Number(ch.dataset.c) - scale) < 1e-9; });
          var top = c.indexOf(Math.max.apply(null, c));
          setHtml(el, 'insight', 'PSI = ' + b(fmt(total, 3)) + ' (' + state + '). بیشترین سهم تازه در bin شماره‌ی ' + b(top + 1) + ' است: ' + b(fmt(c[top] * 100, 1) + '%') + ' به‌جای 10%. هرچه سهم‌ها از 10% دورتر باشند، جمله‌های ' + b('(c - r) · ln(c / r)') + ' بزرگ‌تر و همیشه مثبت‌اند.');
          if (binsSvg) {
            var maxC = Math.max(0.2, Math.max.apply(null, c) * 1.1), W = 40;
            var Y = function (v) { return 150 - (v / maxC) * 120; };
            var out = ln(40, 150, 440, 150, 'var(--line)', 1.5) + ln(40, Y(0.1), 440, Y(0.1), 'var(--brand)', 1.5, '5 3');
            c.forEach(function (cv, idx) {
              var x = 40 + idx * W;
              out += '<rect x="' + fmt(x + 6, 1) + '" y="' + fmt(Y(cv), 1) + '" width="' + (W - 12) + '" height="' + fmt(150 - Y(cv), 1) + '" rx="2" fill="var(--accent)" opacity="0.8"/>' +
                tx(x + W / 2, 166, idx + 1, { s: 11 }) + tx(x + W / 2, Y(cv) - 4, fmt(cv * 100, 0), { s: 10, f: 'var(--ink)' }) +
                tx(x + W / 2, 186, fmt(parts[idx], 2), { s: 10, f: parts[idx] > 0.02 ? 'var(--accent)' : 'var(--muted)' });
            });
            out += tx(36, Y(0.1) + 4, '10%', { a: 'end', s: 10, f: 'var(--brand-ink)' }) + tx(240, 201, 'term (c - r) ln(c / r) per bin', { s: 10 });
            binsSvg.innerHTML = out;
          }
          if (gSvg) {
            var GX = function (v) { return 30 + clamp(v, 0, 0.5) / 0.5 * 420; };
            gSvg.innerHTML =
              '<rect x="' + GX(0) + '" y="24" width="' + (GX(0.1) - GX(0)) + '" height="14" fill="var(--brand)" opacity="0.35"/>' +
              '<rect x="' + GX(0.1) + '" y="24" width="' + (GX(0.25) - GX(0.1)) + '" height="14" fill="var(--accent)" opacity="0.3"/>' +
              '<rect x="' + GX(0.25) + '" y="24" width="' + (GX(0.5) - GX(0.25)) + '" height="14" fill="var(--accent)" opacity="0.7"/>' +
              ln(GX(total), 18, GX(total), 44, 'var(--ink)', 3) + tx(clamp(GX(total), 40, 440), 15, 'PSI ' + fmt(total, 3), { s: 11, f: 'var(--ink)', w: 700 }) +
              tx(GX(0), 64, '0', { s: 11 }) + tx(GX(0.1), 64, '0.1', { s: 11 }) + tx(GX(0.25), 64, '0.25', { s: 11 }) + tx(GX(0.5), 64, '0.5+', { s: 11 });
          }
        };
        listen(el.querySelector('[data-in="shift"]'), 'input', render);
        listen(el.querySelector('[data-in="scale"]'), 'input', render);
        el.querySelectorAll('.lab-chip').forEach(function (ch) {
          ch.addEventListener('click', function () { setIn(el, 'shift', ch.dataset.s); setIn(el, 'scale', ch.dataset.c); render(); });
        });
        render();
      },

      // ---------------- ch10: abstain threshold ----------------
      abstain: function (el) {
        // The ten validation reviews of the chapter: model confidence and whether the answer was correct.
        var conf = [0.95, 0.90, 0.85, 0.80, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45];
        var ok = [1, 1, 1, 1, 1, 0, 1, 0, 0, 1];
        var taus = [45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]; // integer hundredths: no float comparison surprises
        var evalTau = function (t) {
          var acc = 0, hit = 0;
          conf.forEach(function (c, i) { if (Math.round(c * 100) >= t) { acc++; hit += ok[i]; } });
          return { n: acc, cov: acc / conf.length, acc: acc ? hit / acc : 0, hit: hit };
        };
        el.innerHTML =
          head('آستانه‌ی «نمی‌دانم» (tau): پوشش در برابر دقت', 'داده‌ی همین فصل') +
          '<p class="lab-desc">ده نظر val با confidence مدل و درست یا غلط بودن جواب (از فصل). نظری که confidence آن کمتر از <code>tau</code> باشد به انسان می‌رسد. <strong>coverage</strong> سهم نظرهای خودکار و <strong>accuracy</strong> دقت فقط روی همان‌هاست.</p>' +
          tryLine('هدف دقت را روی 85% بگذار و «کمترین tau قابل قبول» را بزن (0.60، مثل فصل). بعد هدف را به 95% ببر: tau بالا می‌رود و coverage به 50% می‌افتد. ببین دقت با tau یکنوا نیست.') +
          '<div class="lab-chips"><button type="button" class="lab-chip" data-act="best" aria-pressed="false">رفتن به کمترین tau قابل قبول</button></div>' +
          '<div class="lab-controls">' +
            rangeRow('آستانه‌ی tau:', 'tau', 'min="45" max="95" step="5"', 60) +
            rangeRow('هدف دقت پذیرفته‌شده‌ها:', 'goal', 'min="70" max="100" step="1"', 85) +
          '</div>' +
          '<svg class="lab-svg" data-out="cols" viewBox="0 0 480 176" role="img" aria-label="ده نظر با confidence و درستی؛ نظرهای زیر tau کمرنگ شده‌اند"></svg>' +
          '<div class="lab-metrics">' +
            '<div class="lab-metric brand"><small>coverage (خودکار)</small><strong data-out="cov">0</strong></div>' +
            '<div class="lab-metric accent"><small>accuracy روی پذیرفته‌شده‌ها</small><strong data-out="acc">0</strong></div>' +
            '<div class="lab-metric"><small>به انسان می‌رود (از 10)</small><strong data-out="human">0</strong></div>' +
            '<div class="lab-metric"><small>کمترین tau قابل قبول</small><strong data-out="best">0</strong></div>' +
          '</div>' +
          '<div class="lab-legend"><span><i class="lg-train"></i>coverage</span><span><i class="lg-val"></i>accuracy پذیرفته‌شده‌ها</span><span><i class="lg-jump"></i>هدف</span></div>' +
          '<svg class="lab-svg" data-out="curve" viewBox="0 0 480 150" role="img" aria-label="coverage و accuracy بر حسب tau"></svg>' +
          insightBox +
          srcNote('داده: جدول «مثال عددی انتخاب tau» در فصل 10. پذیرفتن یعنی confidence ≥ tau.');

        var colsSvg = el.querySelector('[data-out="cols"]'), curveSvg = el.querySelector('[data-out="curve"]');
        var bestFor = function (goal) {
          for (var i = 0; i < taus.length; i++) if (evalTau(taus[i]).acc >= goal / 100 - 1e-9) return taus[i];
          return null;
        };
        var render = function () {
          var t = clamp(Math.round(inVal(el, 'tau', 60)), 45, 95), goal = inVal(el, 'goal', 85);
          var r = evalTau(t), best = bestFor(goal);
          setOut(el, 'tau', fmt(t / 100, 2)); setOut(el, 'goal', goal + '%');
          setOut(el, 'cov', fmt(r.cov * 100, 0) + '%');
          setOut(el, 'acc', r.n ? r.hit + '/' + r.n + ' = ' + fmt(r.acc, 3) : '-');
          setOut(el, 'human', (conf.length - r.n) + ' / ' + conf.length);
          setOut(el, 'best', best === null ? 'هیچ' : fmt(best / 100, 2));
          el.querySelectorAll('[data-act="best"]').forEach(function (c) { c.setAttribute('aria-pressed', String(best !== null && best === t)); });
          var pass = r.acc >= goal / 100 - 1e-9;
          setHtml(el, 'insight', 'با ' + b('tau = ' + fmt(t / 100, 2)) + ' تعداد ' + b(r.n) + ' نظر خودکار جواب داده می‌شود (coverage ' + b(fmt(r.cov * 100, 0) + '%') + ') با دقت ' + b(fmt(r.acc, 3)) + ' که ' +
            (pass ? 'به هدف می‌رسد' : '<strong>زیر هدف</strong> است') + '؛ ' + b(conf.length - r.n) + ' نظر به انسان می‌رود. ' + (best === null ? 'با این هدف هیچ tau ای کافی نیست.' : 'کمترین tau قابل قبول برای هدف ' + b(goal + '%') + ' برابر ' + b(fmt(best / 100, 2)) + ' است.'));
          if (colsSvg) {
            var out = ln(30, 140, 450, 140, 'var(--line)', 1.5), ty = 140 - (t / 100) * 110;
            conf.forEach(function (c, i) {
              var x = 40 + i * 41, acc = Math.round(c * 100) >= t, h = c * 110, col = ok[i] ? 'var(--brand)' : 'var(--accent)';
              out += '<rect x="' + x + '" y="' + fmt(140 - h, 1) + '" width="30" height="' + fmt(h, 1) + '" rx="3" fill="' + col + '" opacity="' + (acc ? 0.9 : 0.25) + '"' + (acc ? '' : ' stroke="' + col + '" stroke-dasharray="3 2"') + '/>' +
                tx(x + 15, 155, fmt(c, 2), { s: 10 }) + tx(x + 15, 170, ok[i] ? '✓' : '✗', { s: 12, f: col, w: 700 });
            });
            out += ln(30, ty, 450, ty, 'var(--ink)', 2, '5 3') + tx(448, ty - 5, 'tau = ' + fmt(t / 100, 2), { a: 'end', s: 11, f: 'var(--ink)', w: 700 });
            colsSvg.innerHTML = out;
          }
          if (curveSvg) {
            var X = function (v) { return 40 + ((v - 45) / 50) * 400; }, Y = function (v) { return 118 - v * 96; };
            var cp = taus.map(function (tt, i) { return (i ? 'L' : 'M') + fmt(X(tt), 1) + ' ' + fmt(Y(evalTau(tt).cov), 1); }).join(' ');
            var ap = taus.map(function (tt, i) { return (i ? 'L' : 'M') + fmt(X(tt), 1) + ' ' + fmt(Y(evalTau(tt).acc), 1); }).join(' ');
            curveSvg.innerHTML =
              ln(40, 118, 440, 118, 'var(--line)', 1.5) + ln(40, Y(goal / 100), 440, Y(goal / 100), 'var(--muted)', 1.5, '5 3') +
              '<path d="' + cp + '" fill="none" stroke="var(--brand)" stroke-width="2.5"/><path d="' + ap + '" fill="none" stroke="var(--accent)" stroke-width="2.5"/>' +
              ln(X(t), 20, X(t), 118, 'var(--ink)', 2) +
              '<circle cx="' + fmt(X(t), 1) + '" cy="' + fmt(Y(r.cov), 1) + '" r="4.5" fill="var(--brand)"/><circle cx="' + fmt(X(t), 1) + '" cy="' + fmt(Y(r.acc), 1) + '" r="4.5" fill="var(--accent)"/>' +
              tx(40, 134, '0.45', { s: 11 }) + tx(440, 134, '0.95', { s: 11 }) + tx(240, 144, 'tau', { s: 11 }) + tx(34, 26, '1.0', { a: 'end', s: 11 }) + tx(34, 122, '0', { a: 'end', s: 11 });
          }
        };
        listen(el.querySelector('[data-in="tau"]'), 'input', render);
        listen(el.querySelector('[data-in="goal"]'), 'input', render);
        listen(el.querySelector('[data-act="best"]'), 'click', function () {
          var best = bestFor(inVal(el, 'goal', 85));
          if (best !== null) setIn(el, 'tau', best);
          render();
        });
        render();
      }
    };

    labNodes.forEach(function (el) {
      var fn = labs[el.dataset.lab];
      if (!fn || el.dataset.labReady) return; // build each lab once
      el.dataset.labReady = '1';
      curLab = el.dataset.lab;
      try { fn(el); } catch (err) { el.textContent = ''; if (window.console) console.error('lab ' + curLab + ' failed', err); }
    });
  }
})();
