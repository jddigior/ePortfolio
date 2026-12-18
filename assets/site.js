(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Navigation
  const toggle = $('.menu-toggle');
  const menu = $('#nav');
  function setMenu(open) {
    menu.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
  }
  toggle.addEventListener('click', () => setMenu(!menu.classList.contains('open')));
  document.addEventListener('click', e => { if (menu.classList.contains('open') && !toggle.contains(e.target)) setMenu(false); });
  document.addEventListener('focusin', e => {
    if (menu.classList.contains('open') && !menu.contains(e.target) && !toggle.contains(e.target)) setMenu(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('open')) {
      setMenu(false);
      toggle.focus();
    }
  });

  // Persist the gallery selection when going back from a case study.
  const filters = $$('.filters button');
  if (filters.length) {
    const projects = $$('[data-category]');
    function filterProjects(button) {
      filters.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
      let count = 0;
      projects.forEach(project => {
        project.hidden = button !== filters[0] && project.dataset.category !== button.textContent;
        if (!project.hidden) count++;
      });
      $('.filters [role=status]').textContent = count + (count === 1 ? ' project' : ' projects');
    }
    const url = new URL(location.href);
    const active = filters.find(b => b.textContent === url.searchParams.get('category'));
    if (active) filterProjects(active);
    filters.forEach(button => button.addEventListener('click', () => {
      filterProjects(button);
      if (button === filters[0]) url.searchParams.delete('category');
      else url.searchParams.set('category', button.textContent);
      history.replaceState(null, '', url);
    }));
  }

  // Only fetch test footage on demand.
  const demo = $('.demo');
  if (demo && demo.showModal) {
    const video = $('video', demo);
    const tests = $$('[data-video]', demo);
    function playTest(button) {
      tests.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
      $('p', demo).textContent = button.dataset.description;
      video.setAttribute('aria-label', button.dataset.description);
      video.src = 'assets/vid/' + button.dataset.video + '.mp4';
      video.play().catch(() => { /* Native controls allow manual playback. */ });
    }
    $('.watch').addEventListener('click', e => {
      e.preventDefault();
      demo.showModal();
      playTest(tests[0]);
    });
    tests.forEach(button => button.addEventListener('click', () => playTest(button)));
    $('.demo-head button').addEventListener('click', () => demo.close());
    demo.addEventListener('click', e => { if (e.target === demo) demo.close(); });
    demo.addEventListener('close', () => { video.pause(); video.removeAttribute('src'); video.load(); });
  }

  // Axon subsystem explorer
  var subs = $$('.sub');
  if (subs.length) {
    var pick = function (n, scroll) {
      subs.forEach(function (s) { s.classList.toggle('on', s.getAttribute('data-sub') === n); });
      $$('.tab').forEach(function (t) {
        const selected = t.dataset.sub === n;
        t.tabIndex = selected ? 0 : -1;
        t.setAttribute('aria-selected', String(selected));
      });
      $$('.spot').forEach(function (t) { t.classList.toggle('on', t.getAttribute('data-sub') === n); });
      if (scroll && window.innerWidth <= 930) { $('.ex-panels').scrollIntoView({ block: 'start' }); }
    };
    $$('.tab, .spot').forEach(function (b) {
      b.addEventListener('click', function () {
        var n = b.getAttribute('data-sub');
        pick(n, true);
        if (history.replaceState) history.replaceState(null, '', '#sub-' + n);
      });
    });
    $$('.tab').forEach(function (t, i, all) {
      t.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' || e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        e.preventDefault();
        var next = all[(i + d + all.length) % all.length];
        next.focus(); next.click();
      });
    });
    var m = location.hash.match(/^#sub-(\d)$/);
    pick(m && $('#sub-' + m[1]) ? m[1] : '1', false);
    if (m) { window.addEventListener('load', function () { $('#subsystems').scrollIntoView(); }); }
  }

  // Lightbox for figures
  var lb = $('.lightbox');
  var zooms = $$('a.zoom');
  if (lb && zooms.length && lb.showModal) {
    var lbImg = $('img', lb), lbCap = $('figcaption', lb), cur = 0;
    var open = function (i) {
      cur = (i + zooms.length) % zooms.length;
      var a = zooms[cur];
      lbImg.src = a.getAttribute('href');
      lbImg.alt = ($('img', a) || {}).alt || '';
      lbCap.textContent = (a.getAttribute('data-caption') || '').replace(' Click to enlarge.', '');
      if (!lb.open) lb.showModal();
    };
    zooms.forEach(function (a, i) {
      a.addEventListener('click', function (e) { e.preventDefault(); open(i); });
    });
    var single = zooms.length < 2;
    $('.lb-prev', lb).hidden = single; $('.lb-next', lb).hidden = single;
    $('.lb-prev', lb).addEventListener('click', function () { open(cur - 1); });
    $('.lb-next', lb).addEventListener('click', function () { open(cur + 1); });
    $('.lb-close', lb).addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.tagName === 'FIGURE') lb.close(); });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') open(cur + 1);
      if (e.key === 'ArrowLeft') open(cur - 1);
    });
    lb.addEventListener('close', function () { lbImg.removeAttribute('src'); });
  }

  // Looping clips: play while on screen, pause when off. Reduced motion gets controls instead.
  var clips = $$('video.loop');
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (clips.length) {
    if (still || !('IntersectionObserver' in window)) {
      clips.forEach(function (v) { v.controls = true; v.preload = 'metadata'; });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          var v = en.target;
          if (en.isIntersecting) { var p = v.play(); if (p && p.catch) p.catch(function () { v.controls = true; }); }
          else if (!v.paused) v.pause();
        });
      }, { rootMargin: '200px 0px' });
      clips.forEach(function (v) { io.observe(v); });
    }
  }
})();
