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
})();
