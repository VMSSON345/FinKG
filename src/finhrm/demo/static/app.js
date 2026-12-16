"use strict";
// FinKG-QA demo page (D64; UI rewritten 2026-11-08). Plain JS, no external libraries: the page runs offline.
// Strings, relation readings and demo questions are in i18n.js. Talks to the JSON/NDJSON API of server.py.

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: keep going */ } },
};

// ---------------------------------------------------------------- icons (24 × 24, stroke)
const ICONS = {
  plus: '<path d="M12 5v14M5 12h14"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  book: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
  code: '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
  auto: '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/>',
  moon: '<path d="M20 14.5A8 8 0 1 1 9.5 4 6.5 6.5 0 0 0 20 14.5z"/>',
  shield: '<path d="M12 3l8 3v6c0 4.6-3.4 8.1-8 9-4.6-.9-8-4.4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
  nodes: '<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.3 11l7.4-3.8M8.3 13l7.4 3.8"/>',
  spark: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
  gauge: '<path d="M4 18a8 8 0 1 1 16 0"/><path d="M12 18l4-6"/>',
  bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
  send: '<path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  play: '<path d="M7 5l12 7-12 7z"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
  edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
  alert: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
  minus: '<path d="M6 12h12"/>',
  chev: '<path d="M6 9l6 6 6-6"/>',
  download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
  link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
  refresh: '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
};
function icon(name, cls = "") {
  return `<svg class="ic ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;
}
function hydrateIcons(root = document) {
  root.querySelectorAll("i[data-icon]").forEach((el) => { el.outerHTML = icon(el.dataset.icon); });
}

// ---------------------------------------------------------------- state and formatting
const S = {
  ui: "vi", theme: "auto", mode: "think", qlang: "auto", status: null, examples: { en: [], vi: [] },
  run: null, res: null, tab: "answers", node: null, t1Filter: "", t1Limit: 12, stepsOpen: false,
  exLang: "en", exType: "", exQuery: "", historyId: null, evText: "",
  kg: "finkg", examplesBy: {}, srcs: [],
};

// Session 76: graph selector. FinKG-VN is offered when the server reports it in /api/status (graphs.finkg_vn).
const hasVN = () => !!(S.status && S.status.graphs && S.status.graphs.finkg_vn);
const isVN = () => S.kg === "finkg_vn" && hasVN();
const kgInfo = () => (isVN() ? S.status.graphs.finkg_vn : (S.status && S.status.kg) || {});

function t(key, vars) {
  if (isVN() && ((STR[S.ui] && STR[S.ui][key + "_vn"]) ?? STR.vi[key + "_vn"]) != null) key += "_vn";
  let s = (STR[S.ui] && STR[S.ui][key]) ?? STR.vi[key] ?? key;
  if (vars) s = s.replace(/\{(\w+)\}/g, (m, k) => (vars[k] ?? m));
  return s;
}
const locale = () => (S.ui === "vi" ? "vi-VN" : "en-US");
const nf = (x, d = 1) => new Intl.NumberFormat(locale(), { minimumFractionDigits: d, maximumFractionDigits: d }).format(x);
const nint = (x) => new Intl.NumberFormat(locale()).format(x);
function dur(s) { if (s == null || isNaN(s)) return ""; return s < 1 ? `${Math.max(0, Math.round(s * 1000))} ms` : `${nf(s, 1)} s`; }
const relPhrase = (r) => REL_PHRASE[S.ui][r] || r;
const relReading = (r, inv) => (inv ? `${r}⁻¹(a, b) = ${r}(b, a): b ${relPhrase(r)} a` : `${r}(a, b): a ${relPhrase(r)} b`);
const famTag = (f) => `<span class="fam">${esc(FAMILY[S.ui][f] || f)}</span>`;
const chip = (ic, text, cls = "") => `<span class="chip ${cls}">${icon(ic)}${esc(text)}</span>`;
function meter(frac, label, cls = "") {
  const pct = Math.max(2, Math.min(100, Math.round(100 * frac)));
  return `<span class="meter ${cls}"><span class="bar"><span style="width:${pct}%"></span></span>${esc(label)}</span>`;
}
// translatable detail: a string, [key, vars] or a list of such parts; {dur: s} / {num: n} values format at render time
function tx(d) {
  if (d == null) return "";
  if (typeof d === "string") return d;
  if (Array.isArray(d[0])) return d.map(tx).filter(Boolean).join(" · ");
  const vars = {};
  for (const [k, v] of Object.entries(d[1] || {})) vars[k] = v && typeof v === "object" ? (v.dur != null ? dur(v.dur) : nint(v.num)) : v;
  return t(d[0], vars);
}
function ago(ts) {
  const m = Math.floor((Date.now() - ts) / 60000);
  if (m < 1) return t("ago_now");
  if (m < 60) return t("ago_min", { n: m });
  if (m < 1440) return t("ago_hour", { n: Math.floor(m / 60) });
  return t("ago_day", { n: Math.floor(m / 1440) });
}

// DSL syntax highlighting
const REL_SET = new Set([...RELATIONS, ...RELATIONS_VN]);
const relList = () => (isVN() ? RELATIONS_VN : RELATIONS);
function hlDsl(src) {
  let out = "";
  for (const m of String(src ?? "").matchAll(/"(?:[^"\\]|\\.)*"|\?[A-Za-z]\w*|[A-Za-z_]\w*|⁻¹|[∃∧∨¬]|\s+|./gu)) {
    const k = m[0];
    let cls = null;
    if (k[0] === '"') cls = "tk-ent";
    else if (k[0] === "?") cls = "tk-var";
    else if (/^[A-Za-z_]\w*$/.test(k)) cls = REL_SET.has(k) ? "tk-rel" : "tk-var";
    else if (/^(⁻¹|[∃∧∨¬])$/u.test(k)) cls = "tk-op";
    out += cls ? `<span class="${cls}">${esc(k)}</span>` : esc(k);
  }
  return out;
}

// ---------------------------------------------------------------- API
async function getJSON(path) {
  const r = await fetch(path);
  return r.json();
}
async function postJSON(path, body) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({ error: { stage: "server", message: `HTTP ${r.status}` } }));
  if (!r.ok && !j.error) j.error = { stage: "server", message: `HTTP ${r.status}` };
  return j;
}

async function loadStatus() {
  const wasVN = isVN();
  try { S.status = await getJSON("/api/status"); } catch { S.status = null; }
  S.statusLoaded = true;
  $("kg-pill").classList.toggle("hidden", !hasVN());
  if (isVN() !== wasVN) applyI18n();            // first status with FinKG-VN selected: graph-specific strings
  else renderStatus();
}
async function loadExamples() {
  const norm = (ex) => (Array.isArray(ex) ? { en: ex, vi: [] } : ex);
  try { S.examplesBy.finkg = norm(await getJSON("/api/examples")); } catch { /* the page still works without examples */ }
  if (hasVN()) {
    try { S.examplesBy.finkg_vn = norm(await getJSON("/api/examples?kg=finkg_vn")); } catch { /* idem */ }
  }
  S.examples = S.examplesBy[isVN() ? "finkg_vn" : "finkg"] || { en: [], vi: [] };
}
// switch the graph; a result on screen belongs to the other graph, so the page goes back home
function setKg(kg, opts = {}) {
  if (kg !== "finkg_vn" || !hasVN()) kg = "finkg";
  const changed = kg !== S.kg;
  S.kg = kg;
  store.set("finhrm.demo.kg", kg);
  $("kg").value = kg;
  $("qlang-pill").classList.toggle("hidden", isVN());
  $("dsl-input").placeholder = isVN() ? t("dsl_ph") : '?Y . ∃X : competes_with("Apple", X) ∧ produces(X, Y)';
  S.examples = S.examplesBy[kg] || { en: [], vi: [] };
  renderExCount();
  if (changed) {
    applyI18n();
    if (S.run && !opts.keepRun) showHome();
  }
}

// ---------------------------------------------------------------- shell rendering
function applyI18n() {
  document.documentElement.lang = S.ui;
  document.title = t("doc_title");
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => { el.title = t(el.dataset.i18nTitle); });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => { el.setAttribute("aria-label", t(el.dataset.i18nAria)); });
  $("mode").querySelector('[data-v="think"]').title = t("mode_think_tip");
  $("mode").querySelector('[data-v="fast"]').title = t("mode_fast_tip");
  $("dsl-help").textContent = t("dsl_help");
  $("q").placeholder = t(S.run ? "q_placeholder_dock" : "q_placeholder");
  setSeg("ui-lang", S.ui);
  updateThemeBtn();
  renderStatus();
  renderSuggest();
  renderRelRef();
  renderAbout();
  renderHistory();
  if (S.run) { renderRunHead(); renderProgress(); }
  if (S.res && S.res.nodes) renderResult();
  else if (S.res && S.res.error) renderError(S.res);
  if (!$("m-examples").classList.contains("hidden")) renderExamples();
  renderExCount();
  updateTopTitle();
}

function setSeg(id, v) {
  const g = $(id);
  const attr = g.getAttribute("role") === "radiogroup" ? "aria-checked" : "aria-pressed";
  g.querySelectorAll("button").forEach((b) => b.setAttribute(attr, String(b.dataset.v === v)));
}

function renderStatus() {
  const s = S.status;
  if (!s) {
    $("dot-llm").className = S.statusLoaded ? "dot bad" : "dot";
    $("st-llm").textContent = S.statusLoaded ? t("st_offline") : t("st_checking");
    $("dot-t2").className = "dot";
    $("st-t2").textContent = "";
    $("st-kg").textContent = "";
    return;
  }
  const kg = kgInfo();
  const t2on = s.tier2 && !isVN();
  $("dot-llm").className = "dot " + (s.llm ? "ok" : "bad");
  $("st-llm").textContent = t(s.llm ? "st_llm_ok" : "st_llm_bad");
  $("st-llm").title = kg.llm_model || "";
  $("dot-t2").className = "dot " + (t2on ? "ok" : "");
  $("st-t2").textContent = t(t2on ? "st_t2_ok" : "st_t2_off");
  $("st-t2").title = t2on ? t("te_tier2_val") : "";
  $("st-kg").textContent = kg.entities ? t("st_kg", { e: nint(kg.entities), r: kg.relations }) : "";
}

const suggestions = () => (isVN() ? SUGGEST_VN : SUGGEST[S.ui]);
function renderSuggest() {
  $("suggest").innerHTML = suggestions().map((q, i) => `<button class="sugg" data-sugg="${i}">${icon("spark")}<span>${esc(q)}</span></button>`).join("");
}

function renderRelRef() {
  $("rel-ref").innerHTML = relList().map((r) => `<div><span>${r}</span> · a ${esc(relPhrase(r))} b</div>`).join("");
}

function graphVal(kg) {   // D91 status: train / mirror / rule edge counts and the two rule names
  return t("te_graph_val", { t: nint(kg.train_edges ?? 0), m: nint(kg.mirror_edges ?? 0), r: nint(kg.rule_edges ?? 0), l: (kg.rules || []).join(", ") });
}

function renderAbout() {
  const kg = kgInfo();
  if (isVN()) {
    const kvv = [[t("te_model"), kg.llm_model || "Qwen3-8B"], [t("te_tier2_model"), t("te_no_tier2")],
      [t("te_checker"), t("te_on")], [t("te_kg"), kg.entities ? t("te_kg_val", { e: nint(kg.entities), r: kg.relations, d: nint(kg.derived_edges ?? 0) }) : "FinKG-VN"]];
    $("ab-h").textContent = t("ab_title");
    $("about-body").innerHTML = `<p>${esc(t("ab_intro"))}</p>
      <h3>${esc(t("ab_how"))}</h3><ol class="pipeline">${["ab_s1", "ab_s2", "ab_s3", "ab_s4"].map((k) => `<li><span>${esc(t(k))}</span></li>`).join("")}</ol>
      <h3>${esc(t("ab_limits"))}</h3><ul class="limits">${["ab_l1", "ab_l2", "ab_l3", "ab_l4"].map((k) => `<li>${esc(t(k))}</li>`).join("")}</ul>
      <h3>${esc(t("ab_system"))}</h3><dl class="kv">${kvv.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join("")}</dl>`;
    return;
  }
  const kv = [
    [t("te_model"), kg.llm_model || "Qwen3-8B"],
    [t("te_tier2_model"), kg.tier2 ? t("te_tier2_val") : t("te_off")],
    [t("te_checker"), kg.checker === false ? t("te_off") : t("te_on")],
    [t("te_kg"), kg.entities ? t("te_kg_val", { e: nint(kg.entities), r: kg.relations, d: nint(kg.derived_edges ?? 0) }) : "FinKG"],
  ];
  if (isD91()) kv.push([t("te_graph"), graphVal(kg)]);
  const d91 = isD91();
  const steps = ["ab_s1", "ab_s2", d91 ? "ab_s3_d91" : "ab_s3", "ab_s4"];
  const limits = d91 ? ["ab_l1", "ab_l_mirror", "ab_l2", "ab_l3", "ab_l_vi", "ab_l4"] : ["ab_l1", "ab_l2", "ab_l3", "ab_l4"];
  $("about-body").innerHTML = `<p>${esc(t("ab_intro"))}</p>
    <h3>${esc(t("ab_how"))}</h3><ol class="pipeline">${steps.map((k) => `<li><span>${esc(t(k))}</span></li>`).join("")}</ol>
    <h3>${esc(t("ab_limits"))}</h3><ul class="limits">${limits.map((k) => `<li>${esc(t(k))}</li>`).join("")}</ul>
    <h3>${esc(t("ab_system"))}</h3><dl class="kv">${kv.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join("")}</dl>`;
}

function updateThemeBtn() {
  const b = $("btn-theme");
  b.innerHTML = icon(S.theme === "auto" ? "auto" : S.theme === "light" ? "sun" : "moon");
  b.title = t("theme_" + S.theme);
  b.setAttribute("aria-label", b.title);
}
function applyTheme() {
  document.documentElement.dataset.theme = S.theme;
  updateThemeBtn();
}

function updateTopTitle() {
  const R = S.run;
  $("top-title").textContent = R ? (R.kind === "ask" ? R.question : (R.question || R.dsl)) : "";
}

// ---------------------------------------------------------------- history (this browser only)
const HKEY = "finhrm.demo.history.v1";
function loadHistory() { const h = store.get(HKEY, []); return Array.isArray(h) ? h : []; }
function addHistory(res) {
  const R = S.run;
  const item = { id: Date.now().toString(36), kind: R.kind, q: R.kind === "ask" ? R.question : (R.question || null),
    dsl: R.kind === "dsl" ? R.dsl : null, qlang: R.qlang || "auto", think: !!R.think, ts: Date.now(),
    n1: res.tier1 ? res.tier1.n : 0 };
  if (R.kg === "finkg_vn") item.kg = "finkg_vn";
  let h = loadHistory().filter((x) => !(x.kind === item.kind && x.q === item.q && x.dsl === item.dsl && x.think === item.think && (x.kg || "finkg") === (item.kg || "finkg")));
  h.unshift(item);
  h = h.slice(0, 40);
  store.set(HKEY, h);
  S.historyId = item.id;
  renderHistory();
}
function renderHistory() {
  const h = loadHistory();
  $("history-empty").classList.toggle("hidden", h.length > 0);
  $("btn-clear").classList.toggle("hidden", h.length === 0);
  $("history").innerHTML = h.map((x) => `<li><button data-hid="${esc(x.id)}" class="${x.id === S.historyId ? "active" : ""}" title="${esc(x.q || x.dsl)}">
    <span class="h-q">${esc(x.q || x.dsl)}</span>
    <span class="h-meta"><span class="pip ${x.n1 ? "" : "zero"}"></span>${x.kg === "finkg_vn" ? "FinKG-VN · " : ""}${esc(x.kind === "dsl" ? t("history_dsl") : t(x.think ? "meta_think" : "meta_fast"))} · ${esc(ago(x.ts))}</span></button></li>`).join("");
}

// ---------------------------------------------------------------- views and composer
function placeComposer(where) {
  const slot = where === "home" ? $("home-slot") : $("dock-slot");
  if ($("composer").parentElement !== slot) slot.appendChild($("composer"));
  $("q").placeholder = t(where === "home" ? "q_placeholder" : "q_placeholder_dock");
  autoGrow();
}
function autoGrow() {
  const ta = $("q");
  ta.style.height = "auto";
  ta.style.height = Math.min(ta.scrollHeight, 220) + "px";
}
function showHome() {
  abortRun();
  S.run = null;
  S.res = null;
  S.historyId = null;
  stopTimer();
  $("home").classList.remove("hidden");
  $("run").classList.add("hidden");
  placeComposer("home");
  $("q").value = "";
  autoGrow();
  window.history.replaceState(null, "", location.pathname + homeQuery());
  renderHistory();
  updateTopTitle();
  closeNav();
  $("q").focus();
}
function showRun() {
  $("home").classList.add("hidden");
  $("run").classList.remove("hidden");
  placeComposer("dock");
}
function closeNav() { $("app").classList.remove("nav-open"); }

// ---------------------------------------------------------------- running a question or a DSL query
const STEP_TITLES = { lang: "step_lang", llm: "step_llm", link: "step_link", tier1: "step_tier1", tier2: "step_tier2" };
let runSeq = 0;
let timerId = null;

function abortRun() { if (S.run && S.run.ctrl) { try { S.run.ctrl.abort(); } catch { /* already done */ } } }

function homeQuery() {
  const p = new URLSearchParams();
  if (S.ui === "en") p.set("ui", "en");
  if (isVN()) p.set("kg", "finkg_vn");
  const s = p.toString();
  return s ? "?" + s : "";
}

function startRun(r) {
  abortRun();
  if (isVN()) r.kg = "finkg_vn";
  let ids = r.kind === "ask" ? ["lang", "llm", "link", "tier1", "tier2"] : ["link", "tier1", "tier2"];
  if (r.kg === "finkg_vn") ids = ids.filter((x) => x !== "tier2");      // FinKG-VN has no prediction tier
  const now = performance.now();
  S.run = { ...r, seq: ++runSeq, ctrl: new AbortController(), t0: now, t1: null, state: "running", notes: [], memo: false,
    steps: ids.map((id, i) => ({ id, state: i === 0 ? "active" : "pending", t0: i === 0 ? now : null, t1: null, detail: null, sub: [] })) };
  S.res = null;
  S.tab = "answers";
  S.node = null;
  S.t1Filter = "";
  S.t1Limit = 12;
  S.stepsOpen = false;
  showRun();
  $("result").classList.add("hidden");
  $("run-error").classList.add("hidden");
  renderRunHead();
  renderProgress();
  updateTopTitle();
  setUrl(r);
  closeNav();
  timerId && clearInterval(timerId);
  timerId = setInterval(tick, 100);
  window.scrollTo({ top: 0 });
}
function stopTimer() { if (timerId) clearInterval(timerId); timerId = null; }

function setUrl(r) {
  const p = new URLSearchParams();
  if (S.ui === "en") p.set("ui", "en");
  if (r.kg === "finkg_vn") p.set("kg", "finkg_vn");
  if (r.kind === "ask") {
    p.set("q", r.question);
    if (r.qlang && r.qlang !== "auto") p.set("lang", r.qlang);
    if (!r.think) p.set("think", "0");
  } else {
    p.set("dsl", r.dsl);
    if (r.question) p.set("qtext", r.question);
  }
  window.history.replaceState(null, "", "?" + p.toString());
}

function submitAsk(question, opts = {}) {
  const q = (question ?? $("q").value).trim();
  if (!q) return;
  const think = opts.think ?? (S.mode === "think");
  const qlang = opts.lang ?? S.qlang;
  startRun({ kind: "ask", question: q, think, qlang });
  $("q").value = "";
  autoGrow();
  const body = { question: q, lang: qlang, think };
  if (isVN()) body.kg = "finkg_vn";                    // FinKG requests are sent exactly as before
  stream("/api/ask_stream", body);
}
function submitDsl(dsl, question = null) {
  const d = String(dsl || "").trim();
  if (!d) return;
  startRun({ kind: "dsl", dsl: d, question });
  const body = { dsl: d, question };
  if (isVN()) body.kg = "finkg_vn";
  stream("/api/dsl_stream", body);
}

async function stream(path, body) {
  const R = S.run;
  const mine = () => S.run && S.run.seq === R.seq;
  let got = false;
  try {
    const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal: R.ctrl.signal });
    if (r.status === 404) {                    // older server without the stream endpoints
      const plain = await postJSON(path.replace("_stream", ""), body);
      if (mine()) finish(plain);
      return;
    }
    if (!r.ok || !r.body) {
      const j = await r.json().catch(() => ({}));
      throw new Error((j.error && (j.error.message || j.error)) || `HTTP ${r.status}`);
    }
    const reader = r.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, i).trim();
        buf = buf.slice(i + 1);
        if (!line || !mine()) continue;
        const ev = JSON.parse(line);
        if (ev.stage === "result") { got = true; finish(ev.result); }
        else if (ev.stage === "error") { got = true; finish({ error: ev.error }); }
        else onEvent(ev);
      }
    }
    if (!got && mine()) finish({ error: { stage: "network", message: "stream ended before a result" } });
  } catch (e) {
    if (e.name !== "AbortError" && mine()) finish({ error: { stage: "network", message: String(e.message || e) } });
  }
}

function onEvent(ev) {
  const R = S.run;
  const now = performance.now();
  const st = (id) => R.steps.find((s) => s.id === id);
  const begin = (id) => { const s = st(id); if (s && s.state === "pending") { s.state = "active"; s.t0 = now; } };
  const end = (id, detail, state = "done") => {
    const s = st(id);
    if (!s || s.state === "done" || s.state === "error") return;
    if (s.t0 == null) s.t0 = now;
    s.state = state;
    s.t1 = now;
    if (detail != null) s.detail = detail;
  };
  switch (ev.stage) {
    case "queued": R.notes.push("queued"); break;
    case "memo": R.memo = true; break;
    case "lang":
      R.lang = ev.lang;
      end("lang", [ev.lang === "vi" ? "lang_vi" : "lang_en"]);
      begin("llm");
      st("llm").detail = [ev.think ? "step_llm_think" : "step_llm_fast"];
      break;
    case "llm": {
      begin("llm");
      const s = st("llm");
      if (ev.state === "start") s.sub.push({ k: ev.attempt, text: ["attempt_run", { k: ev.attempt }], live: true });
      else if (ev.state === "done") {
        const text = ev.cached ? ["attempt_cached", { k: ev.attempt }] : ["attempt_done", { k: ev.attempt, s: { dur: ev.seconds } }];
        const it = s.sub.find((x) => x.k === ev.attempt && x.live);
        if (it) Object.assign(it, { text, live: false, dsl: ev.dsl });
        else s.sub.push({ k: ev.attempt, text, dsl: ev.dsl });
      } else if (ev.state === "error") end("llm", ev.message, "error");
      break;
    }
    case "check":
      if (ev.state === "retry") st("llm").sub.push({ text: ["check_retry", { k: ev.attempt }], warn: true, msg: ev.message });
      else if (ev.state === "done") {
        const c = ev.ok ? (ev.attempts > 1 ? ["check_ok", { n: ev.attempts }] : ["check_ok1"]) : ["check_fail", { n: ev.attempts }];
        end("llm", [st("llm").detail || ["step_llm_fast"], c]);
      }
      break;
    case "link":
      if (st("llm")) end("llm");               // parser without the checker loop: no "check" event
      if (ev.state === "start") begin("link");
      else if (ev.state === "done") end("link", ev.low ? ["link_done_low", { n: ev.n, k: ev.low }] : ["link_done", { n: ev.n }]);
      else if (ev.state === "error") end("link", ev.message, "error");
      break;
    case "tier1":
      if (ev.state === "start") begin("tier1");
      else end("tier1", ["tier1_done", { n: { num: ev.n } }]);
      break;
    case "tier2":
      if (ev.state === "start") begin("tier2");
      else if (ev.state === "skipped") end("tier2", ["skipped"], "skipped");
      else end("tier2", ["tier2_done", { n: ev.n }]);
      break;
    default: break;
  }
  renderProgress();
}

function finish(res) {
  const R = S.run;
  stopTimer();
  const failed = !!(res.error && !res.nodes);
  R.state = failed ? "error" : "done";
  R.t1 = performance.now();
  for (const s of R.steps) {
    if (s.state === "active") { s.state = failed ? "error" : "done"; s.t1 = R.t1; }
    else if (s.state === "pending") s.state = R.memo ? "done" : "skipped";
  }
  if (R.memo) R.steps[0].detail = ["from_memo"];
  if (res.lang) R.lang = res.lang;
  if (res.dsl) R.dsl = res.dsl;
  S.res = res;
  renderRunHead();
  if (failed) renderError(res);
  else { renderResult(); addHistory(res); }
  renderProgress();
}

function tick() {
  const R = S.run;
  if (!R || R.state !== "running") return;
  const now = performance.now();
  const el = $("pg-timer");
  if (el) el.textContent = `${nf((now - R.t0) / 1000, 1)} s`;
  for (const s of R.steps) {
    if (s.state !== "active") continue;
    const e = document.querySelector(`.step[data-step="${s.id}"] .st-time`);
    if (e) e.textContent = dur((now - s.t0) / 1000);
  }
}

// ---------------------------------------------------------------- run header and progress
function renderRunHead() {
  const R = S.run, res = S.res;
  if (!R) return;
  const h = $("run-q");
  const q = R.kind === "ask" ? R.question : R.question;
  h.textContent = q || R.dsl;
  h.classList.toggle("dsl", !q);
  const chips = [];
  if (R.kind === "dsl") chips.push(chip("code", t("typed_dsl"), "c-brand"));
  else {
    chips.push(chip(R.think ? "spark" : "bolt", t(R.think ? "meta_think" : "meta_fast"), "c-brand"));
    if (R.lang) chips.push(chip("globe", t(R.lang === "vi" ? "lang_vi" : "lang_en")));
    if (res && res.llm && res.llm.cached) chips.push(chip("refresh", t("meta_cached")));
  }
  if (R.state !== "running" && R.t1) chips.push(chip("clock", dur((R.t1 - R.t0) / 1000)));
  $("run-meta").innerHTML = chips.join("");
  const acts = [];
  if (R.state !== "running") {
    acts.push(`<button class="btn btn-sm" data-act="copy-link">${icon("link")}${esc(t("act_link"))}</button>`);
    if (R.dsl) acts.push(`<button class="btn btn-sm" data-act="copy-dsl">${icon("copy")}${esc(t("act_dsl"))}</button>`);
    if (R.dsl) acts.push(`<button class="btn btn-sm" data-act="edit">${icon("edit")}${esc(t("act_edit"))}</button>`);
    if (R.kind === "ask") acts.push(`<button class="btn btn-sm" data-act="rerun">${icon(R.think ? "bolt" : "spark")}${esc(t(R.think ? "act_rerun_fast" : "act_rerun_think"))}</button>`);
    if (res && res.nodes) acts.push(`<button class="btn btn-sm" data-act="json">${icon("download")}${esc(t("act_json"))}</button>`);
  }
  $("run-actions").innerHTML = acts.join("");
}

function stepHtml(s) {
  const ic = s.state === "active" ? '<span class="spin"></span>'
    : s.state === "done" ? icon("check") : s.state === "error" ? icon("x") : s.state === "skipped" ? icon("minus") : "";
  const secs = s.t0 != null ? ((s.t1 ?? performance.now()) - s.t0) / 1000 : null;
  const time = secs != null && (s.state === "active" || secs >= 0.001) ? dur(secs) : "";
  const sub = s.sub.length ? `<ul class="st-sub">${s.sub.map((x) => `<li class="${x.warn ? "warn" : ""}">${esc(tx(x.text))}${x.msg ? ` <span class="muted">· ${esc(x.msg)}</span>` : ""}${x.dsl ? `<code>${esc(x.dsl)}</code>` : ""}</li>`).join("")}</ul>` : "";
  return `<li class="step ${s.state}" data-step="${s.id}"><span class="st-ic">${ic}</span><div><div class="st-title">${esc(t(STEP_TITLES[s.id]))}</div>${s.detail ? `<div class="st-detail">${esc(tx(s.detail))}</div>` : ""}${sub}</div><span class="st-time">${time}</span></li>`;
}

function renderProgress() {
  const R = S.run;
  if (!R) return;
  const el = $("progress");
  const running = R.state === "running";
  const open = running || R.state === "error" || S.stepsOpen;
  el.classList.toggle("done", !open);
  let head;
  if (running) head = `<span class="spin"></span><span>${esc(t("processing"))}</span><span class="timer" id="pg-timer">${nf((performance.now() - R.t0) / 1000, 1)} s</span>`;
  else if (R.state === "error") head = `${icon("alert")}<span>${esc(t("err_server"))}</span>`;
  else head = `${icon("check", "ic-done")}<span>${esc(t("done_in", { s: dur((R.t1 - R.t0) / 1000) }))}</span><button class="link-btn" data-act="toggle-steps">${esc(t(S.stepsOpen ? "hide_steps" : "show_steps"))}${icon("chev")}</button>`;
  if (R.state === "error") {
    const e = S.res && S.res.error;
    const key = { llm: "err_llm", parse: "err_parse", network: "err_network" }[e && e.stage] || "err_server";
    head = `${icon("alert")}<span>${esc(t(key))}</span>`;
  }
  const notes = R.notes.length ? `<div class="pg-note">${R.notes.map((n) => esc(t(n))).join("<br>")}</div>` : "";
  el.innerHTML = `<div class="pg-head">${head}</div><ol class="steps">${R.steps.map(stepHtml).join("")}</ol>${notes}`;
}

function renderError(res) {
  const e = typeof res.error === "string" ? { message: res.error } : (res.error || {});
  const key = { llm: "err_llm", parse: "err_parse", server: "err_server", network: "err_network" }[e.stage] || "err_server";
  const hint = e.stage === "llm" ? t("err_hint_llm") : e.stage === "parse" ? t("err_hint_parse") : "";
  const R = S.run;
  const acts = [`<button class="btn btn-sm" data-act="edit">${icon("code")}${esc(t("err_open_dsl"))}</button>`];
  if (R && R.kind === "ask" && !R.think) acts.push(`<button class="btn btn-sm" data-act="rerun">${icon("spark")}${esc(t("act_rerun_think"))}</button>`);
  $("run-error").innerHTML = `<div class="alert">${icon("alert")}<div><h3>${esc(t(key))}${e.kind ? ` <span class="muted">(${esc(e.kind)})</span>` : ""}</h3>
    <p>${esc(e.message || "")}</p>${res.dsl ? `<pre class="code">${hlDsl(res.dsl)}</pre>` : ""}${hint ? `<p>${esc(hint)}</p>` : ""}
    <div class="run-actions">${acts.join("")}</div></div></div>`;
  $("run-error").classList.remove("hidden");
  $("result").classList.add("hidden");
}

// ---------------------------------------------------------------- result
function renderResult() {
  const res = S.res;
  if (!res || !res.nodes) return;
  $("run-error").classList.add("hidden");
  $("result").classList.remove("hidden");
  S.srcs = [];
  renderStats();
  renderTabs();
  renderAnswers();
  renderQuery();
  renderTrace();
  renderTech();
}

function renderStats() {
  const res = S.res, R = S.run;
  const n1 = res.tier1 ? res.tier1.n : 0;
  const n2 = res.tier2 ? res.tier2.top.length : null;
  const total = R && R.t1 ? (R.t1 - R.t0) / 1000 : null;
  const tiles = [
    ["s-ok", nint(n1), t("stat_t1")],
    [res.no_tier2 ? "" : "s-warn", n2 == null ? "—" : nint(n2), t("stat_t2")],
    ["", total == null ? "—" : dur(total), t("stat_time")],
    ["", nint((res.links || []).length), t("stat_links")],
  ];
  $("stats").innerHTML = tiles.map(([c, v, l]) => `<div class="stat ${c}"><div class="stat-v">${esc(v)}</div><div class="stat-l">${esc(l)}</div></div>`).join("");
}

function renderTabs() {
  const n1 = S.res && S.res.tier1 ? S.res.tier1.n : 0;
  $("tabs").querySelectorAll("button").forEach((b) => {
    const on = b.dataset.tab === S.tab;
    b.setAttribute("aria-selected", String(on));
    b.tabIndex = on ? 0 : -1;
    let c = b.querySelector(".count");
    if (b.dataset.tab === "answers") {
      if (!c) { c = document.createElement("span"); c.className = "count"; b.appendChild(c); }
      c.textContent = nint(n1);
    }
  });
  for (const id of ["answers", "query", "trace", "tech"]) $("tab-" + id).classList.toggle("hidden", id !== S.tab);
}

// FinKG-VN edges carry their source (report file and page, or a structured table) instead of a 10-K passage
function srcBtn(e) {
  const s = e.source;
  if (!s) return `<span class="ev-none">${esc(t("ev_none"))}</span>`;
  const i = S.srcs.push({ ...s, h: e.h, r: e.r, t: e.t }) - 1;
  const label = s.kind === "structured" ? t("src_struct") : `${t("ev_btn")}${s.report_ticker ? " · " + s.report_ticker : ""}${s.page ? " · tr. " + s.page : ""}`;
  return `<button class="ev-btn" data-src="${i}" title="${esc(t("ev_btn_tip"))}">${icon("file")}${esc(label)}</button>`;
}
function flagTags(e) {
  return e.below_recall ? `<span class="rule-tag flag-tag" title="${esc(t("flag_below_recall_tip"))}">${esc(t("flag_below_recall"))}</span>` : "";
}
function evBtn(e) {
  if (e.source !== undefined) return flagTags(e) + srcBtn(e);
  if (!e.has_evidence) return `<span class="ev-none">${esc(t("ev_none"))}</span>`;
  return `<button class="ev-btn" data-h="${esc(e.h.entity)}" data-r="${esc(e.r)}" data-t="${esc(e.t.entity)}" data-hn="${esc(e.h.name)}" data-tn="${esc(e.t.name)}" title="${esc(t("ev_btn_tip"))}">${icon("file")}${esc(t("ev_btn"))}</button>`;
}
function edgeCore(e) {
  return `<span class="ent" title="${esc(e.h.entity)}">${esc(e.h.name)}</span><span class="rel-arrow" title="${esc(relReading(e.r, false))}"><span class="rel">${esc(relPhrase(e.r))}</span></span><span class="ent" title="${esc(e.t.entity)}">${esc(e.t.name)}</span>`;
}
// D91: version of the server's graph ("d91": merged graph with mirror edges; anything else = legacy, nothing extra drawn)
const isD91 = () => !isVN() && !!(S.status && S.status.kg && S.status.kg.version === "d91");
function mirrorTag(e) {
  const m = e.axiom === "symmetric" ? t("mirror_sym") : t("mirror_inv", { r: e.axiom_pair ? e.axiom_pair[0] : e.source.r });
  return `<span class="rule-tag mirror-tag" title="${esc(t("mirror_tip"))}">${esc(m)}</span>`;
}
function mirrorSource(e) {       // the train edge that a mirror edge repeats, with its 10-K button
  const s = e.source;
  return `<div class="rule-body"><span class="because">${esc(t("mirror_source"))}</span><div class="edge">${edgeCore(s)}${evBtn(s)}</div></div>`;
}
function edgeHtml(e) {
  if (e.kind === "mirror") return `<div class="edge rule">${edgeCore(e)}${mirrorTag(e)}</div>${mirrorSource(e)}`;
  if (e.kind === "rule") {
    const body = (e.body || []).map((b) => b.kind === "mirror"
      ? `<div class="edge">${edgeCore(b)}${mirrorTag(b)}</div>${mirrorSource(b)}`
      : `<div class="edge">${edgeCore(b)}${evBtn(b)}</div>`).join("");
    const rt = (S.ui === "en" && e.rule_text_en) || e.rule_text || "";
    return `<div class="edge rule">${edgeCore(e)}<span class="rule-tag" title="${esc(rt)}">${esc(t("rule_by", { r: e.rule }))}</span></div><div class="rule-body"><span class="because">${esc(t("rule_because"))}</span>${body}</div>`;
  }
  return `<div class="edge">${edgeCore(e)}${evBtn(e)}</div>`;
}
function ansCard(a, i) {
  // two branches of a query can use the same KG edge (e.g. pi): show each edge once
  const seen = new Set();
  const steps = (a.derivation || []).filter((e) => {
    const k = `${e.h.entity}\t${e.r}\t${e.t.entity}\t${e.kind}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
  const chain = steps.length ? `<div class="chain">${steps.map(edgeHtml).join("")}</div>` : "";
  return `<li class="ans"><span class="ans-rank">${i + 1}</span><div><div class="ans-top"><span class="ans-name" title="${esc(a.entity)}">${esc(a.name)}</span>${famTag(a.family)}</div>${chain}</div></li>`;
}

// D91: a projection whose direction was reversed by the engine (English questions only; res.direction_fix absent in legacy)
function fixNote(res) {
  const f = res.direction_fix;
  if (!f || !f.n_flips) return "";
  const rels = f.flips.map((x) => `${x.rel} (${x.before} → ${x.after})`).join("; ");
  return `<div class="fixmsg">${icon("refresh")}<div>${esc(t("fix_note", { x: rels }))}${f.dsl_fixed ? `<div class="fix-dsl">${esc(t("fix_dsl"))}</div><pre class="code">${hlDsl(f.dsl_fixed)}</pre>` : ""}</div></div>`;
}

function renderAnswers() {
  const res = S.res, t1 = res.tier1, t2 = res.tier2;
  // D86 (amended): a weak entity match is a warning, the query was still run with the top candidate
  const low = (res.links || []).filter((l) => l.warning === "low_score");
  let h = fixNote(res);
  h += low.length ? `<div class="warnmsg">${icon("alert")}${esc(t("ans_lowlink", { x: low.map((l) => `“${l.mention}” → ${l.name} (${nf(l.score, 0)})`).join("; ") }))}</div>` : "";
  h += `<section class="sect ok"><div class="sect-head"><span class="sect-ic">${icon("shield")}</span><h2>${esc(t("t1_title"))}</h2><span class="badge b-ok">${nint(t1.n)}</span></div>
    <p class="sect-note">${esc(t(isD91() ? "t1_note_d91" : "t1_note"))}</p>`;      // FinKG-VN: t1_note_vn
  if (!t1.n) h += `<div class="empty-card">${esc(t("t1_empty"))}</div>`;
  else {
    if (t1.shown.length > 6) h += `<div class="filter-row"><label class="search">${icon("search")}<input id="t1-filter" type="search" placeholder="${esc(t("t1_filter"))}" value="${esc(S.t1Filter)}"></label></div>`;
    h += `<div id="t1-body"></div>`;
  }
  h += `</section><section class="sect pred"><div class="sect-head"><span class="sect-ic">${icon("spark")}</span><h2>${esc(t("t2_title"))}</h2>${res.no_tier2 ? "" : `<span class="badge b-warn">${esc(t("t2_badge"))}</span>`}</div>`;
  if (!t2) h += `<div class="empty-card">${esc(t("t2_off"))}</div>`;
  else {
    const max = Math.max(1e-9, ...t2.top.map((e) => e.score));
    h += `<p class="sect-note">${esc(t("t2_note"))}</p><ol class="pred-list">${t2.top.map((e, i) =>
      `<li class="pred"><span class="ans-rank">${i + 1}</span><span class="name"><b title="${esc(e.entity)}">${esc(e.name)}</b>${famTag(e.family)}</span>${meter(e.score / max, e.score.toFixed(3))}</li>`).join("")}</ol>`;
  }
  h += `</section>`;
  $("tab-answers").innerHTML = h;
  if (t1.n) renderT1Body();
  const f = $("t1-filter");
  if (f) f.addEventListener("input", () => { S.t1Filter = f.value; S.t1Limit = 12; renderT1Body(); });
}

function renderT1Body() {
  const t1 = S.res.tier1;
  const f = S.t1Filter.trim().toLowerCase();
  const hit = (a) => !f || a.name.toLowerCase().includes(f) || (a.derivation || []).some((e) => e.h.name.toLowerCase().includes(f) || e.t.name.toLowerCase().includes(f));
  const items = t1.shown.map((a, i) => ({ a, i })).filter(({ a }) => hit(a));
  const vis = items.slice(0, S.t1Limit);
  let h = vis.length ? `<ol class="ans-list">${vis.map(({ a, i }) => ansCard(a, i)).join("")}</ol>` : `<div class="empty-card">${esc(t("no_match"))}</div>`;
  const more = items.length > vis.length;
  h += `<div class="more-row"><span>${esc(t("t1_shown", { a: vis.length, b: nint(f ? items.length : t1.n) }))}</span>${more ? `<button class="btn btn-sm" data-act="t1-more">${esc(t("t1_more"))}</button>` : ""}</div>`;
  if (!f && !more && t1.n > t1.shown.length) h += `<div class="more-row">${esc(t("t1_cap", { k: t1.shown.length, n: nint(t1.n) }))}</div>`;
  $("t1-body").innerHTML = h;
}

function card(title, body, actions = "") {
  return `<div class="card"><div class="card-head"><h3>${esc(title)}</h3>${actions}</div>${body}</div>`;
}

function renderQuery() {
  const res = S.res;
  let h = "";
  if (res.question) h += card(t("q_question"), `<p style="margin:0">${esc(res.question)}</p>`);
  const acts = `<div class="run-actions" style="margin:0"><button class="btn btn-sm" data-act="copy-dsl">${icon("copy")}${esc(t("act_dsl"))}</button><button class="btn btn-sm" data-act="edit">${icon("edit")}${esc(t("act_edit"))}</button></div>`;
  h += card(t("q_dsl"), `<pre class="code">${hlDsl(res.dsl)}</pre>` +
    (res.canonical ? `<details class="fold"><summary>${esc(t("q_canonical"))}</summary><pre class="code">${esc(res.canonical)}</pre></details>` : ""), acts);
  h += fixNote(res);
  const links = res.links || [];
  const warn = (l) => {
    if (l.warning === "low_score") return `<div class="warnmsg">${icon("alert")}${esc(t("q_low"))} ${esc((l.candidates || []).map((c) => `${c.name} (${nf(c.score, 0)})`).join(", "))}</div>`;
    if (l.warning === "homonym") return `<div class="warnmsg">${icon("alert")}${esc(t("q_homonym", { x: (l.homonyms || []).join(", ") }))}</div>`;
    return "";
  };
  const body = links.length ? `<table class="tbl"><thead><tr><th>${esc(t("q_mention"))}</th><th>${esc(t("q_entity"))}</th><th>${esc(t("q_alias"))}</th><th>${esc(t("q_score"))}</th></tr></thead><tbody>${links.map((l) =>
    `<tr><td>${esc(l.mention)}</td><td><b>${esc(l.name)}</b><span class="id">${esc(l.entity)}</span>${warn(l)}</td><td>${esc(l.alias)}</td><td style="width:160px">${meter(l.score / 100, nf(l.score, 0), l.score >= 91 ? "ok" : "")}</td></tr>`).join("")}</tbody></table>`
    : `<p class="muted" style="margin:0">${esc(t("q_nolinks"))}</p>`;
  h += card(t("q_links"), body);
  $("tab-query").innerHTML = h;
}

// ---------------------------------------------------------------- reasoning trace (query DAG as SVG)
function renderTrace() {
  const res = S.res;
  $("tab-trace").innerHTML = `<div class="trace"><div class="card graph-card"><div class="card-head"><h3>${esc(t("tab_trace"))}</h3><span class="muted" style="font-size:12.5px">${esc(t("tr_hint"))}</span></div>
    <div class="graph-wrap"><svg id="graph" role="img" aria-label="${esc(t("tab_trace"))}"></svg></div></div><div class="card node-panel" id="node-panel"></div></div>`;
  drawGraph(res.nodes);
  selectNode(S.node ?? res.nodes.length - 1);
}

function nodeName(n) {
  if (n.op === "anchor") return n.anchor.name;
  if (n.role === "target") return "?Y";
  return t("tr_named", { j: n.j }) + (n.role === "exist" ? " (∃)" : "");
}

function drawGraph(nodes) {
  const svg = $("graph");
  if (!nodes.length) { svg.innerHTML = ""; return; }
  // columns counted back from the target; anchors on consecutive rows (DFS from the target); other nodes at the
  // mean row of their parents. ULTRA splits n-ary and/or into binary nodes, so nodes are named by index.
  const target = nodes.length - 1;
  const col = nodes.map(() => 0), row = nodes.map(() => 0);
  let nextRow = 0, minCol = 0;
  (function place(j, c) {
    col[j] = c;
    minCol = Math.min(minCol, c);
    const ps = nodes[j].parents;
    if (!ps.length) { row[j] = nextRow++; return; }
    for (const p of ps) place(p, c - 1);
    row[j] = ps.reduce((s, p) => s + row[p], 0) / ps.length;
  })(target, 0);
  const W = 176, H = 56, GX = 112, GY = 24, PAD = 22;
  const pos = {};
  for (const n of nodes) pos[n.j] = { x: PAD + (col[n.j] - minCol) * (W + GX), y: PAD + row[n.j] * (H + GY) };
  const maxD = Math.max(...col.map((c) => c - minCol));
  const totalW = PAD * 2 + (maxD + 1) * W + maxD * GX;
  const totalH = PAD * 2 + nextRow * H + (nextRow - 1) * GY;
  svg.setAttribute("viewBox", `0 0 ${totalW} ${totalH}`);
  // fit the card width; below 600 px the graph keeps a minimum width and scrolls instead of shrinking
  svg.style.width = "100%";
  svg.style.maxWidth = `${totalW}px`;
  svg.style.minWidth = `${Math.min(totalW, 600)}px`;
  const isOp = (n) => n.op === "and" || n.op === "or" || n.op === "not";
  const box = (n) => {
    const p = pos[n.j];
    return isOp(n) ? { cy: p.y + H / 2, l: p.x + W / 2 - 19, r: p.x + W / 2 + 19 } : { cy: p.y + H / 2, l: p.x, r: p.x + W };
  };
  let s = `<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z"/></marker></defs>`;
  for (const n of nodes) for (const pj of n.parents) {
    const a = box(nodes[pj]), b = box(n);
    const x1 = a.r, y1 = a.cy, x2 = b.l, y2 = b.cy, mx = (x1 + x2) / 2;
    s += `<path class="edge-l" d="M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2 - 2},${y2}" marker-end="url(#arr)"/>`;
    if (n.op === "proj") s += `<text class="elabel" x="${mx}" y="${(y1 + y2) / 2 - 7}" text-anchor="middle"><title>${esc(relReading(n.rel, n.inverse))}</title>${esc(n.rel + (n.inverse ? "⁻¹" : ""))}</text>`;
  }
  const sym = { and: "∧", or: "∨", not: "¬" };
  for (const n of nodes) {
    const p = pos[n.j];
    s += `<g class="node ${n.role} ${isOp(n) ? "op" : ""}" data-j="${n.j}" tabindex="0" role="button">`;
    if (isOp(n)) {
      s += `<circle cx="${p.x + W / 2}" cy="${p.y + H / 2}" r="19"/><text class="opsym" x="${p.x + W / 2}" y="${p.y + H / 2 + 6}" text-anchor="middle">${sym[n.op]}</text>`;
      const under = n.role === "target" ? "?Y" : n.role === "exist" ? "∃" : "";
      if (under) s += `<text class="nsub" x="${p.x + W / 2}" y="${p.y + H / 2 + 36}" text-anchor="middle">${under}</text>`;
    } else {
      s += `<rect x="${p.x}" y="${p.y}" width="${W}" height="${H}" rx="10"/>`;
      const full = nodeName(n);
      // a long company name loses its legal form first ("Công ty Cổ phần - Tổng Công ty Nước ..." -> "Nước ..."),
      // so the box keeps the part that identifies the company; the full name stays in the tooltip
      let title = full;
      const legal = /^(công ty cổ phần|công ty tnhh( mtv| một thành viên)?|tổng công ty|ctcp)\s*[-–]?\s*/i;
      while (title.length > 24 && legal.test(title)) title = title.replace(legal, "");
      s += `<title>${esc(full)}</title><text class="ntitle" x="${p.x + 12}" y="${p.y + 22}">${esc(title.length > 24 ? title.slice(0, 23) + "…" : title)}</text>`;
      let sub;
      if (n.op === "anchor") sub = FAMILY[S.ui][n.anchor.family] || n.anchor.family;
      else {
        const top2 = n.tier2_top && n.tier2_top.length ? n.tier2_top[0].name : "";
        sub = `T1: ${nint(n.tier1_size)}` + (top2 ? ` · T2: ${top2}` : "");
      }
      s += `<text class="nsub" x="${p.x + 12}" y="${p.y + 40}">${esc(sub.length > 30 ? sub.slice(0, 29) + "…" : sub)}</text>`;
    }
    s += `</g>`;
  }
  svg.innerHTML = s;
  svg.querySelectorAll(".node").forEach((g) => {
    const j = +g.dataset.j;
    g.addEventListener("click", () => selectNode(j));
    g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); selectNode(j); } });
  });
}

function selectNode(j) {
  const res = S.res;
  if (!res || !res.nodes || !res.nodes[j]) return;
  S.node = j;
  document.querySelectorAll("#graph .node").forEach((g) => g.classList.toggle("sel", +g.dataset.j === j));
  const n = res.nodes[j];
  const role = t({ anchor: "tr_role_anchor", exist: "tr_role_exist", target: "tr_role_target", inner: "tr_role_inner" }[n.role] || "tr_role_inner");
  let h = `<h3>${esc(nodeName(n))}</h3><div class="role">${esc(t("tr_node", { j }))} · ${esc(role)}${n.rel ? ` · <span class="mono">${esc(n.rel + (n.inverse ? "⁻¹" : ""))}</span>` : ""}</div>`;
  if (n.rel) h += `<div class="role">${esc(relReading(n.rel, n.inverse))}</div>`;
  if (n.op === "anchor") h += `<p style="margin:0">${famTag(n.anchor.family)} <span class="mono muted">${esc(n.anchor.entity)}</span></p>`;
  else if (n.op === "not") h += `<p class="muted" style="margin:0">${esc(t("tr_not", { n: nint(n.tier1_size) }))}</p>`;
  else {
    const t1 = (n.tier1_top || []).map((e) => `<li><span class="nm" title="${esc(e.entity)}">${esc(e.name)}</span>${famTag(e.family)}</li>`).join("") || `<li class="empty">${esc(t("tr_empty"))}</li>`;
    const more = n.tier1_size > 10 ? `<li class="more">${esc(t("tr_more", { n: nint(n.tier1_size - 10) }))}</li>` : "";
    if (res.no_tier2) {          // FinKG-VN: one column (symbolic tier only)
      h += `<div><h4>${esc(t("tr_t1", { n: nint(n.tier1_size) }))}</h4><ul class="mini">${t1}${more}</ul></div>`;
      $("node-panel").innerHTML = h;
      return;
    }
    const top = n.tier2_top || [];
    const max = Math.max(1e-9, ...top.map((e) => e.score));
    const t2 = top.length ? top.map((e) => `<li><span class="nm" title="${esc(e.entity)}">${esc(e.name)}</span>${meter(e.score / max, e.score.toFixed(3), "brand")}</li>`).join("")
      : `<li class="empty">${esc(t("tr_t2_off"))}</li>`;
    h += `<div class="np-cols"><div><h4>${esc(t("tr_t1", { n: nint(n.tier1_size) }))}</h4><ul class="mini">${t1}${more}</ul></div>` +
      `<div><h4>${esc(t("tr_t2"))}</h4><ul class="mini">${t2}</ul></div></div>`;
  }
  $("node-panel").innerHTML = h;
}

// ---------------------------------------------------------------- technical details
function renderTech() {
  const res = S.res;
  const tm = res.timings || {};
  const parts = [["te_llm", tm.llm, "c-llm"], ["te_tier1", tm.tier1, "c-t1"], ["te_tier2", tm.tier2, "c-t2"]].filter((p) => p[1] != null);
  const sum = parts.reduce((a, p) => a + p[1], 0) || 1;
  let h = card(t("te_time"), `<div class="tl">${parts.map(([, v, c]) => `<span class="${c}" style="width:${Math.max(0.6, 100 * v / sum)}%"></span>`).join("")}</div>
    <div class="tl-legend">${parts.map(([k, v, c]) => `<span><i class="${c}"></i>${esc(t(k))} · ${esc(dur(v))}</span>`).join("")}</div>`);
  const att = (res.llm && res.llm.attempts) || [];
  const chosen = res.llm ? res.llm.chosen : null;
  const attBody = att.length ? `<ol class="attempts">${att.map((a, i) => `<li class="${i === chosen ? "chosen" : ""}"><div class="att-h"><b>#${i + 1}</b>${a.kind ? `<span class="bad">${esc(a.kind)}</span>` : `<span class="ok">${esc(t("te_ok"))}</span>`}${i === chosen ? `<span class="chip c-brand">${esc(t("te_chosen"))}</span>` : ""}</div><pre class="code">${hlDsl(a.dsl)}</pre>${a.message ? `<div class="att-msg">${esc(a.message)}</div>` : ""}</li>`).join("")}</ol>`
    : `<p class="muted" style="margin:0">${esc(t("te_no_checker"))}</p>`;
  h += card(t("te_attempts"), attBody);
  const df = res.direction_fix;                      // D91: only present (and applied) for English questions
  if (df && df.applied) {
    h += card(t("te_fix"), df.n_flips
      ? `<ul class="fix-list">${df.flips.map((x) => `<li><span class="mono">${esc(x.rel)}</span>: ${esc(x.before)} → ${esc(x.after)} <span class="muted">· ${esc(JSON.stringify(x.position))}</span></li>`).join("")}</ul>`
      : `<p class="muted" style="margin:0">${esc(t("te_fix_none"))}</p>`);
  }
  const kg = kgInfo();
  const kv = [
    [t("te_model"), kg.llm_model || "—"],
    [t("te_tier2_model"), res.no_tier2 ? t("te_no_tier2") : (kg.tier2 ? t("te_tier2_val") : t("te_off"))],
    [t("te_checker"), kg.checker === false ? t("te_off") : t("te_on")],
    [t("te_kg"), kg.entities ? t("te_kg_val", { e: nint(kg.entities), r: kg.relations, d: nint(kg.derived_edges ?? 0) }) : "—"],
  ];
  if (isD91()) kv.push([t("te_graph"), graphVal(kg)]);
  h += card(t("te_system"), `<dl class="kv">${kv.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join("")}</dl>`,
    `<button class="btn btn-sm" data-act="json">${icon("download")}${esc(t("act_json"))}</button>`);
  $("tab-tech").innerHTML = h;
}

// ---------------------------------------------------------------- evidence drawer
// a name that does not occur in the passage falls back to a shorter form: legal suffix dropped ("Apple Inc." ->
// "Apple"), then the first or the last word ("Walt Disney Company (The)" -> "Disney")
function nameInText(text, nm) {
  const low = text.toLowerCase();
  const has = (x) => x.length > 3 && low.includes(x.toLowerCase());
  if (!nm || low.includes(nm.toLowerCase())) return nm;
  const short = nm.replace(/\s*\((the|class [a-c])\)/gi, "")
    .replace(/[,.]?\s+(inc|incorporated|corp|corporation|company|co|ltd|plc|holdings|group)\.?$/i, "").trim();
  if (short !== nm && has(short)) return short;
  const words = short.split(/\s+/);
  return [words[0], words[words.length - 1]].find(has) || nm;
}
function highlight(text, names) {
  let out = esc(text);
  [...new Set(names.filter((x) => x && x.length > 1))].sort((a, b) => b.length - a.length).forEach((nm, i) => {
    const re = new RegExp("(?<![A-Za-z0-9])" + esc(nm).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?![A-Za-z0-9])", "gi");
    out = out.replace(re, (m) => `<mark class="${i % 2 ? "t" : ""}">${m}</mark>`);
  });
  return out;
}
function openSource(s) {           // FinKG-VN: no passage, the edge's source fields only
  $("ev-edge").innerHTML = `<span class="ent">${esc(s.h.name)}</span><span class="rel-arrow"><span class="rel">${esc(relPhrase(s.r))}</span></span><span class="ent">${esc(s.t.name)}</span>`;
  $("ev-read").innerHTML = `<span class="mono">${esc(s.r)}</span> · ${esc(relReading(s.r, false))}`;
  const meta = [["ev_doc", s.doc], ["ev_page", s.page], ["ev_report", s.report_ticker], ["ev_year", s.year],
    ["ev_fy", s.fy_end], ["ev_raw_name", s.raw_name], ["ev_raw_title", s.raw_title], ["ev_pct", s.ownership_pct],
    ["ev_vote", s.voting_pct], ["ev_tier", s.tier],
    ["ev_flags", (s.flags || []).map((f) => (FLAG_LABEL[S.ui] && FLAG_LABEL[S.ui][f]) || f).join("; ")], ["ev_edge_id", s.edge_id]];
  $("ev-meta").innerHTML = meta.filter(([, v]) => v != null && v !== "").map(([k, v]) => `<div><dt>${esc(t(k))}</dt><dd>${esc(v)}</dd></div>`).join("");
  $("ev-text").textContent = t(s.kind === "structured" ? "ev_vn_struct" : "ev_vn_note");
  S.evText = s.doc ? `${s.doc}${s.page ? ` (trang ${s.page})` : ""}` : "";
  openLayer("drawer");
}

async function openEvidence(d) {
  if (d.src != null) return openSource(S.srcs[+d.src]);
  $("ev-edge").innerHTML = `<span class="ent">${esc(d.hn)}</span><span class="rel-arrow"><span class="rel">${esc(relPhrase(d.r))}</span></span><span class="ent">${esc(d.tn)}</span>`;
  $("ev-read").innerHTML = `<span class="mono">${esc(d.r)}</span> · ${esc(relReading(d.r, false))}`;
  $("ev-meta").innerHTML = "";
  $("ev-text").textContent = t("ev_loading");
  S.evText = "";
  openLayer("drawer");
  let ev = null;
  try { ev = await getJSON(`/api/evidence?h=${encodeURIComponent(d.h)}&r=${encodeURIComponent(d.r)}&t=${encodeURIComponent(d.t)}`); } catch { ev = null; }
  if (!ev || ev.error) { $("ev-text").textContent = t("ev_missing"); return; }
  const meta = [["ev_file", ev.source_file], ["ev_page", ev.page_id], ["ev_year", ev.years], ["ev_rows", ev.rows], ["ev_filers", ev.filers], ["ev_triplet", ev.triplet_id]];
  $("ev-meta").innerHTML = meta.filter(([, v]) => v != null && v !== "").map(([k, v]) => `<div><dt>${esc(t(k))}</dt><dd>${esc(v)}</dd></div>`).join("");
  const nm = (x) => x.split(":").slice(1).join(":");
  S.evText = ev.chunk_text || "";
  $("ev-text").innerHTML = highlight(S.evText, [nm(d.h), nm(d.t), d.hn, d.tn].map((x) => nameInText(S.evText, x)));
}

// ---------------------------------------------------------------- examples and DSL editor
// On FinKG the English list is the measured test set, so it is the default tab whatever the interface language;
// the Vietnamese list opens first only when it is the only one (FinKG-VN) or the question language is set to Vietnamese.
const exCount = (lang) => (S.examples[lang] || []).reduce((a, g) => a + g.items.length, 0);
const defaultExLang = () => (exCount("vi") > 0 && (!exCount("en") || S.qlang === "vi") ? "vi" : "en");
function renderExCount() {
  const el = document.querySelector('[data-i18n="browse_examples"]');
  const n = exCount(defaultExLang());
  if (el) el.textContent = n ? t("browse_examples", { n }) : t("examples");
}
function openExamples() {
  S.exLang = defaultExLang();
  S.exType = "";
  S.exQuery = "";
  $("ex-search").value = "";
  renderExamples();
  openLayer("m-examples");
  $("ex-search").focus();
}
function renderExamples() {
  const hasVi = (S.examples.vi || []).length > 0;
  $("ex-lang").classList.toggle("hidden", !hasVi || !(S.examples.en || []).length);
  setSeg("ex-lang", S.exLang);
  const groups = S.examples[S.exLang] || [];
  $("ex-types").innerHTML = [`<button data-type="" aria-pressed="${!S.exType}">${esc(t("ex_all"))}</button>`,
    ...groups.map((g) => `<button data-type="${esc(g.type)}" aria-pressed="${S.exType === g.type}">${esc(g.type)} · ${esc(QTYPE[S.ui][g.type] || "")}</button>`)].join("");
  $("ex-note").textContent = t(S.exLang === "vi" ? "ex_note_vi" : (kgInfo().examples_en === "dev" ? "ex_note_en_dev" : "ex_note_en"));
  $("ex-search").placeholder = t("ex_search", { n: exCount(S.exLang) });
  const q = S.exQuery.trim().toLowerCase();
  const items = groups.filter((g) => !S.exType || g.type === S.exType)
    .flatMap((g) => g.items.map((it) => ({ ...it, type: g.type })))
    .filter((it) => !q || it.question.toLowerCase().includes(q) || it.qid.toLowerCase().includes(q));
  $("ex-list").innerHTML = items.length ? items.map((it) => `<li class="ex-item" data-qid="${esc(it.qid)}"><span class="ex-type">${esc(it.type)}</span>
    <span class="ex-q" data-act="ex-ask">${esc(it.question)}</span>
    <span class="ex-acts"><button class="btn btn-sm" data-act="ex-ask">${esc(t("ex_ask"))}</button><button class="btn btn-sm" data-act="ex-gold" title="${esc(t("ex_gold_tip"))}">${esc(t("ex_gold"))}</button></span></li>`).join("")
    : `<li class="ex-empty">${esc(t("ex_none"))}</li>`;
}
function findExample(qid, lang) {
  for (const g of S.examples[lang] || []) for (const it of g.items) if (it.qid === qid) return it;
  return null;
}
function openDsl(prefill) {
  if (prefill) $("dsl-input").value = prefill;
  openLayer("m-dsl");
  $("dsl-input").focus();
}
function runDslFromEditor() {
  const d = $("dsl-input").value.trim();
  if (!d) return;
  closeLayer("m-dsl");
  submitDsl(d, null);       // an edited query may no longer match the earlier question: the title shows the DSL
}

// ---------------------------------------------------------------- layers, clipboard, toast
function openLayer(id) { $(id).classList.remove("hidden"); }
function closeLayer(id) { $(id).classList.add("hidden"); }
function topLayer() {
  for (const id of ["drawer", "m-dsl", "m-examples", "m-about"]) if (!$(id).classList.contains("hidden")) return id;
  return null;
}
let toastId = null;
function toast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toastId);
  toastId = setTimeout(() => el.classList.remove("show"), 1600);
}
async function copyText(s) {
  try { await navigator.clipboard.writeText(s); } catch {
    const ta = document.createElement("textarea");
    ta.value = s;
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch { /* nothing else to try */ }
    ta.remove();
  }
  toast(t("copied"));
}
function downloadJson() {
  if (!S.res) return;
  const blob = new Blob([JSON.stringify(S.res, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "finhrm-kg-result.json";
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
const typing = (el) => el && (el.tagName === "TEXTAREA" || el.tagName === "INPUT" || el.tagName === "SELECT" || el.isContentEditable);

// ---------------------------------------------------------------- wiring
function wire() {
  $("btn-send").addEventListener("click", () => submitAsk());
  $("q").addEventListener("input", autoGrow);
  $("q").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); submitAsk(); }
  });
  $("mode").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-v]");
    if (!b) return;
    S.mode = b.dataset.v;
    setSeg("mode", S.mode);
    store.set("finhrm.demo.mode", S.mode);
  });
  $("qlang").addEventListener("change", () => { S.qlang = $("qlang").value; });
  $("ui-lang").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-v]");
    if (!b || b.dataset.v === S.ui) return;
    S.ui = b.dataset.v;
    store.set("finhrm.demo.ui", S.ui);
    applyI18n();
    if (S.run) setUrl(S.run);
    else window.history.replaceState(null, "", location.pathname + homeQuery());
  });
  $("kg").addEventListener("change", () => {
    setKg($("kg").value);
    if (!S.run) window.history.replaceState(null, "", location.pathname + homeQuery());
    loadExamples();
  });
  $("btn-theme").addEventListener("click", () => {
    S.theme = { auto: "light", light: "dark", dark: "auto" }[S.theme];
    store.set("finhrm.demo.theme", S.theme);
    applyTheme();
  });
  $("btn-new").addEventListener("click", showHome);
  $("btn-menu").addEventListener("click", () => $("app").classList.toggle("nav-open"));
  $("scrim").addEventListener("click", closeNav);
  $("btn-examples").addEventListener("click", openExamples);
  $("btn-more-ex").addEventListener("click", openExamples);
  $("btn-expert").addEventListener("click", () => openDsl(S.res && S.res.dsl));
  $("btn-about").addEventListener("click", () => { renderAbout(); openLayer("m-about"); });
  $("btn-clear").addEventListener("click", () => { store.set(HKEY, []); S.historyId = null; renderHistory(); });
  $("history").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-hid]");
    if (!b) return;
    const x = loadHistory().find((y) => y.id === b.dataset.hid);
    if (!x) return;
    setKg(x.kg || "finkg", { keepRun: true });
    if (x.kind === "ask") submitAsk(x.q, { think: x.think, lang: x.qlang });
    else submitDsl(x.dsl, x.q);
  });
  $("suggest").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-sugg]");
    if (b) submitAsk(suggestions()[+b.dataset.sugg]);
  });
  $("tabs").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-tab]");
    if (!b) return;
    S.tab = b.dataset.tab;
    renderTabs();
  });
  $("tabs").addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const tabs = ["answers", "query", "trace", "tech"];
    S.tab = tabs[(tabs.indexOf(S.tab) + (e.key === "ArrowRight" ? 1 : 3)) % 4];
    renderTabs();
    $("tabs").querySelector(`[data-tab="${S.tab}"]`).focus();
  });
  // examples modal
  $("ex-search").addEventListener("input", () => { S.exQuery = $("ex-search").value; renderExamples(); });
  $("ex-lang").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-v]");
    if (b) { S.exLang = b.dataset.v; S.exType = ""; renderExamples(); }
  });
  $("ex-types").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-type]");
    if (b) { S.exType = b.dataset.type; renderExamples(); }
  });
  // DSL editor
  $("btn-run-dsl").addEventListener("click", runDslFromEditor);
  $("dsl-input").addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runDslFromEditor(); } });
  document.querySelectorAll("button.sym").forEach((b) => b.addEventListener("click", () => {
    const ta = $("dsl-input"), s = b.dataset.s, i = ta.selectionStart ?? ta.value.length;
    ta.value = ta.value.slice(0, i) + s + ta.value.slice(ta.selectionEnd ?? i);
    ta.focus();
    ta.selectionStart = ta.selectionEnd = i + s.length;
  }));
  $("ev-copy").addEventListener("click", () => { if (S.evText) copyText(S.evText); });
  // delegated actions
  document.addEventListener("click", (e) => {
    const close = e.target.closest("[data-close]");
    if (close) { closeLayer(close.closest(".modal, .drawer").id); return; }
    if (e.target.classList && (e.target.classList.contains("modal") || e.target.classList.contains("drawer"))) { closeLayer(e.target.id); return; }
    const ev = e.target.closest(".ev-btn");
    if (ev) { openEvidence(ev.dataset); return; }
    const a = e.target.closest("[data-act]");
    if (!a) return;
    const R = S.run;
    switch (a.dataset.act) {
      case "copy-link": copyText(location.href); break;
      case "copy-dsl": copyText((S.res && S.res.dsl) || (R && R.dsl) || ""); break;
      case "edit": openDsl((S.res && S.res.dsl) || (R && R.dsl) || ""); break;
      case "rerun": if (R && R.kind === "ask") submitAsk(R.question, { think: !R.think, lang: R.qlang }); break;
      case "json": downloadJson(); break;
      case "toggle-steps": S.stepsOpen = !S.stepsOpen; renderProgress(); break;
      case "t1-more": S.t1Limit += 12; renderT1Body(); break;
      case "ex-ask":
      case "ex-gold": {
        const li = a.closest(".ex-item");
        const it = li && findExample(li.dataset.qid, S.exLang);
        if (!it) break;
        closeLayer("m-examples");
        if (a.dataset.act === "ex-gold") submitDsl(it.gold_dsl, it.question);
        else submitAsk(it.question, { lang: S.exLang });
        break;
      }
      default: break;
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      const l = topLayer();
      if (l) { closeLayer(l); return; }
      closeNav();
      return;
    }
    if (e.key === "/" && !typing(e.target) && !topLayer()) { e.preventDefault(); $("q").focus(); }
  });
}

async function init() {
  S.ui = store.get("finhrm.demo.ui", "vi");
  S.theme = store.get("finhrm.demo.theme", "auto");
  S.mode = store.get("finhrm.demo.mode", "think");
  const u = new URLSearchParams(location.search);
  if (["vi", "en"].includes(u.get("ui"))) S.ui = u.get("ui");
  if (["vi", "en", "auto"].includes(u.get("lang"))) S.qlang = u.get("lang");
  const wantKg = ["finkg", "finkg_vn"].includes(u.get("kg")) ? u.get("kg")
    : (u.get("q") || u.get("dsl") || u.get("qid") ? "finkg" : store.get("finhrm.demo.kg", "finkg"));
  if (u.get("think") === "0") S.mode = "fast";
  if (u.get("think") === "1") S.mode = "think";
  if (!["vi", "en"].includes(S.ui)) S.ui = "vi";
  if (!["auto", "light", "dark"].includes(S.theme)) S.theme = "auto";
  if (!["think", "fast"].includes(S.mode)) S.mode = "think";
  hydrateIcons();
  applyTheme();
  $("qlang").value = S.qlang;
  setSeg("mode", S.mode);
  placeComposer("home");
  wire();
  applyI18n();
  await loadStatus();
  await loadExamples();                    // after the status: it says whether FinKG-VN exists
  setKg(wantKg, { keepRun: true });
  renderAbout();
  // deep links: ?q=<question>, ?qid=<FinLogicQA id>[&mode=gold], ?dsl=<DSL>[&qtext=], with ?lang=, ?think=0, ?ui=en
  const lang = S.qlang === "en" ? "en" : S.qlang === "vi" ? "vi" : (S.ui === "en" || !(S.examples.vi || []).length ? "en" : "vi");
  const qid = u.get("qid");
  const ex = qid ? findExample(qid, lang) || findExample(qid, "en") : null;
  if (ex) {
    if (u.get("mode") === "gold") submitDsl(ex.gold_dsl, ex.question);
    else submitAsk(ex.question, { lang: findExample(qid, lang) ? lang : "en" });
  } else if (u.get("q")) submitAsk(u.get("q"));
  else if (u.get("dsl")) submitDsl(u.get("dsl"), u.get("qtext"));
  else $("q").focus();
  setInterval(loadStatus, 15000);
}
init();
