/* 기술 ↔ 경험 관계도, 쇼릴 재생 제어 */
(function () {
  'use strict';

  /* ---------- 관계도 ---------- */
  var dataEl = document.getElementById('graph-data');
  var nm = document.getElementById('nm');
  if (dataEl && nm) {
    var data = JSON.parse(dataEl.textContent);
    var skillsEl = document.getElementById('nm-skills');
    var expsEl = document.getElementById('nm-exps');
    var svg = document.getElementById('nm-svg');
    var NS = 'http://www.w3.org/2000/svg';
    var sRows = [], eRows = {}, paths = [], selected = null;

    data.skills.forEach(function (s, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = s.name;
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () { select(selected === i ? null : i); });
      b.addEventListener('mouseenter', function () { if (selected === null) preview(i); });
      b.addEventListener('mouseleave', function () { if (selected === null) preview(null); });
      skillsEl.appendChild(b);
      sRows.push(b);
    });
    data.experiences.forEach(function (e) {
      var a = document.createElement('a');
      a.className = 'nm-row';
      a.href = '#' + e.id;
      a.innerHTML = '<span class="nm-n"></span><span class="nm-s"></span>';
      a.firstChild.textContent = e.name;
      a.lastChild.textContent = e.sub;
      expsEl.appendChild(a);
      eRows[e.id] = a;
    });

    function mark(i) {
      var uses = i === null ? [] : data.skills[i].uses;
      nm.classList.toggle('has-sel', i !== null);
      sRows.forEach(function (b, k) {
        var on = k === i;
        b.classList.toggle('on', on);
        b.classList.toggle('dim', i !== null && !on);
      });
      data.experiences.forEach(function (e) {
        var on = uses.indexOf(e.id) > -1;
        eRows[e.id].classList.toggle('on', on);
        eRows[e.id].classList.toggle('dim', i !== null && !on);
      });
      paths.forEach(function (p) { p.el.classList.toggle('on', i !== null && p.s === i); });
    }
    function preview(i) { mark(i); }
    function select(i) {
      selected = i;
      sRows.forEach(function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
      mark(i);
    }

    function draw() {
      svg.innerHTML = '';
      paths = [];
      if (getComputedStyle(svg).display === 'none') return;
      var box = nm.getBoundingClientRect();
      svg.setAttribute('viewBox', '0 0 ' + box.width + ' ' + box.height);
      var sB = skillsEl.getBoundingClientRect(), eB = expsEl.getBoundingClientRect();
      var x1 = sRows[0].getBoundingClientRect().right - box.left;
      var x2 = eRows[data.experiences[0].id].getBoundingClientRect().left - box.left;
      var mid = (x2 - x1) / 2;
      var dots = '';
      data.skills.forEach(function (s, i) {
        var r = sRows[i].getBoundingClientRect();
        var y1 = r.top + r.height / 2 - box.top;
        dots += '<circle class="nm-dot" cx="' + x1 + '" cy="' + y1 + '" r="3.5"/>';
        s.uses.forEach(function (u) {
          var er = eRows[u].getBoundingClientRect();
          var y2 = er.top + er.height / 2 - box.top;
          var p = document.createElementNS(NS, 'path');
          p.setAttribute('class', 'nm-path');
          p.setAttribute('d', 'M' + x1 + ',' + y1 + ' C' + (x1 + mid) + ',' + y1 + ' ' + (x2 - mid) + ',' + y2 + ' ' + x2 + ',' + y2);
          svg.appendChild(p);
          paths.push({ el: p, s: i });
        });
      });
      data.experiences.forEach(function (e) {
        var er = eRows[e.id].getBoundingClientRect();
        dots += '<circle class="nm-dot" cx="' + x2 + '" cy="' + (er.top + er.height / 2 - box.top) + '" r="3.5"/>';
      });
      svg.insertAdjacentHTML('beforeend', dots);
      mark(selected);
    }
    draw();
    var t;
    window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(draw, 80); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  }

  /* ---------- 쇼릴 ---------- */
  var v = document.getElementById('reel-video');
  var btn = document.getElementById('reel-toggle');
  if (v && btn) {
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function label() { btn.textContent = v.paused ? '재생' : '일시 정지'; }
    btn.addEventListener('click', function () { v.paused ? v.play() : v.pause(); });
    v.addEventListener('play', label); v.addEventListener('pause', label);
    if (reduce) { v.pause(); label(); }
    else if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting && !v.dataset.manual) { v.play().catch(function () {}); }
          else if (!e.isIntersecting) { v.pause(); }
        });
      }, { threshold: 0.4 }).observe(v);
    }
    btn.addEventListener('click', function () { v.dataset.manual = '1'; });
  }
})();
