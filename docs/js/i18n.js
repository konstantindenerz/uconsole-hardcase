// SPDX-License-Identifier: CC-BY-NC-SA-4.0
// Page text. English only; every generated string goes through t(), gettext style, so a
// catalog ({ "English": "translation" }) can be added later without touching the modules.

const catalog = {};

export function t(text, params) {
  const s = catalog[text] ?? text;
  return params ? s.replace(/\{(\w+)\}/g, (m, k) => (k in params ? String(params[k]) : m)) : s;
}
