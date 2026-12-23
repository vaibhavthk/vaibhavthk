/* ==========================================================================
   scene.js — "Miami Slice" night bay
   A procedural Three.js world: blood moon over black water, Miami skyline
   silhouette with lit windows, stars, and one floating blood slide. The
   camera keyframes between chapters as the page scrolls; the pointer adds
   parallax. No external assets — every texture is generated on a canvas.
   ========================================================================== */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var canvas = document.getElementById("gl");
  if (!canvas || !window.THREE) return;

  var renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas: canvas, antialias: true, alpha: false, powerPreference: "high-performance",
    });
  } catch (e) {
    document.documentElement.classList.add("no-webgl");
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x05070a);
  scene.fog = new THREE.FogExp2(0x050a0e, 0.0135);

  var camera = new THREE.PerspectiveCamera(42, 1, 0.1, 500);

  /* ------------------------------------------------------------ helpers */
  function radialTexture(inner, outer, size) {
    var c = document.createElement("canvas");
    c.width = c.height = size || 256;
    var g = c.getContext("2d");
    var grad = g.createRadialGradient(c.width / 2, c.height / 2, 0, c.width / 2, c.height / 2, c.width / 2);
    grad.addColorStop(0, inner);
    grad.addColorStop(1, outer);
    g.fillStyle = grad;
    g.fillRect(0, 0, c.width, c.height);
    var t = new THREE.CanvasTexture(c);
    t.needsUpdate = true;
    return t;
  }

  /* ------------------------------------------------------------ lights */
  scene.add(new THREE.AmbientLight(0x1a2430, 0.65));
  var moonLight = new THREE.DirectionalLight(0xff5a5a, 0.55);
  moonLight.position.set(18, 14, -40);
  scene.add(moonLight);
  var cityGlow = new THREE.DirectionalLight(0x2a6f75, 0.28);
  cityGlow.position.set(-20, 8, 10);
  scene.add(cityGlow);
  var rim = new THREE.PointLight(0x1aa9a9, 0.5, 60);
  rim.position.set(-8, 4, 6);
  scene.add(rim);

  /* ------------------------------------------------------------ moon */
  var MOON_POS = new THREE.Vector3(18, 13.5, -72);
  var moon = new THREE.Mesh(
    new THREE.SphereGeometry(8.6, 48, 48),
    new THREE.MeshBasicMaterial({ color: 0xa81830 })
  );
  moon.position.copy(MOON_POS);
  scene.add(moon);

  // moon halo — additive sprite behind the disc
  var halo = new THREE.Sprite(new THREE.SpriteMaterial({
    map: radialTexture("rgba(196,30,58,.85)", "rgba(196,30,58,0)", 256),
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
  }));
  halo.scale.set(52, 52, 1);
  halo.position.copy(MOON_POS).add(new THREE.Vector3(0, 0, -2));
  scene.add(halo);

  // the dark bite out of the moon (a near-black disc overlapping it)
  var bite = new THREE.Mesh(
    new THREE.CircleGeometry(6.4, 40),
    new THREE.MeshBasicMaterial({ color: 0x05070a, transparent: true, opacity: 0.92 })
  );
  bite.position.set(MOON_POS.x - 6.6, MOON_POS.y + 3.4, MOON_POS.z + 8.7);
  scene.add(bite);

  /* ------------------------------------------------------------ water */
  var waterGeo = new THREE.PlaneGeometry(520, 520, 72, 72);
  waterGeo.rotateX(-Math.PI / 2);
  var baseY = waterGeo.attributes.position.array.slice();
  var water = new THREE.Mesh(waterGeo, new THREE.MeshStandardMaterial({
    color: 0x0a1219, roughness: 0.32, metalness: 0.22,
  }));
  scene.add(water);

  // moon path — additive gradient strip on the water under the moon
  var pathTex = radialTexture("rgba(200,40,60,.55)", "rgba(200,40,60,0)", 128);
  var moonPath = new THREE.Mesh(
    new THREE.PlaneGeometry(26, 150),
    new THREE.MeshBasicMaterial({
      map: pathTex, blending: THREE.AdditiveBlending,
      transparent: true, opacity: 0.5, depthWrite: false,
    })
  );
  moonPath.rotation.x = -Math.PI / 2;
  moonPath.rotation.z = Math.PI;
  moonPath.position.set(14, 0.06, -26);
  scene.add(moonPath);

  /* ------------------------------------------------------------ skyline */
  var skyline = new THREE.Group();
  var boxGeo = new THREE.BoxGeometry(1, 1, 1);
  var boxMat = new THREE.MeshStandardMaterial({ color: 0x0a0f15, roughness: 0.9 });
  var windowGeo = new THREE.PlaneGeometry(0.5, 0.32);
  var seed = 7;
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  for (var b = 0; b < 26; b++) {
    var x = -80 + b * 6.4 + (rnd() - 0.5) * 3;
    if (Math.abs(x - 18) < 10) continue;             // keep the moon lane clear
    var h = 3 + rnd() * 13;
    var w = 2.4 + rnd() * 2.4;
    var z = -88 - rnd() * 14;
    var m = new THREE.Mesh(boxGeo, boxMat);
    m.scale.set(w, h, w);
    m.position.set(x, h / 2, z);
    skyline.add(m);
    // lit windows — a few warm/teal quads on the camera face
    var nWin = Math.floor(rnd() * 4);
    for (var wI = 0; wI < nWin; wI++) {
      var warm = rnd() > 0.45;
      var win = new THREE.Mesh(windowGeo, new THREE.MeshBasicMaterial({
        color: warm ? 0xffb36b : 0x1aa9a9,
        transparent: true, opacity: warm ? 0.55 : 0.4,
      }));
      win.position.set(
        x + (rnd() - 0.5) * w * 0.8,
        0.8 + rnd() * (h - 1.4),
        z + w / 2 + 0.05
      );
      skyline.add(win);
    }
  }
  scene.add(skyline);

  /* ------------------------------------------------------------ stars */
  (function () {
    var n = 700, pos = new Float32Array(n * 3);
    for (var i = 0; i < n; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 400;
      pos[i * 3 + 1] = 20 + Math.random() * 160;
      pos[i * 3 + 2] = -80 - Math.random() * 200;
    }
    var g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({
      map: radialTexture("rgba(234,228,214,1)", "rgba(234,228,214,0)", 64),
      color: 0x9aa4ae, size: 0.7, transparent: true, opacity: 0.7,
      depthWrite: false, blending: THREE.AdditiveBlending,
    })));
  })();

  /* ------------------------------------------------------------ the blood slide */
  var slide = new THREE.Group();
  var glass = new THREE.Mesh(
    new THREE.BoxGeometry(3.6, 1.15, 0.06),
    new THREE.MeshStandardMaterial({
      color: 0xdde8e6, transparent: true, opacity: 0.16,
      roughness: 0.08, metalness: 0.1,
    })
  );
  slide.add(glass);
  [-1.62, 1.62].forEach(function (fx) {
    var railM = new THREE.Mesh(
      new THREE.BoxGeometry(0.22, 1.3, 0.1),
      new THREE.MeshStandardMaterial({ color: 0x2a3a46, roughness: 0.5 })
    );
    railM.position.set(fx, 0, 0);
    slide.add(railM);
  });
  var drop = new THREE.Mesh(
    new THREE.SphereGeometry(0.30, 24, 24),
    new THREE.MeshStandardMaterial({
      color: 0xc41e3a, emissive: 0x8e121f, emissiveIntensity: 1.1, roughness: 0.25,
    })
  );
  drop.position.set(0.9, -0.12, 0.08);
  slide.add(drop);
  var dropGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: radialTexture("rgba(255,59,78,.7)", "rgba(255,59,78,0)", 128),
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
  }));
  dropGlow.scale.set(1.6, 1.6, 1);
  dropGlow.position.copy(drop.position).add(new THREE.Vector3(0, 0, 0.05));
  slide.add(dropGlow);
  var label = new THREE.Mesh(
    new THREE.PlaneGeometry(1.1, 0.42),
    new THREE.MeshBasicMaterial({ color: 0xeae4d6, transparent: true, opacity: 0.75, side: THREE.DoubleSide })
  );
  label.position.set(-0.95, 0.12, 0.05);
  slide.add(label);
  slide.position.set(7.2, 3.3, -13);
  scene.add(slide);

  /* ------------------------------------------------------------ camera choreography */
  // one keyframe per chapter; scroll interpolates, pointer parallax offsets
  var KEYS = [
    { id: "hero",       pos: [0, 2.4, 8.2],  look: [2, 3.2, -30] },
    { id: "dossier",    pos: [-3.4, 2.1, 6.2], look: [4, 3.6, -34] },
    { id: "record",     pos: [3.4, 1.9, 6.0],  look: [-1.5, 2.4, -30] },
    { id: "operations", pos: [0, 3.6, 4.6],   look: [3, 2.8, -34] },
    { id: "arsenal",    pos: [-2.2, 1.3, 6.8], look: [5, 2.2, -32] },
    { id: "evidence",   pos: [0, 2.2, 7.4],   look: [0, 2.4, -34] },
    { id: "contact",    pos: [0, 4.4, 9.6],   look: [6, 4.2, -60] },
  ];
  var sections = KEYS.map(function (k) { return document.getElementById(k.id); });

  var curPos = new THREE.Vector3().fromArray(KEYS[0].pos);
  var curLook = new THREE.Vector3().fromArray(KEYS[0].look);
  var tgtPos = curPos.clone();
  var tgtLook = curLook.clone();
  var pointer = { x: 0, y: 0 };

  function chapterProgress() {
    var vh = window.innerHeight || 1;
    var mid = window.scrollY + vh * 0.5;
    var seg = 0, t = 0;
    for (var i = 0; i < sections.length - 1; i++) {
      var a = sections[i], b = sections[i + 1];
      if (!a || !b) continue;
      var ya = a.offsetTop, yb = b.offsetTop;
      if (mid >= ya && mid < yb) { seg = i; t = (mid - ya) / Math.max(1, yb - ya); break; }
      if (mid >= yb) { seg = i + 1; t = 0; }
    }
    return { seg: seg, t: t };
  }

  function updateTargets() {
    var cp = chapterProgress();
    var A = KEYS[cp.seg], B = KEYS[Math.min(cp.seg + 1, KEYS.length - 1)];
    var t = cp.t < 0 ? 0 : cp.t > 1 ? 1 : cp.t;
    var e = t * t * (3 - 2 * t); // smoothstep
    tgtPos.set(
      A.pos[0] + (B.pos[0] - A.pos[0]) * e,
      A.pos[1] + (B.pos[1] - A.pos[1]) * e,
      A.pos[2] + (B.pos[2] - A.pos[2]) * e
    );
    tgtLook.set(
      A.look[0] + (B.look[0] - A.look[0]) * e,
      A.look[1] + (B.look[1] - A.look[1]) * e,
      A.look[2] + (B.look[2] - A.look[2]) * e
    );
  }

  /* ------------------------------------------------------------ resize */
  function resize() {
    var w = window.innerWidth, h = window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", resize);
  resize();

  /* ------------------------------------------------------------ pointer */
  if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    window.addEventListener("pointermove", function (ev) {
      pointer.x = (ev.clientX / window.innerWidth) * 2 - 1;
      pointer.y = (ev.clientY / window.innerHeight) * 2 - 1;
    }, { passive: true });
  }

  /* ------------------------------------------------------------ frame loop */
  var clock = new THREE.Clock();
  var tmpPos = new THREE.Vector3();
  var tmpLook = new THREE.Vector3();

  function frame() {
    var t = clock.getElapsedTime();
    var posAttr = waterGeo.attributes.position;

    if (!reduceMotion) {
      // waves
      for (var i = 0, arr = posAttr.array; i < arr.length; i += 3) {
        var x = baseY[i], z = baseY[i + 2];
        arr[i + 1] = Math.sin(x * 0.16 + t * 0.85) * 0.34
                   + Math.cos(z * 0.13 + t * 0.62) * 0.28;
      }
      posAttr.needsUpdate = true;
      waterGeo.computeVertexNormals();

      // slide drift
      slide.rotation.y = Math.sin(t * 0.4) * 0.35;
      slide.rotation.z = Math.sin(t * 0.3) * 0.06;
      slide.position.y = 3.3 + Math.sin(t * 0.7) * 0.28;

      // halo breath
      halo.material.opacity = 0.85 + Math.sin(t * 0.6) * 0.12;
    }

    updateTargets();
    var damp = reduceMotion ? 1 : 0.052;
    curPos.lerp(tgtPos, damp);
    curLook.lerp(tgtLook, damp);

    tmpPos.copy(curPos);
    tmpPos.x += pointer.x * 0.5;
    tmpPos.y += -pointer.y * 0.3;
    tmpLook.copy(curLook);
    tmpLook.x += pointer.x * 0.9;

    camera.position.copy(tmpPos);
    camera.lookAt(tmpLook);
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }

  // stop burning cycles when the tab is hidden
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { /* rAF auto-pauses */ }
  });

  frame();
})();
