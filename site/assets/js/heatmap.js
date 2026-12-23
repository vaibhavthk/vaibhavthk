/* ==========================================================================
   heatmap.js — evidence locker canvas
   Draws the real contribution calendar (site/data/contributions.json) as a
   52-week blood-scale grid with hover tooltips and computed stats.
   ========================================================================== */
(function () {
  "use strict";

  var canvas = document.getElementById("heatmap");
  var tip = document.getElementById("hm-tip");
  var tipCount = document.getElementById("hm-tip-count");
  var tipDate = document.getElementById("hm-tip-date");
  var statsBox = document.getElementById("hm-stats");
  var srcEl = document.getElementById("hm-src");
  if (!canvas) return;

  var HEAT = ["#0b1016", "#3a0e1b", "#6e1530", "#a81e38", "#ff4d5e"];
  var COLS = 52, ROWS = 7;
  var state = { days: [], total: 0, active: 0, best: 0, busiest: null, span: null };

  fetch("data/contributions.json")
    .then(function (r) { return r.json(); })
    .then(function (data) { init(data); })
    .catch(function () { init(null); });

  function computeStats(days) {
    var total = 0, active = 0, best = 0, cur = 0;
    var busiest = days[0] || null;
    for (var i = 0; i < days.length; i++) {
      var d = days[i];
      total += d.count;
      if (d.count > 0) { active++; cur++; if (cur > best) best = cur; }
      else cur = 0;
      if (busiest && d.count > busiest.count) busiest = d;
    }
    return { total: total, active: active, best: best, busiest: busiest };
  }

  function fallbackDays() {
    // deterministic placeholder so the panel is never empty
    var days = [], d = new Date();
    d.setDate(d.getDate() - 364);
    for (var i = 0; i < 365; i++) {
      var iso = d.toISOString().slice(0, 10);
      var v = Math.sin(i * 0.21) + Math.sin(i * 0.055) + 1.4;
      var count = i % 7 === 6 || i % 7 === 0 ? 0 : Math.round(v * (i % 11 === 0 ? 2.4 : 0.6));
      days.push({ date: iso, count: count, level: count === 0 ? 0 : Math.min(4, 1 + Math.floor(count / 4)) });
      d.setDate(d.getDate() + 1);
    }
    return days;
  }

  function init(data) {
    var days, src;
    if (data && data.days && data.days.length > 300) {
      days = data.days;
      src = (data.source || "GITHUB").toUpperCase();
    } else {
      days = fallbackDays();
      src = "SNAPSHOT PENDING";
    }
    var s = computeStats(days);
    state.days = days;
    state.total = s.total; state.active = s.active;
    state.best = s.best; state.busiest = s.busiest;
    state.span = [days[0].date, days[days.length - 1].date];
    if (srcEl) srcEl.textContent = src + " · " + state.span[0] + " → " + state.span[1];

    draw();
    window.addEventListener("resize", draw);

    var bd = state.busiest ? new Date(state.busiest.date) : null;
    statsBox.innerHTML =
      cell("TOTAL COMMITS", String(state.total), false) +
      cell("ACTIVE DAYS", state.active + " / " + days.length, false) +
      cell("LONGEST STREAK", state.best + " DAYS", false) +
      cell("BUSIEST DAY", state.busiest ? state.busiest.count + " — " + bd.toLocaleString("en", { month: "short" }).toUpperCase() + " " + bd.getDate() : "—", true);
  }

  function cell(k, v, bl) {
    return '<div class="cell"><div class="k">' + k + '</div><div class="v' + (bl ? " bl" : "") + '">' + v + "</div></div>";
  }

  function metrics() {
    var w = canvas.clientWidth || 900;
    var step = w / (COLS + 2.2);            // ~1 col of breathing room each side
    var cellSize = Math.max(6, step * 0.78);
    var padX = step * 0.9;
    return { w: w, step: step, cell: cellSize, padX: padX, h: ROWS * step + step * 0.8 };
  }

  function draw() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var m = metrics();
    canvas.width = m.w * dpr;
    canvas.height = m.h * dpr;
    canvas.style.height = m.h + "px";
    var g = canvas.getContext("2d");
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, m.w, m.h);

    var days = state.days.slice(-COLS * ROWS);
    var pad = COLS * ROWS - days.length;
    for (var i = 0; i < COLS * ROWS; i++) {
      var day = i < pad ? null : days[i - pad];
      var col = Math.floor(i / ROWS), row = i % ROWS;
      var x = m.padX + col * m.step, y = m.step * 0.5 + row * m.step;
      var level = day ? (day.level || 0) : 0;
      g.fillStyle = HEAT[level] || HEAT[0];
      if (level >= 4) { g.shadowColor = "rgba(255,77,94,.5)"; g.shadowBlur = 5; }
      else g.shadowBlur = 0;
      roundRect(g, x, y, m.cell, m.cell, Math.max(1.5, m.cell * 0.2));
      g.fill();
    }
    g.shadowBlur = 0;
  }

  function roundRect(g, x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  /* ------------------------------------------------ hover tooltip */
  canvas.addEventListener("pointermove", function (ev) {
    var rect = canvas.getBoundingClientRect();
    var mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    var m = metrics();
    var col = Math.floor((mx - m.padX) / m.step), row = Math.floor((my - m.step * 0.5) / m.step);
    if (col < 0 || col >= COLS || row < 0 || row >= ROWS) { tip.classList.remove("show"); return; }
    var idx = col * ROWS + row - (COLS * ROWS - state.days.slice(-COLS * ROWS).length);
    var days = state.days.slice(-COLS * ROWS);
    var pad = COLS * ROWS - days.length;
    var i = col * ROWS + row - pad;
    if (i < 0 || i >= days.length) { tip.classList.remove("show"); return; }
    var d = days[i];
    var dd = new Date(d.date + "T00:00:00");
    tipCount.textContent = d.count + (d.count === 1 ? " commit" : " commits");
    tipDate.textContent = dd.toLocaleDateString("en", { weekday: "short", year: "numeric", month: "short", day: "numeric" }).toUpperCase();
    tip.style.left = (rect.left - canvas.parentElement.getBoundingClientRect().left + m.padX + col * m.step + m.cell / 2) + "px";
    tip.style.top = (canvas.offsetTop + m.step * 0.5 + row * m.step) + "px";
    tip.classList.add("show");
  });
  canvas.addEventListener("pointerleave", function () { tip.classList.remove("show"); });
})();
