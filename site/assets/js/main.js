/* ==========================================================================
   main.js — preloader, nav, reveals, rail, chips, cursor, grain
   ========================================================================== */
(function () {
  "use strict";

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------ preloader */
  (function () {
    var pre = $("#pre"), fill = $("#pre-fill"), pct = $("#pre-pct");
    if (!pre) return;
    var done = false;
    function finish() {
      if (done) return;
      done = true;
      fill.style.right = "0%";
      pct.textContent = "100%";
      setTimeout(function () { pre.classList.add("done"); }, reduceMotion ? 0 : 240);
    }
    if (reduceMotion) { finish(); return; }
    var p = 0;
    var iv = setInterval(function () {
      p = Math.min(92, p + 8 + Math.random() * 14);
      fill.style.right = (100 - p) + "%";
      pct.textContent = Math.round(p) + "%";
    }, 90);
    window.addEventListener("load", function () {
      clearInterval(iv);
      finish();
    });
    setTimeout(finish, 2600); // never hold the page hostage
  })();

  /* ------------------------------------------------ grain */
  (function () {
    var g = $("#grain");
    if (!g) return;
    var c = document.createElement("canvas");
    c.width = c.height = 180;
    var ctx = c.getContext("2d");
    var img = ctx.createImageData(180, 180);
    for (var i = 0; i < img.data.length; i += 4) {
      var v = Math.random() * 255;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    g.style.backgroundImage = "url(" + c.toDataURL() + ")";
  })();

  /* ------------------------------------------------ nav: sticky + hide on scroll down */
  (function () {
    var nav = $("#nav");
    if (!nav) return;
    var lastY = window.scrollY;
    var onScroll = function () {
      var y = window.scrollY;
      nav.classList.toggle("stuck", y > 24);
      if (y > 400 && y > lastY + 6) nav.classList.add("hide");
      else if (y < lastY - 4 || y < 400) nav.classList.remove("hide");
      lastY = y;
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  })();

  /* ------------------------------------------------ mobile menu */
  (function () {
    var nav = $("#nav"), burger = $("#burger");
    if (!nav || !burger) return;
    burger.addEventListener("click", function () {
      var open = nav.classList.toggle("menu-open");
      burger.classList.toggle("active", open);
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      document.documentElement.classList.toggle("nav-open", open);
      document.body.classList.toggle("is-locked", open);
    });
    $$(".nav-link").forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("menu-open");
        burger.classList.remove("active");
        document.documentElement.classList.remove("nav-open");
        document.body.classList.remove("is-locked");
      });
    });
  })();

  /* ------------------------------------------------ smooth chapter scroll */
  function goTo(id) {
    var el = document.getElementById(id);
    if (!el) return;
    var y = el.getBoundingClientRect().top + window.scrollY;
    if (reduceMotion) window.scrollTo(0, y);
    else window.scrollTo({ top: y, behavior: "smooth" });
  }
  $$("[data-go]").forEach(function (b) {
    b.addEventListener("click", function () { goTo(b.getAttribute("data-go")); });
  });

  /* ------------------------------------------------ reveals */
  (function () {
    var els = $$("[data-rv]");
    if (!els.length) return;
    if (reduceMotion || !("IntersectionObserver" in window)) {
      els.forEach(function (el) { el.classList.add("rv-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("rv-in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
    els.forEach(function (el) { io.observe(el); });
  })();

  /* ------------------------------------------------ active chapter: nav + rail */
  (function () {
    var chapters = ["hero", "dossier", "record", "operations", "arsenal", "evidence", "contact"];
    var rail = $("#rail");
    var buttons = {};
    if (rail) {
      chapters.forEach(function (id) {
        if (id === "hero") return;
        var b = document.createElement("button");
        b.setAttribute("aria-label", id);
        b.innerHTML = "<i></i>";
        b.addEventListener("click", function () { goTo(id); });
        rail.appendChild(b);
        buttons[id] = b;
      });
    }
    var links = {};
    $$(".nav-link").forEach(function (a) { links[a.getAttribute("data-ch")] = a; });

    function update() {
      var mid = window.scrollY + window.innerHeight * 0.5;
      var active = "hero";
      chapters.forEach(function (id) {
        var el = document.getElementById(id);
        if (el && el.offsetTop <= mid) active = id;
      });
      chapters.forEach(function (id) {
        if (buttons[id]) buttons[id].classList.toggle("on", id === active);
        if (links[id]) links[id].classList.toggle("on", id === active);
      });
    }
    window.addEventListener("scroll", update, { passive: true });
    update();
  })();

  /* ------------------------------------------------ cursor dot */
  (function () {
    var dot = $("#curdot");
    if (!dot) return;
    if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    var raf = null, x = 0, y = 0;
    window.addEventListener("pointermove", function (ev) {
      x = ev.clientX; y = ev.clientY;
      dot.classList.add("live");
      if (!raf) raf = requestAnimationFrame(function () {
        dot.style.transform = "translate3d(" + x + "px," + y + "px,0)";
        raf = null;
      });
    }, { passive: true });
    $$("a, button, .slide, .op, .stat-cell").forEach(function (el) {
      el.addEventListener("pointerenter", function () { dot.classList.add("act"); });
      el.addEventListener("pointerleave", function () { dot.classList.remove("act"); });
    });
  })();
})();
