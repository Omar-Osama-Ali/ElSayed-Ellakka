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

  /* Back-to-top */
  var top = $('#top'), ticking = false;
  function onScroll() {
    top.classList.toggle('show', scrollY > 900);
    ticking = false;
  }
  addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();
  top.addEventListener('click', function () { scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });

  /* Hide the floating WhatsApp button while the hero's own WhatsApp CTA is on screen, so it never covers content */
  var floatBtn = $('.wa-float'), heroCta = $('.cta-row');
  if (floatBtn && heroCta && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { floatBtn.classList.toggle('away', es[0].isIntersecting); }, { threshold: 0.6 }).observe(heroCta);
  }

  /* Active nav (scroll-spy) */
  var links = $$('#menu a'), map = {};
  links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
  var alias = { who: 'about' };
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

  $$('[data-open-svc]').forEach(function (a) {
    a.addEventListener('click', function () {
      var t = document.getElementById(a.getAttribute('data-open-svc'));
      if (!t) return; var item = t.parentElement;
      item.setAttribute('data-open', 'true'); $('button', item).setAttribute('aria-expanded', 'true');
    });
  });

  /* Inquiry form: validates, then opens WhatsApp with the composed message (no server, nothing stored) */
  var form = $('#inq');
  if (form) {
    var fields = { name: ['#f-name', '#e-name', 'Please enter your full name.'], email: ['#f-mail', '#e-mail', 'Please enter a valid business email.'], type: ['#f-type', '#e-type', 'Please choose an inquiry type.'], msg: ['#f-msg', '#e-msg', 'Please write a short message.'] };
    function check() {
      var ok = true, first = null;
      Object.keys(fields).forEach(function (k) {
        var el = $(fields[k][0]), er = $(fields[k][1]), v = el.value.trim(), bad = !v || (k === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v));
        el.setAttribute('aria-invalid', bad); el.setAttribute('aria-describedby', fields[k][1].slice(1));
        er.textContent = bad ? fields[k][2] : '';
        if (bad) { ok = false; if (!first) first = el; }
      });
      if (first) first.focus();
      return ok;
    }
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
      var url = 'https://wa.me/201001465703?text=' + encodeURIComponent(lines.join('\n'));
      var w = window.open(url, '_blank', 'noopener');
      out.textContent = w ? 'WhatsApp opened with your inquiry. Press send there to deliver it.' : 'Your browser blocked the new tab. Use the WhatsApp button above instead.';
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
  var grid = $('#grid'), filters = $('#filters');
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
    $('#gallery').hidden = false; $$('[data-gallery]').forEach(function (n) { n.hidden = false; });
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
