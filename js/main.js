(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* WhatsApp links: correctly encoded prefilled message */
  var MSG = 'Hello Major General Elsayed Ellakka, I visited your professional website and would like to discuss a potential business or consulting opportunity.';
  var WA = 'https://wa.me/201001465703?text=' + encodeURIComponent(MSG);
  $$('[data-wa]').forEach(function (a) { a.href = WA; });

  $('#year').textContent = new Date().getFullYear();

  /* Portrait fallback if the file is missing */
  var img = $('.portrait img');
  if (img) img.addEventListener('error', function () { img.classList.add('failed'); });

  /* Theme */
  $('#theme').addEventListener('click', function () {
    var cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', cur);
    try { localStorage.setItem('theme', cur); } catch (e) {}
  });

  /* Mobile menu */
  var burger = $('#burger'), menu = $('#menu');
  function setMenu(open) {
    menu.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }
  burger.addEventListener('click', function () { setMenu(!menu.classList.contains('open')); });
  $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('open')) { setMenu(false); burger.focus(); } });

  /* Scroll progress, back-to-top */
  var bar = $('#progress'), top = $('#top'), ticking = false;
  function onScroll() {
    var h = document.documentElement.scrollHeight - innerHeight;
    bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(scrollY / h, 1) : 0) + ')';
    top.classList.toggle('show', scrollY > 900);
    ticking = false;
  }
  addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();
  top.addEventListener('click', function () { scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });

  /* Active nav (scroll-spy) */
  var links = $$('#menu a'), map = {};
  links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
  var alias = { career: 'experience' };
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

  /* Accordions (experience) */
  $$('.exp-item > button').forEach(function (b) {
    b.addEventListener('click', function () {
      var item = b.parentElement, open = item.getAttribute('data-open') !== 'true';
      item.setAttribute('data-open', open); b.setAttribute('aria-expanded', open);
    });
  });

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
  function say(t) { toast.textContent = t; toast.classList.add('show'); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove('show'); }, 2200); }
  $$('.copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-copy'), orig = b.textContent;
      function ok() { b.classList.add('done'); b.textContent = 'Copied'; say('Copied to clipboard'); setTimeout(function () { b.classList.remove('done'); b.textContent = orig; }, 1800); }
      function fail() { say('Copy was blocked by the browser. Please select and copy manually.'); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(ok, fail);
      else { try { var t = document.createElement('textarea'); t.value = v; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0'; document.body.appendChild(t); t.select(); document.execCommand('copy'); document.body.removeChild(t); ok(); } catch (e) { fail(); } }
    });
  });

  /* Gallery + lightbox */
  var items = (window.GALLERY || []).slice(), shown = items, idx = 0, lastFocus = null;
  var grid = $('#grid'), empty = $('#empty'), filters = $('#filters');
  function renderGrid() {
    grid.innerHTML = '';
    shown.forEach(function (it, i) {
      var f = document.createElement('figure'), b = document.createElement('button'), im = document.createElement('img');
      b.type = 'button'; b.setAttribute('aria-label', 'View larger: ' + (it.caption || it.alt));
      im.src = it.thumb || it.src; im.alt = it.alt; im.loading = 'lazy'; im.decoding = 'async';
      b.appendChild(im); f.appendChild(b);
      if (it.caption) { var c = document.createElement('figcaption'); c.textContent = it.caption; f.appendChild(c); }
      b.addEventListener('click', function () { openLb(i); });
      grid.appendChild(f);
    });
  }
  if (items.length) {
    empty.hidden = true;
    var cats = ['All'];
    items.forEach(function (it) { if (it.category && cats.indexOf(it.category) < 0) cats.push(it.category); });
    if (cats.length > 2) {
      filters.hidden = false;
      cats.forEach(function (c, i) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = c; b.setAttribute('aria-pressed', i === 0);
        b.addEventListener('click', function () {
          $$('button', filters).forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
          shown = c === 'All' ? items : items.filter(function (it) { return it.category === c; });
          renderGrid();
        });
        filters.appendChild(b);
      });
    }
    renderGrid();
  }
  var lb = $('#lb'), lbImg = $('#lb-img'), lbCap = $('#lb-cap');
  function paint() { var it = shown[idx]; lbImg.src = it.src; lbImg.alt = it.alt; lbCap.textContent = it.caption || ''; }
  function openLb(i) { idx = i; lastFocus = document.activeElement; paint(); lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden'; $('#lb-x').focus(); }
  function closeLb() { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; if (lastFocus) lastFocus.focus(); }
  function step(d) { idx = (idx + d + shown.length) % shown.length; paint(); }
  $('#lb-x').addEventListener('click', closeLb);
  $('#lb-p').addEventListener('click', function () { step(-1); });
  $('#lb-n').addEventListener('click', function () { step(1); });
  lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') closeLb();
    else if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'ArrowRight') step(1);
    else if (e.key === 'Tab') {
      var f = $$('button', lb), first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  var sx = null;
  lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1); sx = null; });
})();
