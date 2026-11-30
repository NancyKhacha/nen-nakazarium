/* Наказариум · поведение страницы: проявление гравюр, виньетки, снег, запись, плеер, задачник, отправка в чат */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  /* шапка: тонкая линия после начала прокрутки */
  var top = $('.top');
  function onScroll() { if (top) top.classList.toggle('is-scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* снег: в гравюре и в виньетке с шапкой */
  $$('.snow').forEach(function (box) {
    var spotSnow = box.classList.contains('snow--spot');
    var n = spotSnow ? 9 : 26, html = '';
    for (var i = 0; i < n; i++) {
      var s = (spotSnow ? 3 : 3) + Math.random() * (spotSnow ? 3 : 5);
      html += '<i style="left:' + (Math.random() * 100).toFixed(1) + '%;--s:' + s.toFixed(1) + 'px;--d:' + (7 + Math.random() * 8).toFixed(1) +
        's;--dl:-' + (Math.random() * 12).toFixed(1) + 's;--dx:' + (Math.random() * 40 - 20).toFixed(0) + 'px;--fallh:' + (spotSnow ? 260 : 900) + 'px"></i>';
    }
    box.innerHTML = html;
  });

  /* проявление гравюр, цифр и виньеток */
  var targets = $$('.eng, .spot, .fact');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    targets.forEach(function (t) { io.observe(t); });
  } else targets.forEach(function (t) { t.classList.add('is-in'); });

  /* живые детали гравюр двигаются, только пока гравюра на экране */
  var engs = $$('.eng');
  if ('IntersectionObserver' in window) {
    var on = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.target.classList.toggle('is-on', e.isIntersecting); });
    }, { rootMargin: '80px 0px' });
    engs.forEach(function (t) { if (t.querySelector('.al, .fr')) on.observe(t); });
  } else engs.forEach(function (t) { t.classList.add('is-on'); });

  /* главная: плавающая строка прячется, пока на экране запись к психологу;
     логотип в шапке появляется, когда название на обложке ушло вверх */
  var fbar = $('[data-fbar]'), book = $('#zapis'), cov = $('.cover__title');
  if ('IntersectionObserver' in window) {
    if (fbar && book) new IntersectionObserver(function (es) {
      es.forEach(function (e) { fbar.classList.toggle('is-hidden', e.isIntersecting); });
    }, { rootMargin: '-120px 0px -30% 0px' }).observe(book);
    if (cov && top) new IntersectionObserver(function (es) {
      es.forEach(function (e) { top.classList.toggle('is-past', !e.isIntersecting && e.boundingClientRect.top < 0); });
    }, { rootMargin: '-100px 0px 0px 0px' }).observe(cov);
  } else if (top) top.classList.add('is-past');

  /* запись к психологу: даты от завтрашнего дня, выбор времени */
  var MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'];
  var SHORT = ['янв', 'февр', 'марта', 'апр', 'мая', 'июня', 'июля', 'авг', 'сент', 'окт', 'нояб', 'дек'];
  var DOW = ['вс', 'пн', 'вт', 'ср', 'чт', 'пт', 'сб'];
  $$('[data-book]').forEach(function (w) {
    var dates = $('[data-dates]', w), times = $('[data-times]', w), sel = $('[data-sel]', w);
    var d0 = new Date(); d0.setHours(12, 0, 0, 0);
    var cells = $$('.cell', dates);
    cells.forEach(function (c, i) {
      var d = new Date(d0.getTime() + (i + 1) * 864e5);
      c.dataset.day = d.getDate() + ' ' + MONTHS[d.getMonth()];
      c.innerHTML = '<b>' + d.getDate() + ' ' + SHORT[d.getMonth()] + '</b><small>' + DOW[d.getDay()] + '</small>';
    });
    function pick(group, cell) {
      $$('.cell', group).forEach(function (c) { var on = c === cell; c.classList.toggle('is-on', on); c.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      var d = $('.cell.is-on', dates), t = $('.cell.is-on', times);
      if (d && t && sel) sel.textContent = d.dataset.day + ', ' + t.dataset.time;
    }
    [dates, times].forEach(function (g) {
      g.addEventListener('click', function (e) { var c = e.target.closest('.cell'); if (c) pick(g, c); });
    });
    pick(dates, $('.cell.is-on', dates) || cells[0]);
  });

  /* отправить шпаргалку в чат */
  $$('[data-share-box]').forEach(function (box) {
    if (navigator.share) box.classList.add('can-share');
    var b = $('[data-share]', box);
    if (b) b.addEventListener('click', function () {
      var text = $('[data-share-text]', box).textContent.replace(/́/g, '');
      navigator.share({ text: text }).catch(function () {});
    });
  });

  /* задачник */
  $$('[data-quiz]').forEach(function (q) {
    q.addEventListener('click', function (e) {
      var o = e.target.closest('.quiz__opt'); if (!o) return;
      var task = o.closest('.quiz__task'), right = task.dataset.right;
      $$('.quiz__opt', task).forEach(function (x) { x.classList.remove('is-right', 'is-wrong'); });
      o.classList.add(o.dataset.k === right ? 'is-right' : 'is-wrong');
      if (o.dataset.k !== right) { var r = $('.quiz__opt[data-k="' + right + '"]', task); if (r) r.classList.add('is-right'); }
    });
    var btn = $('[data-answers]', q), ans = $('[data-ans]', q);
    if (btn && ans) btn.addEventListener('click', function () {
      ans.hidden = !ans.hidden; btn.textContent = ans.hidden ? 'Показать ответы' : 'Скрыть ответы';
    });
  });

  /* плеер с волной */
  var pl = $('[data-player]');
  if (pl) {
    var audio = $('audio', pl), cv = $('[data-wave]', pl), cur = $('[data-cur]', pl), sp = $('[data-speed]', pl);
    var peaks = pl.dataset.peaks.split(',').map(Number), dur = parseFloat(pl.dataset.dur) || 0, key = 'nkz-pos-' + pl.dataset.key;
    var speeds = [1, 1.25, 1.5, 2], si = 0;
    var css = getComputedStyle(document.documentElement);
    var colPlayed = css.getPropertyValue('--paper').trim() || '#F8EDD7', colRest = css.getPropertyValue('--ink-2').trim() || '#5D4E42';
    function fmt(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
    function draw() {
      var dpr = window.devicePixelRatio || 1, w = cv.clientWidth, h = cv.clientHeight;
      if (!w) return;
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
      var ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
      var n = Math.floor((w + 3) / 5), p = (audio.currentTime || 0) / (audio.duration || dur || 1);
      for (var i = 0; i < n; i++) {
        var a = Math.floor(i * peaks.length / n), b = Math.max(a + 1, Math.floor((i + 1) * peaks.length / n)), m = 0;
        for (var k = a; k < b; k++) m = Math.max(m, peaks[k]);
        var bh = Math.max(3, Math.round(h * m / 100)), x = i * 5, y = (h - bh) / 2;
        ctx.fillStyle = (i + .5) / n <= p ? colPlayed : colRest;
        if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x, y, 2, bh, 1); ctx.fill(); } else ctx.fillRect(x, y, 2, bh);
      }
      cv.setAttribute('aria-valuenow', Math.round(audio.currentTime || 0));
    }
    function seekTo(clientX) {
      var r = cv.getBoundingClientRect(), f = Math.min(1, Math.max(0, (clientX - r.left) / r.width));
      var go = function () { audio.currentTime = f * (audio.duration || dur); draw(); };
      if (audio.readyState < 1) { audio.preload = 'metadata'; audio.load(); audio.addEventListener('loadedmetadata', go, { once: true }); } else go();
    }
    var saved = parseFloat(store(key) || '0');
    if (saved > 5) { cur.textContent = fmt(saved); audio.addEventListener('loadedmetadata', function () { if (!audio.currentTime) audio.currentTime = saved; draw(); }, { once: true }); }
    function toggle() {
      if (audio.paused) { if (audio.readyState < 1) audio.preload = 'auto'; audio.play().catch(function () {}); } else audio.pause();
    }
    $('[data-play]', pl).addEventListener('click', toggle);
    $$('[data-listen]').forEach(function (b) { b.addEventListener('click', toggle); });
    audio.addEventListener('play', function () { pl.classList.add('is-playing'); $$('[data-listen]').forEach(function (b) { b.classList.add('is-on'); }); });
    audio.addEventListener('pause', function () { pl.classList.remove('is-playing'); $$('[data-listen]').forEach(function (b) { b.classList.remove('is-on'); }); store(key, String(audio.currentTime)); });
    var last = 0;
    audio.addEventListener('timeupdate', function () {
      cur.textContent = fmt(audio.currentTime); draw();
      if (Math.abs(audio.currentTime - last) > 5) { last = audio.currentTime; store(key, String(last)); }
    });
    sp.addEventListener('click', function () { si = (si + 1) % speeds.length; audio.playbackRate = speeds[si]; sp.textContent = String(speeds[si]).replace('.', ',') + '×'; });
    var dragging = false;
    cv.addEventListener('pointerdown', function (e) { dragging = true; cv.setPointerCapture(e.pointerId); seekTo(e.clientX); });
    cv.addEventListener('pointermove', function (e) { if (dragging) seekTo(e.clientX); });
    cv.addEventListener('pointerup', function () { dragging = false; });
    cv.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { audio.currentTime = Math.max(0, (audio.currentTime || 0) + (e.key === 'ArrowRight' ? 10 : -10)); draw(); e.preventDefault(); }
      if (e.key === ' ' || e.key === 'Enter') { toggle(); e.preventDefault(); }
    });
    window.addEventListener('resize', draw);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
    draw();
    if ('mediaSession' in navigator) {
      navigator.mediaSession.metadata = new MediaMetadata({ title: document.title.split(' · ')[0], artist: 'Наказариум · НЭН × «Балансити»' });
    }
  }
})();
