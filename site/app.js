// repo-judge UI: reads ../exports/<repo>/*.json and shows findings, sections and the dependency graph.
const BASE = "../exports/";
const DIM_OF = { cycle: "structure", hub: "structure", god_file: "structure", unstable_dependency: "structure",
  hotspot: "change_risk", untested_churn: "change_risk", hidden_coupling: "change_risk",
  knowledge_risk: "knowledge", violation: "rules" };
const S = { tab: "fix", typeFilter: new Set() };   // UI state
let cy;

const $ = (q) => document.querySelector(q);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const short = (p, n = 2) => p.split("/").slice(-n).join("/");
const dimTag = (d) => `<span class="dim ${d}">${({ structure: "Structure", change_risk: "Change risk", knowledge: "Knowledge", rules: "Rules" })[d]}</span>`;
const LABELS = { nloc: "Lines of code", ccn_total: "Total complexity", ccn_max: "Highest function complexity",
  churn: "Lines changed", bugfixes: "Bug-fix commits", bugfix_share: "Share of commits fixing bugs", commits: "Commits", fan_in: "Files depending on it",
  fan_out: "Files it depends on", hotspot_score: "Hotspot score", long_functions: "Functions over 60 lines",
  threshold: "Size threshold", imports_main_direction: "Imports one way", imports_back_direction: "Imports back (to cut)",
  changed_together: "Changed together", confidence: "Co-change confidence", static_dependency: "Import between them",
  top_author_share: "Share of top author", share_with_tests: "Share of commits with tests", dependents: "Modules depending on it",
  unstable_targets: "Less stable dependencies", violations: "Violating imports",
  high_impact_bugs: "High-impact bug fixes", focused_commits: "Focused commits (30 files or fewer)", bug_types: "Bug fixes by type" };
const BUG_COLORS = { security: "#8E1F1F", crash: "#C8322A", data: "#E07A3F", concurrency: "#C7741A",
  performance: "#6B5BD2", ui: "#2F8FB0", other: "#B9C1CB" };
const TIER_TEXT = { P1: "Fix now: high-impact bugs with a structural cause", P2: "Plan: bug history and a structural cause or hotspot",
  P3: "Watch: structural smell, no bugs yet" };
const tierTag = (t) => t ? `<span class="tier ${t}" title="${TIER_TEXT[t]}">${t}</span>` : "";
function bugBar(bt) {
  const total = Object.values(bt || {}).reduce((a, b) => a + b, 0);
  if (!total) return '<p class="hint">No bug-fix commits recorded.</p>';
  const order = Object.keys(BUG_COLORS).filter((k) => bt[k]);
  return `<div class="bugbar">${order.map((k) => `<i style="flex:${bt[k]};background:${BUG_COLORS[k]}" title="${k}: ${bt[k]}"></i>`).join("")}</div>
    <div class="bugkey">${order.map((k) => `<span><i style="background:${BUG_COLORS[k]}"></i>${k} ${bt[k]}</span>`).join("")}</div>`;
}
function bugCommits(list) {
  if (!list || !list.length) return "";
  return `<h3>Bug fixes behind this</h3>${list.map((b) => `<a class="loc bc" target="_blank" rel="noopener" href="${S.meta.web_url}/commit/${b.sha}">
    <span class="bct"><i style="background:${BUG_COLORS[b.type] || BUG_COLORS.other}"></i>${esc(b.type || "not a bug")}<em>${b.date}</em></span>
    <span class="bcs">${esc(b.subject)}</span>
    ${b.reason ? `<span class="bcr">${b.source === "llm" ? "AI" : "Rule"}: ${esc(b.reason)}</span>` : ""}</a>`).join("")}`;
}
const typeName = (t) => LABELS[t] || t.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
const getJSON = (f) => fetch(BASE + S.repo + "/" + f).then((r) => r.json());

function parseCSV(text) {
  const rows = []; let row = [], cur = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(cur); cur = ""; }
    else if (c === "\n") { row.push(cur); rows.push(row); row = []; cur = ""; }
    else if (c !== "\r") cur += c;
  }
  if (cur || row.length) { row.push(cur); rows.push(row); }
  const [head, ...body] = rows;
  return body.filter((r) => r.length === head.length).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

// ------------------------------------------------------------ loading
async function init() {
  const idx = await fetch(BASE + "index.json").then((r) => r.json());
  $("#repo").innerHTML = idx.repos.map((r) => `<option>${r}</option>`).join("");
  $("#repo").onchange = () => load($("#repo").value);
  document.querySelectorAll("#tabs button").forEach((b) => (b.onclick = () => {
    document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("active", x === b));
    S.tab = b.dataset.tab; renderList();
  }));
  $("#back").onclick = overview;
  $("#strong").onchange = overview;
  load(idx.repos.includes("artemis") ? "artemis" : idx.repos[0]);
}

async function load(repo) {
  S.repo = repo; $("#repo").value = repo;
  const [meta, findings, report, mgraph, graph, metricsTxt] = await Promise.all([
    getJSON("meta.json"), getJSON("findings.json"), getJSON("report.json"), getJSON("module_graph.json"),
    getJSON("graph.json"), fetch(BASE + repo + "/metrics.csv").then((r) => r.text())]);
  S.progress = await fetch(BASE + repo + "/progress.json").then((r) => (r.ok ? r.json() : null)).catch(() => null);
  Object.assign(S, { meta, report, mgraph, graph, findings: findings.findings });
  S.byId = Object.fromEntries(S.findings.map((f) => [f.id, f]));
  S.sections = Object.fromEntries(report.sections.map((s) => [s.module, s]));
  S.metrics = parseCSV(metricsTxt);
  S.typeFilter = new Set();
  $("#commit").textContent = "@ " + meta.head_sha.slice(0, 10);
  $("#commit").href = `${meta.web_url}/tree/${meta.head_sha}`;
  $("#counts").innerHTML = Object.entries(findings.counts).map(([t, n]) =>
    `<span class="chip" data-type="${t}">${typeName(t)}<b>${n}</b></span>`).join("");
  document.querySelectorAll("#counts .chip").forEach((c) => (c.onclick = () => {
    const t = c.dataset.type; S.typeFilter.has(t) ? S.typeFilter.delete(t) : S.typeFilter.add(t);
    document.querySelectorAll(`.chip[data-type="${t}"]`).forEach((x) => x.classList.toggle("on", S.typeFilter.has(t)));
    $("#tabs button[data-tab=all]").click();
  }));
  renderList(); overview();
  const top = report.fix_now[0], win = report.quick_wins[0];
  const p1 = (report.tiers || {}).P1 || 0;
  $("#summary h1").textContent = p1
    ? `${p1} item${p1 > 1 ? "s" : ""} to fix now, out of ${S.findings.length} findings in ${meta.modules} modules.`
    : `${S.findings.length} findings in ${meta.modules} modules. Nothing urgent; start with ${esc(short(top.files[0] || top.title, 1))}.`;
  $("#summary p").textContent = `${meta.files.toLocaleString()} source files analysed at commit ${meta.head_sha.slice(0, 7)}` +
    (win ? `, ${report.quick_wins.length} quick wins available` : "") + ".";
  $("#detail").innerHTML = `<h2>How to read this</h2>
    <p><b>Fix first</b> sorts problems into three tiers. <b>P1</b>: high-impact bugs (security, crash, data, concurrency) with a structural cause. <b>P2</b>: bug history with a structural cause or a hotspot. <b>P3</b>: structural smells without bugs yet.</p>
    <p><b>Quick wins</b> are cheap fixes: dependency cycles you can break by removing a handful of imports.</p>
    <p class="hint">Select an item or a module in the graph to see the evidence and the exact lines of code.</p>`;
}

// ------------------------------------------------------------ left list
function renderList() {
  const L = $("#list"), F = $("#filters");
  F.hidden = S.tab !== "all";
  let html = "";
  if (S.tab === "progress") { renderProgressList(L); return; }
  if (S.tab === "fix" || S.tab === "wins") {
    const items = S.tab === "fix" ? S.report.fix_now : S.report.quick_wins;
    html = items.map((it, i) => `<li data-kind="item" data-i="${i}">
      <div class="t">${S.tab === "fix" ? tierTag(it.tier) : ""}${esc(it.title)}</div>
      <div class="sub">${it.dimensions.map(dimTag).join("")}<span>${it.high_impact_bugs || 0} high-impact of ${it.bugfixes} bug fixes</span>${sinceTag(it)}</div></li>`).join("");
  } else if (S.tab === "sections") {
    html = S.report.sections.filter((s) => s.flagged).map((s) => `<li data-kind="section" data-m="${esc(s.module)}">
      <div class="t">${esc(short(s.module, 3))}</div>
      <div class="sub"><span>${s.flagged} findings</span><span>${s.files} files</span><span>${s.bugfixes} bug fixes</span>${s.in_cycle ? "<span>in a cycle</span>" : ""}</div></li>`).join("");
  } else {
    F.innerHTML = Object.keys(S.report.counts).map((t) =>
      `<span class="chip ${S.typeFilter.has(t) ? "on" : ""}" data-type="${t}">${typeName(t)}</span>`).join("");
    F.querySelectorAll(".chip").forEach((c) => (c.onclick = () => {
      const t = c.dataset.type; S.typeFilter.has(t) ? S.typeFilter.delete(t) : S.typeFilter.add(t); renderList();
    }));
    const fs = S.findings.filter((f) => !S.typeFilter.size || S.typeFilter.has(f.type))
      .sort((a, b) => b.severity - a.severity);
    html = fs.map((f) => `<li data-kind="finding" data-id="${f.id}"><div class="t">${esc(f.title)}</div>
      <div class="sub">${dimTag(DIM_OF[f.type])}<span>${typeName(f.type)}</span><span>severity ${f.severity}</span></div></li>`).join("");
  }
  L.innerHTML = html || `<li class="sub">Nothing here.</li>`;
  L.querySelectorAll("li[data-kind]").forEach((li) => (li.onclick = () => {
    L.querySelectorAll("li").forEach((x) => x.classList.toggle("sel", x === li));
    const k = li.dataset.kind;
    if (k === "item") showItem((S.tab === "fix" ? S.report.fix_now : S.report.quick_wins)[+li.dataset.i]);
    else if (k === "section") showSection(li.dataset.m);
    else showFinding(S.byId[li.dataset.id]);
  }));
}

// ------------------------------------------------------------ progress tab
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const month = (d) => `${MONTHS[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`;
function sinceTag(it) {
  const fs = S.progress && S.progress.first_seen;
  if (!fs) return "";
  const first = (it.finding_ids || []).map((id) => fs[id]).filter(Boolean).sort()[0];
  const last = S.progress.timeline.at(-1).date;
  return first && first < last ? `<span class="since">open since ${month(first)}</span>` : (first ? '<span class="since new">new</span>' : "");
}

function renderProgressList(L) {
  const P = S.progress;
  if (!P) { L.innerHTML = `<li class="sub">No history yet. Run <code>python src/snapshots.py ${esc(S.repo)}</code> and export again.</li>`; return; }
  const v = P.validation, rows = [];
  rows.push(`<li data-p="timeline"><div class="t">Findings over time</div><div class="sub"><span>${P.timeline.length} snapshots, ${month(P.timeline[0].date)} to ${month(P.timeline.at(-1).date)}</span></div></li>`);
  if (v) rows.push(`<li data-p="validation"><div class="t">Do the findings predict bugs?</div><div class="sub"><span>${Math.round(v.flagged_share_of_files * 100)}% of files flagged in ${month(v.at)} got ${Math.round(v.share_of_high_impact_bugs_in_flagged * 100)}% of the next year's high-impact bug fixes</span></div></li>`);
  if (P.module_compare) rows.push(`<li data-p="compare"><div class="t">Compare parts of the code</div><div class="sub"><span class="minus">${P.module_compare.counts.worse || 0} worse</span><span class="plus">${P.module_compare.counts.better || 0} better</span><span>${month(P.module_compare.before)} vs ${month(P.module_compare.after)}</span></div></li>`);
  if (P.before_after_ai.before && P.before_after_ai.after) rows.push(`<li data-p="ai"><div class="t">Before and after March 2025</div><div class="sub"><span>${P.before_after_ai.before.findings} findings then, ${P.before_after_ai.after.findings} a year later</span></div></li>`);
  P.steps.forEach((st, i) => rows.push(`<li data-p="step" data-i="${i}"><div class="t">${month(st.from)} to ${month(st.to)}</div>
    <div class="sub"><span class="plus">${st.new} new</span><span class="minus">${st.resolved} resolved</span><span>${st.still_open} still open</span></div></li>`));
  L.innerHTML = rows.join("");
  L.querySelectorAll("li[data-p]").forEach((li) => (li.onclick = () => {
    L.querySelectorAll("li").forEach((x) => x.classList.toggle("sel", x === li));
    ({ timeline: showTimeline, validation: showValidation, ai: showBeforeAfter, compare: showCompare })[li.dataset.p]?.() || (li.dataset.p === "step" && showStep(P.steps[+li.dataset.i]));
  }));
}

function lineChart(points, series) {
  const W = 360, H = 170, pad = { l: 34, r: 56, t: 12, b: 26 };
  const max = Math.max(1, ...points.flatMap((p) => series.map((s) => p[s.key])));
  const X = (i) => pad.l + (i * (W - pad.l - pad.r)) / Math.max(1, points.length - 1);
  const Y = (v) => H - pad.b - (v / max) * (H - pad.t - pad.b);
  const ai = points.findIndex((p) => p.date >= "2025-03-01");
  const ticks = [0, Math.round(max / 2), max];
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Findings over time">
    ${ticks.map((t) => `<line x1="${pad.l}" x2="${W - pad.r}" y1="${Y(t)}" y2="${Y(t)}" class="grid"/><text x="${pad.l - 6}" y="${Y(t) + 4}" class="ax" text-anchor="end">${t}</text>`).join("")}
    ${ai > 0 ? `<line x1="${X(ai)}" x2="${X(ai)}" y1="${pad.t}" y2="${H - pad.b}" class="ai"/><text x="${X(ai) + 4}" y="${pad.t + 10}" class="ax">Mar 2025</text>` : ""}
    ${series.map((s) => `<polyline fill="none" stroke="${s.color}" stroke-width="2" points="${points.map((p, i) => `${X(i)},${Y(p[s.key])}`).join(" ")}"/>
      ${points.map((p, i) => `<circle cx="${X(i)}" cy="${Y(p[s.key])}" r="3" fill="${s.color}"><title>${month(p.date)}: ${p[s.key]} ${s.label}</title></circle>`).join("")}
      <text x="${X(points.length - 1) + 6}" y="${Y(points.at(-1)[s.key]) + 4}" class="lbl" fill="${s.color}">${s.label}</text>`).join("")}
    ${points.map((p, i) => (i % Math.ceil(points.length / 5) === 0 || i === points.length - 1) ? `<text x="${X(i)}" y="${H - 8}" class="ax" text-anchor="middle">${p.date.slice(2, 7).replace("-", "/")}</text>` : "").join("")}
  </svg>`;
}

function showTimeline() {
  const T = S.progress.timeline;
  $("#detail").innerHTML = `<h2>Findings over time</h2>
    <p class="sub"><span>Each snapshot is analysed with the same method and a 12-month history window.</span></p>
    ${lineChart(T, [{ key: "findings", label: "all", color: "#5E6B7A" }, { key: "p1", label: "P1", color: "#C8322A" }])}
    <table><tr><td>Snapshot</td><td>Findings / P1 / bug-fix share</td></tr>
    ${T.map((t) => `<tr><td>${month(t.date)} <span class="path">${t.sha.slice(0, 7)}</span></td><td>${t.findings} / ${t.p1} / ${Math.round((t.bugfix_share || 0) * 100)}%</td></tr>`).join("")}</table>`;
}

function showValidation() {
  const v = S.progress.validation;
  $("#detail").innerHTML = `<h2>Do the findings predict bugs?</h2>
    <div class="explain"><p class="lead">Files we flagged (P1 or P2) at the ${month(v.at)} snapshot were ${Math.round(v.flagged_share_of_files * 100)}% of all source files,
    but received <b>${Math.round(v.share_of_high_impact_bugs_in_flagged * 100)}%</b> of the high-impact bug fixes in the following year:
    <b>${v.lift_high_impact}×</b> more per file than the rest.</p>
    <p class="src">Computed from git history only; no AI involved. Bug types from the keyword rules.</p></div>
    <table><tr><td>Flagged files</td><td>${v.flagged_files}</td></tr><tr><td>Other files</td><td>${v.other_files}</td></tr>
    <tr><td>High-impact bug fixes per flagged file</td><td>${v.high_impact_per_flagged_file}</td></tr>
    <tr><td>High-impact bug fixes per other file</td><td>${v.high_impact_per_other_file}</td></tr>
    <tr><td>All bug fixes per flagged / other file</td><td>${v.bugfixes_per_flagged_file} / ${v.bugfixes_per_other_file} (${v.lift_all_bugs}×)</td></tr>
    <tr><td>Prediction window</td><td>${month(v.at)} to ${month(v.window_end)}</td></tr></table>`;
}

function showBeforeAfter() {
  const { before: b, after: a } = S.progress.before_after_ai;
  const types = [...new Set([...Object.keys(b.by_type), ...Object.keys(a.by_type)])].sort();
  const delta = (x, y) => { const d = y - x; return `<span class="${d > 0 ? "minus" : d < 0 ? "plus" : ""}">${d > 0 ? "+" : ""}${d}</span>`; };
  $("#detail").innerHTML = `<h2>Before and after March 2025</h2>
    <p class="sub"><span>${month(b.date)} compared with ${month(a.date)}, same method and window. CHECK24's question: did the codebase get better or worse once AI coding tools spread?</span></p>
    <table><tr><td></td><td>${month(b.date)} → ${month(a.date)}</td></tr>
    <tr><td>All findings</td><td>${b.findings} → ${a.findings} ${delta(b.findings, a.findings)}</td></tr>
    <tr><td>P1 items</td><td>${b.p1} → ${a.p1} ${delta(b.p1, a.p1)}</td></tr>
    <tr><td>Share of commits fixing bugs</td><td>${Math.round((b.bugfix_share || 0) * 100)}% → ${Math.round((a.bugfix_share || 0) * 100)}%</td></tr>
    ${types.map((t) => `<tr><td>${typeName(t)}</td><td>${b.by_type[t] || 0} → ${a.by_type[t] || 0} ${delta(b.by_type[t] || 0, a.by_type[t] || 0)}</td></tr>`).join("")}</table>`;
}

function showStep(st) {
  const item = (f, extra) => `<div class="loc"><span class="p" style="color:var(--ink);font-family:var(--sans)">${esc(f.title)}</span><span>${typeName(f.type)}${extra || ""}</span></div>`;
  $("#detail").innerHTML = `<h2>${month(st.from)} to ${month(st.to)}</h2>
    <div class="sub"><span class="plus">${st.new} new</span><span class="minus">${st.resolved} resolved</span><span>${st.still_open} still open</span></div>
    <h3>Resolved</h3>${st.resolved_items.map((f) => item(f, f.changed_by.length ? `, changed by ${f.changed_by.map((c) => esc(c.name)).join(", ")}` : "")).join("") || '<p class="hint">Nothing resolved.</p>'}
    <h3>New</h3>${st.new_items.map((f) => item(f)).join("") || '<p class="hint">Nothing new.</p>'}`;
}

// ------------------------------------------------------------ module comparison (side by side)
const VERDICT = { worse: "Worse", better: "Better", same: "Unchanged", new: "New", removed: "Removed" };
function hideCompare() {
  const c = $("#compare"); if (!c) return;
  c.hidden = true; $("#cy").hidden = false; if ($("#legend")) $("#legend").hidden = false; if ($("#graphbar")) $("#graphbar").hidden = false;
}
function leaveCompare() {
  overview();                                       // hides the table and redraws the module graph
  document.querySelectorAll("#list li").forEach((x) => x.classList.remove("sel"));
  $("#detail").innerHTML = '<p class="hint">Select an item on the left or a module in the graph.</p>';
}
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && $("#compare") && !$("#compare").hidden) leaveCompare(); });
function showCompare(filter = S.cmpFilter || "all") {
  const C = S.progress.module_compare; S.cmpFilter = filter;
  let box = $("#compare");
  if (!box) { box = document.createElement("div"); box.id = "compare"; $("#cy").before(box); }
  box.hidden = false; $("#cy").hidden = true; if ($("#legend")) $("#legend").hidden = true; if ($("#graphbar")) $("#graphbar").hidden = true;
  const rows = C.modules.filter((r) => filter === "all" || r.verdict === filter || (filter === "moved" && (r.verdict === "new" || r.verdict === "removed")));
  const cell = (r, key, fmt, lowerIsBetter = true) => {
    const a = r.before?.[key], b = r.after?.[key];
    if (a == null || b == null) return `<td class="num">${a != null ? fmt(a) : b != null ? fmt(b) : "–"}</td>`;
    const sg = r.signals?.[key] || 0, cls = sg > 0 ? "worse" : sg < 0 ? "better" : "";
    return `<td class="num ${cls}"><span class="was">${fmt(a)}</span><span class="arrow">→</span><b>${fmt(b)}</b></td>`;
  };
  const pct = (x) => Math.round(x * 100) + "%", n = (x) => (typeof x === "number" ? x.toLocaleString() : x);
  const cyc = (x) => (x ? "yes" : "no");
  box.innerHTML = `<div class="cmphead">
      <div><button class="cmpback" id="cmpback">← Back to graph</button><h2>Parts of the code: ${month(C.before)} vs ${month(C.after)}</h2>
      <p class="hint">Same method and 12-month window for both. Red = got worse, green = got better. A change counts only past a threshold (complexity ±5%, bug-fix share ±3 points).</p></div>
      <div class="cmpfilters">${["all", "worse", "better", "same", "moved"].map((f) => `<button data-f="${f}" class="${f === filter ? "on" : ""}">${
        { all: "All", worse: "Worse", better: "Better", same: "Unchanged", moved: "New / removed" }[f]} <b>${
        f === "all" ? C.modules.length : f === "moved" ? (C.counts.new || 0) + (C.counts.removed || 0) : C.counts[f] || 0}</b></button>`).join("")}</div></div>
    <div class="cmpwrap"><table class="cmp"><thead><tr><th>Module</th><th>Verdict</th><th class="num">Lines</th><th class="num">Findings</th>
      <th class="num" title="Cyclomatic complexity per 1,000 lines">Complexity/kloc</th><th class="num" title="Share of commits that fix bugs">Bug-fix share</th></tr></thead>
    <tbody>${rows.map((r, i) => `<tr data-i="${C.modules.indexOf(r)}">
      <td class="mod" title="${esc(r.module)}">${esc(short(r.module, 2))}</td>
      <td><span class="verdict ${r.verdict}">${VERDICT[r.verdict]}</span></td>
      ${cell(r, "nloc", n)}${cell(r, "findings", n)}${cell(r, "complexity_per_kloc", n)}${cell(r, "bugfix_share", pct)}</tr>`).join("") || '<tr><td colspan="6" class="hint">Nothing in this group.</td></tr>'}</tbody></table></div>`;
  box.querySelectorAll(".cmpfilters button").forEach((b) => (b.onclick = () => showCompare(b.dataset.f)));
  $("#cmpback").onclick = leaveCompare;
  box.querySelectorAll("tbody tr[data-i]").forEach((tr) => (tr.onclick = () => {
    box.querySelectorAll("tbody tr").forEach((x) => x.classList.toggle("sel", x === tr));
    showModuleCompare(C.modules[+tr.dataset.i], C);
  }));
  $("#detail").innerHTML = `<h2>How to read the comparison</h2>
    <p>Each part of the code (module) is measured at both dates with the same method. A module is <b class="worse">worse</b> when more of its signals went up than down:</p>
    <table><tr><td>Findings</td><td>any increase or decrease</td></tr><tr><td>Complexity / 1,000 lines</td><td>change over 5%</td></tr>
    <tr><td>Commits fixing bugs</td><td>change over 3 points</td></tr><tr><td>In a cycle</td><td>entered or left a cycle</td></tr></table>
    <p class="hint">Lines of code is shown for context only. Select a row to see that module side by side.</p>`;
}
function showModuleCompare(r, C) {
  const a = r.before || {}, b = r.after || {};
  const row = (label, key, fmt) => {
    const sg = r.signals?.[key] || 0;
    return `<tr><td>${label}</td><td class="num">${a[key] != null ? fmt(a[key]) : "–"}</td><td class="num ${sg > 0 ? "worse" : sg < 0 ? "better" : ""}">${b[key] != null ? fmt(b[key]) : "–"}</td></tr>`;
  };
  const pct = (x) => Math.round(x * 100) + "%", n = (x) => x.toLocaleString(), cyc = (x) => (x ? "yes" : "no");
  $("#detail").innerHTML = `<div class="dhead"><div class="dmeta"><span class="verdict ${r.verdict}">${VERDICT[r.verdict]}</span></div>
      <h2>${esc(short(r.module, 2))}</h2><p class="infolder">${esc(r.module)}</p></div>
    <table class="side"><tr><th></th><th class="num">${month(C.before)}</th><th class="num">${month(C.after)}</th></tr>
      ${row("Files", "files", n)}${row("Lines of code", "nloc", n)}${row("Findings", "findings", n)}${row("Of which P1/P2", "urgent", n)}
      ${row("Complexity / 1,000 lines", "complexity_per_kloc", n)}${row("Commits fixing bugs", "bugfix_share", pct)}
      ${row("In a cycle", "in_cycle", cyc)}${row("Instability", "instability", (x) => x.toFixed(2))}</table>
    ${S.sections[r.module] ? `<p><a href="#" id="tomod">Open this module in the graph</a></p>` : ""}`;
  $("#tomod")?.addEventListener("click", (e) => { e.preventDefault(); showSection(r.module); });
}

// ------------------------------------------------------------ graph
const STYLE = [
  { selector: "node", style: { "background-color": "data(color)", width: "data(size)", height: "data(size)",
      label: "data(label)", color: "#5E6B7A", "font-family": "IBM Plex Sans, sans-serif", "font-size": 10,
      "text-wrap": "ellipsis", "text-max-width": 380, "text-valign": "bottom", "text-margin-y": 4,
      "text-background-color": "#F7F8F6", "text-background-opacity": 0.85, "text-background-padding": 1,
      "border-width": 1, "border-color": "#1B2330", "border-opacity": 0.35 } },
  { selector: "edge", style: { width: "data(w)", "line-color": "#B9C1CB", "target-arrow-color": "#B9C1CB",
      "target-arrow-shape": "triangle", "arrow-scale": 0.55, "curve-style": "bezier", opacity: 0.6 } },
  { selector: ".dim", style: { opacity: 0.12 } },
  { selector: ".colhead", style: { "font-size": 13, "font-weight": 600, color: "#1B2330", "text-valign": "top",
      "border-width": 0, "text-background-opacity": 0 } },
  { selector: "node.hl", style: { "border-width": 3, "border-color": "#2F5BD3", "border-opacity": 1, color: "#1B2330", "font-weight": 600, opacity: 1 } },
  { selector: "edge.hl", style: { "line-color": "#2F5BD3", "target-arrow-color": "#2F5BD3", opacity: 0.9 } },
  { selector: "edge.cut", style: { "line-color": "#C8322A", "target-arrow-color": "#C8322A", width: 2.5, opacity: 1, "arrow-scale": 0.9 } },
  { selector: "node.file", style: { "font-family": "IBM Plex Mono, monospace", "font-size": 10.5, color: "#1B2330" } },
];

const RISK = ["#E4E8ED", "#F3C9BF", "#E58C78", "#C8463A", "#8E1F1F"];
function colorFor(n) { return RISK[n === 0 ? 0 : n < 3 ? 1 : n < 6 ? 2 : n < 10 ? 3 : 4]; }

function draw(elements, layout) {
  if (cy) cy.destroy();
  cy = cytoscape({ container: $("#cy"), elements, style: STYLE, wheelSensitivity: 0.25, maxZoom: 1.6, minZoom: 0.05,
    layout: layout || { name: "cose", animate: false, nodeRepulsion: 9000, idealEdgeLength: 90, randomize: false } });
  cy.on("tap", "node", (e) => { const d = e.target.data(); d.module ? showSection(d.module) : showFile(d.id); });
}

function overview() {
  hideCompare();
  $("#mode").textContent = "Module overview"; $("#back").hidden = true;
  const strong = $("#strong").checked;
  const mods = S.report.sections;
  const maxW = Math.max(1, ...S.mgraph.edges.map((e) => e.weight));
  const cut = strong ? Math.max(2, Math.round(maxW * 0.02)) : 1;
  const nodes = mods.map((s) => ({ data: { id: s.module, module: s.module, label: short(s.module),
    size: 10 + Math.sqrt(s.nloc) / 3, color: colorFor(s.flagged) } }));
  const ids = new Set(mods.map((s) => s.module));
  const edges = S.mgraph.edges.filter((e) => e.weight >= cut && ids.has(e.source) && ids.has(e.target))
    .map((e) => ({ data: { id: e.source + ">" + e.target, source: e.source, target: e.target,
      w: 0.5 + 3 * Math.sqrt(e.weight / maxW) } }));
  draw([...nodes, ...edges]);
}

function highlightModules(mods) {
  if (!cy || $("#mode").textContent !== "Module overview") overview();
  const set = new Set(mods);
  cy.elements().removeClass("hl dim");
  const hl = cy.nodes().filter((n) => set.has(n.id()));
  if (!hl.length) return;
  cy.elements().addClass("dim");
  hl.removeClass("dim").addClass("hl");
  hl.edgesWith(hl).removeClass("dim").addClass("hl");
  cy.animate({ fit: { eles: hl, padding: 80 } }, { duration: 300 });
}

// file-level view for findings that name concrete files (cycles, violations, coupling)
function fileView(f) {
  hideCompare();
  const files = new Set(f.files);
  const cutEdges = new Set((f.evidence.cut_these || f.evidence.examples || []).map((s) => s.replace(" -> ", ">")));
  const node = (id) => ({ data: { id, label: short(id), size: 16, color: "#FFFFFF" }, classes: "file" });
  const nodes = [...files].map(node);
  const edges = S.graph.edges.filter((e) => files.has(e.source) && files.has(e.target))
    .map((e) => ({ data: { id: e.source + ">" + e.target, source: e.source, target: e.target, w: 1.5 },
      classes: cutEdges.has(e.source + ">" + e.target) ? "cut" : "" }));
  // add cut edges whose target is outside the listed files
  for (const k of cutEdges) {
    const [s, t] = k.split(">");
    if (!files.has(t)) { nodes.push({ data: { id: t, label: short(t), size: 12, color: "#E4E8ED" }, classes: "file" }); files.add(t); }
    if (!files.has(s)) { nodes.push(node(s)); files.add(s); }
    if (!edges.some((e) => e.data.id === k)) edges.push({ data: { id: k, source: s, target: t, w: 2 }, classes: "cut" });
  }
  // one column per module, files stacked inside: a cycle reads as "left module <-> right module"
  const modOf = Object.fromEntries(S.metrics.map((m) => [m.path, m.module]));
  const cols = [...new Set(nodes.map((n) => modOf[n.data.id] || n.data.id.split("/").slice(0, -1).join("/")))];
  const rowIn = {};
  for (const n of nodes) {
    const c = cols.indexOf(modOf[n.data.id] || n.data.id.split("/").slice(0, -1).join("/"));
    rowIn[c] = (rowIn[c] || 0) + 1;
    n.position = { x: c * 420, y: rowIn[c] * 90 };
  }
  cols.forEach((c, i) => nodes.push({ data: { id: "col:" + c, label: short(c, 2), size: 1, color: "#F7F8F6" },
    position: { x: i * 420, y: 20 }, classes: "colhead" }));
  $("#mode").textContent = "Files involved, grouped by module"; $("#back").hidden = false;
  draw([...nodes, ...edges], { name: "preset", fit: true, padding: 60 });
}

// ------------------------------------------------------------ right panel
function ghLink(l) {
  const lines = l.start > 1 ? `#L${l.start}${l.end > l.start ? "-L" + l.end : ""}` : "";
  return `<a class="loc" target="_blank" rel="noopener" href="${S.meta.web_url}/blob/${S.meta.head_sha}/${l.path}${lines}">
    <span class="p">${esc(short(l.path, 3))}${l.start > 1 ? `:${l.start}${l.end > l.start ? "–" + l.end : ""}` : ""}</span><span>${esc(l.why)}</span></a>`;
}

// "What to change": the exact line, its code, what to do, and the lines that use it
function lineURL(path, a, b) { return `${S.meta.web_url}/blob/${S.meta.head_sha}/${path}${a > 1 ? `#L${a}${b > a ? "-L" + b : ""}` : ""}`; }
function changeList(locs) {
  if (!locs || !locs.length) return '<p class="hint">Module-level finding: no single line to change.</p>';
  return locs.map((l) => `<div class="chg">
    <a class="where" target="_blank" rel="noopener" title="${esc(l.path)}" href="${lineURL(l.path, l.start, l.end)}"><span class="fn">${esc(short(l.path, 1))}</span>${l.start > 1 ? `<b>:${l.start}${l.end > l.start ? "–" + l.end : ""}</b>` : ""}<span class="dir">${esc(l.path.split("/").slice(-3, -1).join("/"))}</span>${EXT}</a>
    ${l.code ? `<code class="line">${esc(l.code)}</code>` : ""}
    <p>${esc(l.action || l.why)}</p>
    ${l.uses && l.uses.length ? `<p class="uses">Also rewrite the uses on line${l.uses.length > 1 ? "s" : ""} ${l.uses.map((u) => `<a target="_blank" rel="noopener" href="${lineURL(l.path, u, u)}">${u}</a>`).join(", ")}</p>` : ""}
  </div>`).join("");
}

// file paths in a text -> links to the file on GitHub (longest match first: "charts/api.py" before "api.py")
function linkPaths(text, files) {
  const html = esc(text), keys = {};
  for (const p of files || []) for (const k of [p, short(p, 3), short(p, 2), short(p, 1)]) keys[k] ??= p;
  const ks = Object.keys(keys).sort((a, b) => b.length - a.length);
  if (!ks.length) return html;
  const rx = new RegExp(`(?<![\\w/.-])(${ks.map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})(?![\\w/-])`, "g");
  return html.replace(rx, (m) => `<a class="pathlink" target="_blank" rel="noopener" title="${esc(keys[m])}" href="${S.meta.web_url}/blob/${S.meta.head_sha}/${keys[m]}">${esc(short(keys[m], 1))}</a>`);
}

// compact header: tier + category, headline with linked file names, file chips (name + folder), dimensions
const EXT = '<svg class="ext" viewBox="0 0 12 12" aria-hidden="true"><path d="M4.5 2.5h-2v7h7v-2M7 2.5h2.5V5M9.5 2.5 5.5 6.5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>';
function fileChips(files, max = 3) {
  if (!files.length) return "";
  if (files.length === 1) {
    const dirs = files[0].split("/").slice(0, -1);
    return `<p class="infolder" title="${esc(files[0])}">in ${dirs.length > 3 ? "…/" : ""}${esc(dirs.slice(-3).join("/") || "repository root")}</p>`;
  }
  const chip = (p) => `<a class="filechip" target="_blank" rel="noopener" title="${esc(p)}" href="${S.meta.web_url}/blob/${S.meta.head_sha}/${p}">
    <span class="fn">${esc(short(p, 1))}</span><span class="dir">${esc(p.split("/").slice(-3, -1).join("/"))}</span>${EXT}</a>`;
  return `<div class="filechips">${files.slice(0, max).map(chip).join("")}${files.length > max ? `<span class="more">+${files.length - max} more</span>` : ""}</div>`;
}
function detailHeader({ title, files, tier, kind, dims, extra }) {
  return `<div class="dhead">
    <div class="dmeta">${tier ? tierTag(tier) + `<span>${esc(TIER_TEXT[tier] || "")}</span>` : ""}${kind ? `<span class="kind">${esc(kind)}</span>` : ""}</div>
    <h2>${linkPaths(title, files)}</h2>
    ${fileChips(files)}
    <div class="sub">${(dims || []).map(dimTag).join("")}${extra || ""}</div>
  </div>`;
}

function explanationBox(ex, files) {
  if (!ex) return "";
  const ai = ex.source && ex.source.startsWith("llm");
  return `<div class="explain"><p class="label">Summary</p><p class="lead">${linkPaths(ex.judgement, files)}</p>
    ${ex.why_it_matters ? `<p><b>Why it matters.</b> ${linkPaths(ex.why_it_matters, files)}</p>` : ""}
    ${ex.suggested_action ? `<p><b>Next step.</b> ${linkPaths(ex.suggested_action, files)}</p>` : ""}
    <p class="src">${ai ? "Written by " + esc(ex.source.slice(4)) + " from the evidence below" : "Summary generated without a language model"}</p></div>`;
}

function evidenceTable(ev) {
  return `<table>${Object.entries(ev).filter(([k]) => !["cut_these", "examples", "thresholds", "bug_types"].includes(k)).map(([k, v]) =>
    `<tr><td>${esc(typeName(k))}</td><td>${esc(typeof v === "object" ? JSON.stringify(v) : v)}</td></tr>`).join("")}</table>`;
}

function showItem(it) {
  const fs = it.findings;
  const itFiles = [...new Set([...(it.files || []), ...fs.flatMap((f) => f.files || []), ...(it.locations || []).map((l) => l.path)])];
  $("#detail").innerHTML = `${detailHeader({ title: it.title, files: itFiles, tier: it.tier, dims: it.dimensions,
      extra: it.hard_to_fix ? '<span class="warn">Risky to change: single owner or few tests</span>' : "" })}
    ${explanationBox(it.explanation, itFiles)}
    <h3>What to change</h3>${changeList(it.locations.slice(0, 10))}
    <h3>Bug fixes by type</h3>${bugBar(it.bug_types)}
    ${bugCommits(it.bug_commits)}
    <h3>Evidence</h3>${fs.map((f) => `<div class="ev"><b>${typeName(f.type)}</b>${evidenceTable(f.evidence)}</div>`).join("")}`;
  const multi = fs.find((f) => ["cycle", "violation", "hidden_coupling", "unstable_dependency"].includes(f.type) && f.files.length);
  multi ? fileView(multi) : highlightModules(it.modules);
}

function showFinding(f) {
  const fFiles = [...new Set([...(f.files || []), ...(f.locations || []).map((l) => l.path)])];
  $("#detail").innerHTML = `${detailHeader({ title: f.title, files: fFiles, kind: typeName(f.type), dims: [DIM_OF[f.type]] })}
    <div class="sev"><div class="bar"><div style="width:${f.severity * 100}%"></div></div>severity ${f.severity}</div>
    ${explanationBox(f.explanation, fFiles)}
    <h3>What to change</h3>${changeList(f.locations)}
    <h3>Evidence</h3>${evidenceTable(f.evidence)}
    ${(f.evidence.cut_these || f.evidence.examples) ? `<h3>Imports to remove</h3><div class="imports">${(f.evidence.cut_these || f.evidence.examples).map((e) => `<div>${esc(e.split(" -> ").map((p) => short(p)).join(" imports "))}</div>`).join("")}</div>` : ""}`;
  (["cycle", "violation", "hidden_coupling", "unstable_dependency"].includes(f.type) && f.files.length) ? fileView(f) : highlightModules(f.modules);
}

function showSection(mod) {
  const s = S.sections[mod]; if (!s) return;
  const ids = Object.values(s.dimensions).flat();
  const files = S.metrics.filter((m) => m.module === mod).sort((a, b) => b.hotspot_score - a.hotspot_score).slice(0, 8);
  $("#detail").innerHTML = `<h2>${esc(short(mod, 2))}</h2><p class="path">${esc(mod)}</p>
    <table><tr><td>Files</td><td>${s.files}</td></tr><tr><td>Lines of code</td><td>${s.nloc.toLocaleString()}</td></tr>
      <tr><td>Bug-fix commits</td><td>${s.bugfixes}</td></tr><tr><td>Instability</td><td>${s.instability}</td></tr>
      <tr><td>File changes before / after Mar 2025</td><td>${s.activity_before} / ${s.activity_after}</td></tr></table>
    <h3>By dimension</h3><table>${Object.entries(s.dimensions).map(([d, v]) =>
      `<tr><td>${dimTag(d)}</td><td>${v.length ? v.length + " finding" + (v.length > 1 ? "s" : "") : "Nothing flagged"}</td></tr>`).join("")}</table>
    <h3>Findings</h3>${ids.map((id) => S.byId[id]).filter(Boolean).map((f) =>
      `<a class="loc" href="#" data-id="${f.id}">${esc(f.title)}<span>${typeName(f.type)}, severity ${f.severity}</span></a>`).join("") || '<p class="hint">None.</p>'}
    <h3>Most active files</h3>${files.map((m) => `<a class="loc" href="#" data-file="${esc(m.path)}"><span class="p">${esc(short(m.path, 2))}</span>
      <span>${m.commits} commits, complexity ${m.ccn_total}</span></a>`).join("")}`;
  $("#detail").querySelectorAll("a[data-id]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); showFinding(S.byId[a.dataset.id]); }));
  $("#detail").querySelectorAll("a[data-file]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); showFile(a.dataset.file); }));
  highlightModules([mod]);
}

function showFile(path) {
  const m = S.metrics.find((x) => x.path === path);
  const fs = S.findings.filter((f) => f.files.includes(path));
  $("#detail").innerHTML = `<h2>${esc(short(path, 1))}</h2><p class="path">${esc(path)}</p>
    ${m ? `<h3>Metrics</h3><table>${["nloc", "functions", "ccn_total", "ccn_max", "commits", "bugfixes", "authors", "fan_in", "fan_out", "hotspot_score"]
      .map((k) => `<tr><td>${typeName(k)}</td><td>${esc(m[k])}</td></tr>`).join("")}</table>` : ""}
    <h3>Findings</h3>${fs.map((f) => `<a class="loc" href="#" data-id="${f.id}">${esc(f.title)}<span>${typeName(f.type)}</span></a>`).join("") || '<p class="hint">None.</p>'}
    ${ghLink({ path, start: m && +m.worst_fn_start > 0 ? +m.worst_fn_start : 1, end: m ? +m.worst_fn_end : 1, why: m && m.worst_fn ? "most complex function: " + m.worst_fn : "open file" })}`;
  $("#detail").querySelectorAll("a[data-id]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); showFinding(S.byId[a.dataset.id]); }));
}

init();