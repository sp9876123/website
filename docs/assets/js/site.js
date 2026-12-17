/* Loyartis site behaviour: menu, language memory, reveal effects, cookie consent + GA4, contact form. */
(function () {
  'use strict';
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ---------- language: remember the visitor's choice; first visit to the EN home follows the browser language */
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[data-lang]');
    if (!a) return;
    store.set('loyartis_lang', a.getAttribute('data-lang'));
    if (location.hash) { ev.preventDefault(); location.href = a.getAttribute('href') + location.hash; }
  });
  if (doc.lang === 'en' && document.body.classList.contains('page-index') && !store.get('loyartis_lang')) {
    var nav = (navigator.languages && navigator.languages[0]) || navigator.language || '';
    if (/^pl\b/i.test(nav)) { store.set('loyartis_lang', 'pl'); location.replace('pl/'); return; }
  }

  /* ---------- header: shadow / compact state after scrolling, mobile menu */
  var hdr = document.querySelector('[data-hdr]');
  var onScroll = function () { if (hdr) hdr.classList.toggle('is-scrolled', window.scrollY > 24); };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  var burger = document.querySelector('.burger');
  if (burger) {
    var setOpen = function (open) {
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      burger.querySelector('.sr').textContent = burger.getAttribute(open ? 'data-close' : 'data-open');
      document.body.classList.toggle('nav-open', open);
    };
    burger.addEventListener('click', function () { setOpen(burger.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') setOpen(false); });
    document.querySelectorAll('#site-nav a').forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });
    window.matchMedia('(min-width: 1100px)').addEventListener('change', function () { setOpen(false); });
  }

  /* ---------- reveal on scroll */
  document.querySelectorAll('.sec__head, .cta, .phero .wrap, .quote, .sec--intro .lead').forEach(function (el) { el.classList.add('reveal'); });
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  /* ---------- photos: wipe-in + tone shift on scroll, parallax on large images */
  var photos = document.querySelectorAll('.strip__img, .work__fig, .toolkit__fig, .phero__fig, .case__fig');
  photos.forEach(function (el) { el.classList.add('ph'); });
  if ('IntersectionObserver' in window && !reduce) {
    var po = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('ph-in'); po.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.15 });
    photos.forEach(function (el) { po.observe(el); });
    var par = document.querySelectorAll('.hero__img, .phero__img, .case__img');
    var parallax = function () {
      var vh = window.innerHeight;
      par.forEach(function (img) {
        var r = img.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        img.style.translate = '0 ' + ((r.top + r.height / 2 - vh / 2) * -0.06).toFixed(1) + 'px';
      });
    };
    window.addEventListener('scroll', parallax, { passive: true });
    parallax();
  } else {
    photos.forEach(function (el) { el.classList.add('ph-in'); });
  }

  /* ---------- "lit" paragraphs: words brighten as the paragraph scrolls through the viewport (used by variant C) */
  if (doc.classList.contains('v-c') && !reduce) {
    var lits = [];
    document.querySelectorAll('[data-lit]').forEach(function (p) {
      var words = p.textContent.trim().split(/\s+/);
      p.setAttribute('aria-label', p.textContent.trim());
      p.innerHTML = words.map(function (w) { return '<span class="w" aria-hidden="true">' + w.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span>'; }).join(' ');
      lits.push({ el: p, words: p.querySelectorAll('.w') });
    });
    var paint = function () {
      var vh = window.innerHeight;
      lits.forEach(function (l) {
        var r = l.el.getBoundingClientRect();
        var progress = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
        var n = Math.round(progress * l.words.length);
        l.words.forEach(function (w, i) { w.classList.toggle('on', i < n); });
      });
    };
    window.addEventListener('scroll', paint, { passive: true });
    window.addEventListener('resize', paint);
    paint();
  }

  /* ---------- cookie consent + Google Analytics 4 (Consent Mode v2, GA loads only after opt-in) */
  var GA_ID = doc.getAttribute('data-ga') || '';
  var CONSENT_KEY = 'loyartis_consent';
  var CONSENT_VERSION = 1;
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });

  var gaLoaded = false;
  function loadGA() {
    if (!GA_ID || gaLoaded) return;
    gaLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GA_ID);
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_ID); // GA4 never stores full IP addresses, no extra flag needed
  }
  function readConsent() {
    try { var c = JSON.parse(store.get(CONSENT_KEY) || 'null'); return c && c.v === CONSENT_VERSION ? c : null; } catch (e) { return null; }
  }
  function applyConsent(c) {
    gtag('consent', 'update', { analytics_storage: c.analytics ? 'granted' : 'denied' });
    if (c.analytics) loadGA();
    else if (gaLoaded) {
      // consent withdrawn: remove GA cookies for this site
      document.cookie.split(';').forEach(function (ck) {
        var name = ck.split('=')[0].trim();
        if (/^_ga/.test(name)) {
          var host = location.hostname.split('.');
          for (var i = 0; i < host.length; i++) {
            document.cookie = name + '=; Max-Age=0; path=/; domain=.' + host.slice(i).join('.');
          }
          document.cookie = name + '=; Max-Age=0; path=/';
        }
      });
    }
  }
  function saveConsent(analytics) {
    var c = { v: CONSENT_VERSION, analytics: !!analytics, date: new Date().toISOString() };
    store.set(CONSENT_KEY, JSON.stringify(c));
    applyConsent(c);
    hideBanner();
  }

  var cc = document.getElementById('cc');
  var prefs = document.getElementById('cc-prefs');
  var box = document.getElementById('cc-analytics');
  function btnOf(name) { return cc.querySelector('[data-cc="' + name + '"]'); }
  function showBanner(withSettings) {
    if (!cc) return;
    var c = readConsent();
    box.checked = !!(c && c.analytics);
    prefs.hidden = !withSettings;
    btnOf('settings').hidden = !!withSettings;
    btnOf('save').hidden = !withSettings;
    cc.hidden = false;
    setTimeout(function () { cc.classList.add('cc--in'); }, 30);
  }
  function hideBanner() { if (cc) { cc.classList.remove('cc--in'); cc.hidden = true; } }

  if (cc) {
    cc.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-cc]');
      if (!b) return;
      var a = b.getAttribute('data-cc');
      if (a === 'accept') saveConsent(true);
      else if (a === 'reject') saveConsent(false);
      else if (a === 'save') saveConsent(box.checked);
      else if (a === 'settings') showBanner(true);
    });
    document.querySelectorAll('[data-cc-open]').forEach(function (b) {
      b.addEventListener('click', function () { showBanner(true); });
    });
    var existing = readConsent();
    if (existing) applyConsent(existing); else showBanner(false);
  }

  /* ---------- contact form: validates, then opens the visitor's mail app with the message (no backend needed) */
  var form = document.getElementById('contact-form');
  if (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var ok = true;
      form.querySelectorAll('[required]').forEach(function (f) {
        var bad = !f.value.trim() || (f.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value.trim()));
        f.setAttribute('aria-invalid', bad ? 'true' : 'false');
        if (bad && ok) { f.focus(); ok = false; }
      });
      if (!ok) return;
      var d = new FormData(form);
      var labels = {};
      form.querySelectorAll('label.field').forEach(function (l) {
        var input = l.querySelector('input,select,textarea');
        labels[input.name] = l.querySelector('span').textContent.replace('*', '').trim();
      });
      var body = ['name', 'company', 'email', 'phone', 'topic'].map(function (k) {
        return labels[k] + ': ' + (d.get(k) || '-');
      }).join('\n') + '\n\n' + d.get('message');
      var subject = form.getAttribute('data-subject') + (d.get('topic') ? ' – ' + d.get('topic') : '');
      location.href = 'mailto:' + form.getAttribute('data-to') + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
      form.querySelector('.form__thanks').hidden = false;
    });
  }
})();
