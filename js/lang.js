/* Language detection, suggestion popup and switcher behaviour.
   Order of preference: 1) saved manual choice, 2) supported browser language, 3) English.
   A country-level hint is deliberately not used: a static site has no reliable, privacy-safe
   source for it, and a country is a poor proxy for language. No geolocation is requested.
   Nothing is ever switched automatically except an explicit, saved choice (see the head script
   on the English page); a detected language only produces a dismissible suggestion. */
(function () {
  'use strict';
  var KEY = 'ee-lang', SUP = ['en', 'ar', 'zh', 'ko', 'fr', 'ur'];
  var html = document.documentElement, cur = html.getAttribute('data-lang') || 'en';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  /* First supported language in the browser's ordered preference list.
     Traditional Chinese (zh-TW/HK/MO/Hant) is not offered, so it is not matched. */
  function detect() {
    var list = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || ''];
    for (var i = 0; i < list.length; i++) {
      var tag = String(list[i]).toLowerCase(), base = tag.split('-')[0];
      if (base === 'zh' && /hant|-tw|-hk|-mo/.test(tag)) continue;
      if (SUP.indexOf(base) > -1) return base;
    }
    return null;
  }

  /* Keep the visitor's place: the hash in the URL, else the section currently highlighted in the nav */
  function sectionHash() {
    if (location.hash) return location.hash;
    var a = $('#menu > li > a[aria-current="true"]');
    var h = a ? a.getAttribute('href') : '';
    return h && h !== '#home' ? h : '';
  }

  /* ---- Switcher ---- */
  var det = $('#lang');
  if (det) {
    var sum = $('summary', det), list = $$('a', $('.lang-list', det));
    list.forEach(function (a) {
      a.addEventListener('click', function () {
        set(a.getAttribute('data-lang'));
        a.setAttribute('href', a.getAttribute('href').split('#')[0] + sectionHash());
      });
    });
    var close = function (focus) { if (det.open) { det.open = false; if (focus) sum.focus(); } };
    document.addEventListener('click', function (e) { if (!det.contains(e.target)) close(false); });
    det.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(true); return; }
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      e.preventDefault();
      if (!det.open) { det.open = true; }
      var i = list.indexOf(document.activeElement);
      i = e.key === 'ArrowDown' ? (i + 1) % list.length : (i <= 0 ? list.length - 1 : i - 1);
      list[i].focus();
    });
    det.addEventListener('focusout', function (e) { if (e.relatedTarget && !det.contains(e.relatedTarget)) close(false); });
    var menu = $('#menu');
    if (menu) $$('.menu > li > a', menu).forEach(function (a) { a.addEventListener('click', function () { close(false); }); });
  }

  /* ---- Suggestion popup: first visit, English page, supported non-English language detected ---- */
  if (cur !== 'en' || get()) return;
  var want = detect(), dataEl = $('#lang-data');
  if (!want || want === 'en' || !dataEl) return;
  var D; try { D = JSON.parse(dataEl.textContent)[want]; } catch (e) { return; }
  if (!D) return;

  setTimeout(function () {
    if (get()) return;
    var box = document.createElement('div');
    box.className = 'lp'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-labelledby', 'lp-msg');
    box.setAttribute('lang', D.html); box.setAttribute('dir', D.dir);

    var msg = document.createElement('p'); msg.className = 'lp-msg'; msg.id = 'lp-msg'; msg.textContent = D.msg;
    var row = document.createElement('div'); row.className = 'lp-row';
    var yes = document.createElement('a'); yes.className = 'btn btn-wa'; yes.textContent = D.btn;
    yes.href = D.url + sectionHash(); yes.setAttribute('aria-label', D.aria); yes.setAttribute('hreflang', want);
    var no = document.createElement('button'); no.type = 'button'; no.className = 'btn btn-ghost'; no.textContent = D.cont;
    no.setAttribute('lang', 'en'); no.setAttribute('dir', 'ltr');
    var x = document.createElement('button'); x.type = 'button'; x.className = 'icon-btn lp-x'; x.setAttribute('aria-label', D.close);
    x.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
    row.appendChild(yes); row.appendChild(no); box.appendChild(msg); box.appendChild(row); box.appendChild(x);
    document.body.appendChild(box);
    html.classList.add('popup-open');
    var prev = document.activeElement;

    function dismiss() {              /* keep English and remember the decision */
      set('en'); html.classList.remove('popup-open'); box.remove();
      if (prev && prev.focus) prev.focus();
      document.removeEventListener('keydown', onKey);
    }
    function onKey(e) { if (e.key === 'Escape') dismiss(); }
    yes.addEventListener('click', function () { set(want); });
    no.addEventListener('click', dismiss); x.addEventListener('click', dismiss);
    document.addEventListener('keydown', onKey);
    try { yes.focus({ preventScroll: true }); } catch (e) { yes.focus(); }
  }, 900);
})();
