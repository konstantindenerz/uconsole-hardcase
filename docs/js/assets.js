// SPDX-License-Identifier: CC-BY-NC-SA-4.0
// Where the page finds its files.
//
// The published page (GitHub Pages serves only docs/) links repository files - the release 3MF
// plates - on raw.githubusercontent.com, so there are no copies to go stale. Served from
// localhost or a LAN address (repo root as document root) the same repo paths resolve against
// the working tree as ../<path>.
//   ?ref=<branch>  use the files of that branch instead of main
//   ?remote        on localhost, use GitHub anyway (how the published page behaves)

import { t } from "./i18n.js";

export const REPO = "konstantindenerz/uconsole-hardcase";
const params = new URLSearchParams(location.search);
const LOCAL_HOSTS = ["localhost", "127.0.0.1", "[::1]", ""];
const LAN = /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)|\.local$/;
const localHost = LOCAL_HOSTS.includes(location.hostname) || LAN.test(location.hostname);
export const isLocal = localHost && !params.has("remote") && !params.has("ref");
export const ref = params.get("ref") || "main";

const clean = (p) => p.replace(/^\/+/, "");
const refPath = () => encodeURIComponent(ref).replace(/%2F/g, "/");

/** URL of a repository file, e.g. "release/uconsole-hardcase_v1.0.0_02_base.3mf". */
export function assetUrl(repoPath) {
  const p = clean(repoPath);
  if (isLocal) return new URL(`../${p}`, document.baseURI).href;
  return `https://raw.githubusercontent.com/${REPO}/${refPath()}/${p}`;
}

/** The file's page on GitHub. */
export const githubUrl = (repoPath) => `https://github.com/${REPO}/blob/${ref}/${clean(repoPath)}`;
export const repoUrl = `https://github.com/${REPO}`;

export const assetBaseLabel = () =>
  isLocal ? t("the working tree (localhost)") : `github.com/${REPO} @ ${ref}`;

export const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
