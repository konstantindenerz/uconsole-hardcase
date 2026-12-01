// SPDX-License-Identifier: CC-BY-NC-SA-4.0
// Case viewer. Loads models/case.glb, which the build writes into docs/models/.
// Node and material names come from the build: lid_split, lid_yellow_split, tpu_lid, latch_*,
// latch_black_*, uconsole, uconsole_screen, handle, handle_yellow, tpu_tray, vault_cover, hardware.

import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";
import { t } from "./i18n.js";

const MODEL = "models/case.glb";
// mm, from build/meta.json. three.js axes: X = width, Y = up, Z = front.
const M = { outer: [216.8, 162.8], top: 50 };
const D2R = Math.PI / 180;

export function init(root) {
  const $ = (id) => document.getElementById(id);
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const host = $("gl");
  const loading = $("loading");
  const fail = (msg) => {
    loading.hidden = false;
    loading.classList.add("err");
    loading.textContent = msg;
  };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true });
  } catch {
    fail(t("WEBGL NOT AVAILABLE"));
    return;
  }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(renderer.domElement);
  const labels = new CSS2DRenderer({ element: $("labels") });

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x08080a);
  scene.fog = new THREE.Fog(0x08080a, 700, 1400);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.35;

  const camera = new THREE.PerspectiveCamera(32, 1, 2, 4000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.target.set(0, 18, 0);
  camera.position.set(300, 250, 340);

  const key = new THREE.DirectionalLight(0xfff1d6, 2.2);
  key.position.set(220, 380, 260);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -260, right: 260, top: 260, bottom: -260, near: 10, far: 1200 });
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x9fc8ff, 1.4);
  rim.position.set(-320, 160, -280);
  scene.add(rim);
  const kick = new THREE.PointLight(0xffb000, 0, 600, 1.6);
  kick.position.set(0, 20, 220);
  scene.add(kick);
  scene.add(new THREE.HemisphereLight(0x30323a, 0x050505, 0.6));

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.ShadowMaterial({ opacity: 0.55 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.05;
  floor.receiveShadow = true;
  scene.add(floor);
  const grid = new THREE.GridHelper(1200, 60, 0x3a3000, 0x1c1a12);
  grid.position.y = -0.1;
  scene.add(grid);

  const clip = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1000);
  const mk = (o) => new THREE.MeshStandardMaterial({ clippingPlanes: [clip], flatShading: true, ...o });
  const MAT = {
    black: mk({ color: 0x0e0e10, roughness: 0.92, metalness: 0 }),
    yellow: mk({ color: 0xffc400, roughness: 0.48, metalness: 0, emissive: 0xffa000, emissiveIntensity: 0 }),
    latchBlack: mk({ color: 0x141416, roughness: 0.6, metalness: 0 }),
    tpu: mk({ color: 0xffc400, roughness: 0.55 }),
    device: mk({ color: 0x2b2e33, roughness: 0.42, metalness: 0.75 }),
    screen: mk({ color: 0x050a10, roughness: 0.12, emissive: 0x0b3b52, emissiveIntensity: 0.6 }),
    keys: mk({ color: 0x0d0d10, roughness: 0.7 }),
    steel: mk({ color: 0x9da2a8, roughness: 0.28, metalness: 1 }),
  };
  // Back faces seen through the section cut are drawn flat, so the cut reads as solid.
  const capMat = (c) => new THREE.MeshBasicMaterial({ color: c, side: THREE.BackSide, clippingPlanes: [clip] });
  const CAP = {
    black: capMat(0x4a4a52), yellow: capMat(0xffc400), tpu: capMat(0xffe08a), device: capMat(0x8a9099),
    screen: capMat(0x1d6f8f), keys: capMat(0x2a2a30), steel: capMat(0xc9ced4),
  };
  const caps = [];

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(512, 512), 0, 0.45, 0.72);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  const S = { lid: 0, latch: 0, explode: 0, neon: 0 };
  const tweens = new Map();
  function tween(k, to, ms = 700) {
    return new Promise((res) => {
      if (reduce || ms === 0) {
        S[k] = to;
        res();
        return;
      }
      tweens.set(k, { from: S[k], to, t0: performance.now(), ms, res });
    });
  }
  function stepTweens(now) {
    for (const [k, tw] of tweens) {
      const p = Math.min(1, (now - tw.t0) / tw.ms);
      const e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
      S[k] = tw.from + (tw.to - tw.from) * e;
      if (p >= 1) {
        tweens.delete(k);
        tw.res();
      }
    }
  }

  const N = {};
  const LID = ["lid_split", "lid_yellow_split", "tpu_lid"];
  const LATCH = ["latch_0", "latch_1", "latch_black_0", "latch_black_1"];
  const DEV = ["uconsole", "uconsole_screen"];
  const HANDLE = ["handle", "handle_yellow", "handle_clip", "handle_plug"];

  const dims = new THREE.Group();
  scene.add(dims);
  function dimLine(a, b, text) {
    const yellow = 0xffc400;
    dims.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: yellow })));
    for (const p of [a, b]) {
      const tick = new THREE.Mesh(new THREE.SphereGeometry(1.2, 8, 8), new THREE.MeshBasicMaterial({ color: yellow }));
      tick.position.copy(p);
      dims.add(tick);
    }
    const el = document.createElement("div");
    el.className = "dim";
    el.textContent = text;
    const l = new CSS2DObject(el);
    l.position.copy(a.clone().lerp(b, 0.5));
    dims.add(l);
  }
  function addDims() {
    const [W, D] = M.outer, H = M.top, x = W / 2, z = D / 2;
    dimLine(new THREE.Vector3(-x, 0.5, z + 26), new THREE.Vector3(x, 0.5, z + 26), "216.8 mm");
    dimLine(new THREE.Vector3(x + 22, 0.5, -z), new THREE.Vector3(x + 22, 0.5, z), "162.8 mm");
    dimLine(new THREE.Vector3(-x - 16, 0, z), new THREE.Vector3(-x - 16, H, z), `${H} mm`);
  }

  const VIEWS = {
    iso: [[300, 250, 340], [0, 14, 0]], top: [[0, 520, 0.01], [0, 0, 0]], front: [[0, 70, 470], [0, 18, 0]],
    side: [[470, 70, 0], [0, 18, 0]], back: [[-140, 110, -400], [0, 22, 0]], bottom: [[160, -380, 220], [0, 10, 0]],
  };
  let camTw = null;
  function setView(v, now = false) {
    const [p, tg] = VIEWS[v];
    camTw = {
      p0: camera.position.clone(), t0: controls.target.clone(),
      p1: new THREE.Vector3(...p), t1: new THREE.Vector3(...tg),
      s: performance.now(), ms: now || reduce ? 1 : 900,
    };
  }

  function onModel(g) {
    const meshes = [];
    g.scene.traverse((o) => o.isMesh && meshes.push(o));
    for (const o of meshes) {
      const name = o.material.name;
      o.material = MAT[name] || MAT.black;
      o.castShadow = o.receiveShadow = true;
      const cap = new THREE.Mesh(o.geometry, CAP[name] || CAP.black);
      cap.visible = false;
      caps.push(cap);
      o.add(cap);
    }
    g.scene.traverse((o) => o.name && (N[o.name] = o));
    for (const o of Object.values(N)) o.userData.p0 = o.position.clone();
    scene.add(g.scene);
    addDims();
    loading.hidden = true;
    root.classList.add("ready");
    setView("iso", true);
  }

  new GLTFLoader().load(
    MODEL,
    onModel,
    (e) => {
      if (e.total) loading.textContent = `${t("LOADING MODEL")} ${Math.round((100 * e.loaded) / e.total)} %`;
    },
    (err) => {
      console.error(err);
      fail(t("MODEL NOT FOUND ({path}). It is added by the build.", { path: MODEL }));
    },
  );

  for (const b of root.querySelectorAll("[data-view]")) b.addEventListener("click", () => setView(b.dataset.view));

  const sLid = $("sLid"), sLatch = $("sLatch"), sCut = $("sCut");
  sLid.addEventListener("input", () => {
    tweens.delete("lid");
    S.lid = +sLid.value;
    // An open lid with closed latches would be a collision.
    if (S.lid > 0 && S.latch < 60) S.latch = 100;
  });
  sLatch.addEventListener("input", () => {
    tweens.delete("latch");
    S.latch = +sLatch.value;
  });
  sCut.addEventListener("input", () => {
    const v = +sCut.value, on = v < 117;
    clip.constant = on ? v : 1000;
    renderer.localClippingEnabled = on;
    for (const c of caps) c.visible = on;
  });

  let open = false, busy = false;
  $("bOpen").addEventListener("click", async () => {
    if (busy) return;
    busy = true;
    open = !open;
    $("bOpen").textContent = open ? t("Close case") : t("Open case");
    if (open) {
      await tween("latch", 105, 600);
      await tween("lid", 105, 1100);
    } else {
      await tween("lid", 0, 1000);
      await tween("latch", 0, 500);
    }
    busy = false;
  });
  const toggle = (btn, fn) =>
    btn.addEventListener("click", () => {
      const on = !btn.classList.contains("on");
      btn.classList.toggle("on", on);
      btn.setAttribute("aria-pressed", on);
      fn(on);
    });
  const show = (names, on) => names.forEach((n) => N[n] && (N[n].visible = on));
  toggle($("bExplode"), (on) => tween("explode", on ? 1 : 0, 900));
  toggle($("bDev"), (on) => show(DEV, on));
  toggle($("bFoam"), (on) => show(["tpu_tray", "tpu_lid"], on));
  toggle($("bHandle"), (on) => show(HANDLE, on));
  toggle($("bDims"), (on) => (dims.visible = on));
  toggle($("bNeon"), (on) => tween("neon", on ? 1 : 0, 600));

  function apply() {
    const e = S.explode;
    for (const n of LID) if (N[n]) {
      N[n].rotation.x = -S.lid * D2R;
      N[n].position.y = N[n].userData.p0.y + e * (n === "tpu_lid" ? 92 : 120);
    }
    for (const n of LATCH) if (N[n]) {
      N[n].rotation.x = S.latch * D2R;
      N[n].position.z = N[n].userData.p0.z + e * 30;
    }
    for (const n of DEV) if (N[n]) N[n].position.y = N[n].userData.p0.y + e * 60;
    if (N.tpu_tray) N.tpu_tray.position.y = N.tpu_tray.userData.p0.y + e * 22;
    if (N.vault_cover) N.vault_cover.position.y = N.vault_cover.userData.p0.y + e * 28;
    for (const n of HANDLE) if (N[n]) N[n].position.x = N[n].userData.p0.x + e * 40;
    // Screws and nuts would float in mid-air once the parts move apart.
    if (N.hardware) N.hardware.visible = e < 0.05;
    MAT.yellow.emissiveIntensity = S.neon * 0.3;
    bloom.strength = S.neon * 0.55;
    kick.intensity = S.neon * 1800;
    const cut = renderer.localClippingEnabled;
    $("hLid").textContent = `${Math.round(S.lid)}°`;
    $("hLatch").textContent = S.latch < 2 ? t("SHUT") : t("OPEN");
    $("hCut").textContent = cut ? `X ≤ ${Math.round(clip.constant)}` : t("OFF");
    if (document.activeElement !== sLid) sLid.value = S.lid;
    $("oLid").textContent = `${Math.round(S.lid)}°`;
    if (document.activeElement !== sLatch) sLatch.value = S.latch;
    $("oLatch").textContent = `${Math.round(S.latch)}°`;
    $("oCut").textContent = cut ? Math.round(clip.constant) : t("off");
  }

  function resize() {
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h);
    composer.setSize(w, h);
    labels.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(host);
  resize();

  // Don't burn GPU while the viewer is scrolled out of sight.
  let visible = true;
  new IntersectionObserver(([e]) => (visible = e.isIntersecting)).observe(host);

  renderer.setAnimationLoop((now) => {
    if (!visible) return;
    stepTweens(now);
    if (camTw) {
      const p = Math.min(1, (now - camTw.s) / camTw.ms), e = 1 - Math.pow(1 - p, 3);
      camera.position.lerpVectors(camTw.p0, camTw.p1, e);
      controls.target.lerpVectors(camTw.t0, camTw.t1, e);
      if (p >= 1) camTw = null;
    }
    controls.update();
    apply();
    composer.render();
    labels.render(scene, camera);
  });
}
