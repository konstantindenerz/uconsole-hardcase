// SPDX-License-Identifier: CC-BY-NC-SA-4.0
// The viewer is imported dynamically so a CDN or WebGL failure leaves the rest of the page working.

import { assetBaseLabel, esc, assetUrl, githubUrl, repoUrl } from "./assets.js";
import { t } from "./i18n.js";

export const VERSION = "v1.0.0";

// Plates in release/: uconsole-hardcase_<version>_<NN>_<name>.3mf
const PLATES = [
  ["01", "fit_test", "Fit samples: outline frame, rim/latch, hinge, colour and vent coupons, handle hook, saddle and pin, stop blocks for the TPU test", "PLA", "≈ 89 g black · 4 g yellow"],
  ["02", "base", "Base with honeycomb field, hazard-stripe inlay and yellow vent slots", "PLA", "208 g black · 2 g yellow"],
  ["03", "lid", "Lid, top face on the bed, yellow inlays", "PLA", "119 g black · 4 g yellow"],
  ["04", "latches_vault", "2 latches (yellow, black inlay) and vault cover", "PLA", "9 g yellow · 0.1 g black"],
  ["05", "tpu_coupons", "TPU test coupons: honeycomb, ring wall, chevron, rim piece", "TPU 95A", "13 g"],
  ["06", "tpu_tray", "TPU tray for the base", "TPU 95A", "163 g"],
  ["07", "tpu_lid", "TPU lid insert, skin on the bed", "TPU 95A", "54 g"],
  ["08", "handle", "Stand handle for a strap lug: frame, saddle, 2 locking pins", "matte PLA", "≈ 95 g black · 8 g yellow"],
];
const platePath = (nn, name) => `release/uconsole-hardcase_${VERSION}_${nn}_${name}.3mf`;

function renderDownloads() {
  const list = document.getElementById("dlList");
  if (!list) return;
  list.innerHTML = PLATES.map(
    ([nn, name, what, mat, grams]) => `
    <li class="dl">
      <a class="dl-file" href="${esc(assetUrl(platePath(nn, name)))}" download>
        <span class="dl-nn">${nn}</span>
        <span class="dl-name">${esc(name)}<small>.3mf</small></span>
      </a>
      <a class="dl-gh" href="${esc(githubUrl(platePath(nn, name)))}" rel="noopener">GitHub</a>
      <span class="dl-what">${esc(t(what))}</span>
      <span class="dl-mat"><b>${esc(mat)}</b> ${esc(grams)}</span>
    </li>`,
  ).join("");
}

function navHighlight() {
  const links = [...document.querySelectorAll(".sheets a[href^='#']")];
  const byId = new Map(links.map((a) => [a.getAttribute("href").slice(1), a]));
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        for (const a of links) a.removeAttribute("aria-current");
        byId.get(e.target.id)?.setAttribute("aria-current", "true");
      }
    },
    { rootMargin: "-40% 0px -55% 0px" },
  );
  for (const id of byId.keys()) {
    const s = document.getElementById(id);
    if (s) io.observe(s);
  }
}

document.getElementById("assetBase").textContent = assetBaseLabel();
for (const a of document.querySelectorAll("[data-repo]")) a.href = repoUrl;
for (const el of document.querySelectorAll("[data-version]")) el.textContent = VERSION;
renderDownloads();
navHighlight();

import("./viewer.js")
  .then((m) => m.init(document.getElementById("viewer")))
  .catch((err) => {
    console.error(err);
    const l = document.getElementById("loading");
    if (l) {
      l.hidden = false;
      l.classList.add("err");
      l.textContent = t("3D VIEW UNAVAILABLE: {error}", { error: err.message });
    }
  });
