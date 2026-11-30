(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var html = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var UI = { t: {}, cats: {}, root: '', rtl: false, wa: 'https://wa.me/201001465703' };
  try { UI = JSON.parse($('#ui').textContent); } catch (e) {}
  var t = UI.t;

  var yr = $('#year'); if (yr) yr.textContent = new Date().getFullYear();

  /* Portrait fallback if the file is missing */
  var img = $('.portrait img');
  if (img) img.addEventListener('error', function () { img.classList.add('failed'); });

  /* Theme */
  var themeBtn = $('#theme');
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var cur = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', cur);
    try { localStorage.setItem('theme', cur); } catch (e) {}
  });

  /* Navigation: switch to the compact (burger) menu whenever the full menu would not fit.
     Works for every language, so long French or Urdu labels never overflow the header. */
  var navBar = $('header.site .nav'), burger = $('#burger'), menu = $('#menu');
  function fit() {
    if (!navBar) return;
    html.classList.remove('compact');
    if (innerWidth < 1360 || navBar.scrollWidth > navBar.clientWidth + 1) html.classList.add('compact');
  }
  fit();
  var rz = null;
  addEventListener('resize', function () { cancelAnimationFrame(rz); rz = requestAnimationFrame(function () { fit(); if (!html.classList.contains('compact')) setMenu(false); }); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);

  function setMenu(open) {
    if (!menu || !burger) return;
    menu.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? t['a11y.menu_close'] : t['a11y.menu_open']);
  }
  if (burger && menu) {
    burger.addEventListener('click', function () { setMenu(!menu.classList.contains('open')); });
    $$('.menu > li > a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('open')) { setMenu(false); burger.focus(); } });
  }

  /* Back-to-top */
  var top = $('#top'), ticking = false;
  if (top) {
    var onScroll = function () { top.classList.toggle('show', scrollY > 900); ticking = false; };
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    onScroll();
    top.addEventListener('click', function () { scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });
  }

  /* Hide the floating WhatsApp button while the hero's own WhatsApp CTA is on screen */
  var floatBtn = $('.wa-float'), heroCta = $('.cta-row');
  if (floatBtn && heroCta && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { floatBtn.classList.toggle('away', es[0].isIntersecting); }, { threshold: 0.6 }).observe(heroCta);
  }

  /* Active nav (scroll-spy) */
  var links = $$('#menu > li > a'), map = {};
  links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
  var alias = { who: 'about', education: 'experience' };
  if ('IntersectionObserver' in window) {
    var spy = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var id = alias[e.target.id] || e.target.id;
        links.forEach(function (l) { l.removeAttribute('aria-current'); });
        if (map[id]) map[id].setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('main section[id]').forEach(function (s) { spy.observe(s); });
  }

  /* Accordions (services, experience) */
  $$('.exp-item button').forEach(function (b) {
    b.addEventListener('click', function () {
      var item = b.closest('.exp-item'), open = item.getAttribute('data-open') !== 'true';
      item.setAttribute('data-open', open); b.setAttribute('aria-expanded', open);
    });
  });
  $$('[data-open-svc]').forEach(function (a) {
    a.addEventListener('click', function () {
      var tg = document.getElementById(a.getAttribute('data-open-svc'));
      if (!tg) return; var item = tg.closest('.exp-item');
      item.setAttribute('data-open', 'true'); $('button', item).setAttribute('aria-expanded', 'true');
    });
  });

  /* Inquiry form: validates, then opens WhatsApp with the composed message (no server, nothing stored).
     The message itself stays in English so the recipient can always read it. */
  var form = $('#inq');
  if (form) {
    var fields = { name: ['#f-name', '#e-name', t['f.err_name']], email: ['#f-mail', '#e-mail', t['f.err_email']], type: ['#f-type', '#e-type', t['f.err_type']], msg: ['#f-msg', '#e-msg', t['f.err_msg']] };
    var check = function () {
      var ok = true, first = null;
      Object.keys(fields).forEach(function (k) {
        var el = $(fields[k][0]), er = $(fields[k][1]), v = el.value.trim(), bad = !v || (k === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v));
        el.setAttribute('aria-invalid', bad); el.setAttribute('aria-describedby', fields[k][1].slice(1));
        er.textContent = bad ? fields[k][2] : '';
        if (bad) { ok = false; if (!first) first = el; }
      });
      if (first) first.focus();
      return ok;
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var out = $('#inq-ok'); out.textContent = '';
      if (!check()) return;
      var g = function (id) { return $(id).value.trim(); };
      var lines = ['Hello Major General Elsayed Ellakka,', '', 'Inquiry type: ' + g('#f-type'), 'Name: ' + g('#f-name')];
      if (g('#f-org')) lines.push('Organization: ' + g('#f-org'));
      lines.push('Email: ' + g('#f-mail'));
      if (g('#f-country')) lines.push('Country: ' + g('#f-country'));
      lines.push('', g('#f-msg'));
      var w = window.open(UI.wa + '?text=' + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
      out.textContent = w ? t['f.ok'] : t['f.blocked'];
      if (w) form.reset();
    });
  }

  /* Regions accordion + map sync */
  var regions = $$('#regions > li'), pins = $$('#pins .pin');
  function openRegion(id, scroll) {
    regions.forEach(function (li) {
      var on = li.getAttribute('data-r') === id;
      li.setAttribute('data-open', on);
      $('button', li).setAttribute('aria-expanded', on);
    });
    pins.forEach(function (p) { p.classList.toggle('on', p.getAttribute('data-r') === id); });
    if (scroll) { var li = regions.filter(function (l) { return l.getAttribute('data-r') === id; })[0]; if (li) li.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }); }
  }
  regions.forEach(function (li) {
    $('button', li).addEventListener('click', function () {
      var id = li.getAttribute('data-r');
      openRegion(li.getAttribute('data-open') === 'true' ? null : id);
    });
  });
  pins.forEach(function (p) { p.addEventListener('click', function () { openRegion(p.getAttribute('data-r'), true); }); });

  /* Copy to clipboard */
  var toast = $('#toast'), tt;
  function say(m) { toast.textContent = m; toast.classList.add('show'); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove('show'); }, 2200); }
  $$('.copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-copy'), orig = b.textContent;
      function ok() { b.classList.add('done'); b.textContent = t['ct.copied']; say(t['t.copied']); setTimeout(function () { b.classList.remove('done'); b.textContent = orig; }, 1800); }
      function fail() { say(t['t.copy_fail']); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(ok, fail);
      else { try { var ta = document.createElement('textarea'); ta.value = v; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta); ok(); } catch (e) { fail(); } }
    });
  });

  /* Gallery + lightbox. Entries in js/gallery-data.js carry per-language captions/alt text. */
  var L = UI.lang || 'en';
  function pick(v) { return v && typeof v === 'object' ? (v[L] || v.en || '') : (v || ''); }
  function src(p) { return /^(https?:)?\/\//.test(p) ? p : (UI.root || '') + p; }
  var items = (window.GALLERY || []).slice(), shown = items, idx = 0, lastFocus = null;
  var grid = $('#grid'), filters = $('#filters');
  function renderGrid() {
    grid.innerHTML = '';
    shown.forEach(function (it, i) {
      var f = document.createElement('figure'), b = document.createElement('button'), im = document.createElement('img');
      var cap = pick(it.caption);
      b.type = 'button'; b.setAttribute('aria-label', t['a11y.view_larger'] + ': ' + (cap || pick(it.alt)));
      im.src = src(it.thumb || it.src); im.alt = pick(it.alt); im.loading = 'lazy'; im.decoding = 'async';
      b.appendChild(im); f.appendChild(b);
      if (cap) { var c = document.createElement('figcaption'); c.textContent = cap; f.appendChild(c); }
      b.addEventListener('click', function () { openLb(i); });
      grid.appendChild(f);
    });
  }
  if (items.length && grid) {
    $('#gallery').hidden = false; $$('[data-gallery]').forEach(function (n) { n.hidden = false; });
    var cats = [''];
    items.forEach(function (it) { if (it.category && cats.indexOf(it.category) < 0) cats.push(it.category); });
    if (cats.length > 2) {
      filters.hidden = false;
      cats.forEach(function (c, i) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = c ? (UI.cats[c] || c) : t['gal.all']; b.setAttribute('aria-pressed', i === 0);
        b.addEventListener('click', function () {
          $$('button', filters).forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
          shown = c === '' ? items : items.filter(function (it) { return it.category === c; });
          renderGrid();
        });
        filters.appendChild(b);
      });
    }
    renderGrid();
  }
  var lb = $('#lb'), lbImg = $('#lb-img'), lbCap = $('#lb-cap');
  function paint() { var it = shown[idx]; lbImg.src = src(it.src); lbImg.alt = pick(it.alt); lbCap.textContent = pick(it.caption); }
  function openLb(i) { idx = i; lastFocus = document.activeElement; paint(); lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden'; $('#lb-x').focus(); }
  function closeLb() { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; if (lastFocus) lastFocus.focus(); }
  function step(d) { idx = (idx + d + shown.length) % shown.length; paint(); }
  $('#lb-x').addEventListener('click', closeLb);
  $('#lb-p').addEventListener('click', function () { step(-1); });
  $('#lb-n').addEventListener('click', function () { step(1); });
  lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    var rtl = UI.rtl ? -1 : 1;
    if (e.key === 'Escape') closeLb();
    else if (e.key === 'ArrowLeft') step(-1 * rtl);
    else if (e.key === 'ArrowRight') step(1 * rtl);
    else if (e.key === 'Tab') {
      var f = $$('button', lb), first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  var sx = null;
  lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) step((dx < 0 ? 1 : -1) * (UI.rtl ? -1 : 1)); sx = null; });
})();
