// "Learn" view (Reply: AI on Campus): the repo's quick wins as challenges.
// Challenge -> Action (fix on a branch) -> Feedback (python src/check_fix.py) -> Reflection -> Progress.
// Uses S, esc, short, changeList, showItem, overview from app.js. Reads exports/<repo>/learn.json if it exists.
(() => {
  const el = (id) => document.getElementById(id);
  const css = document.createElement("link"); css.rel = "stylesheet"; css.href = "learn.css"; document.head.append(css);

  const root = document.createElement("section"); root.id = "learn";
  document.querySelector("main").after(root);
  const btn = document.createElement("button"); btn.dataset.view = "learn"; btn.textContent = "Learn";
  el("views").append(btn);

  const L = { data: null, repo: null, token: 0 };
  const isOn = () => document.body.classList.contains("learn");
  const store = {                                   // reflections: per browser, never required
    get(k) { try { return localStorage.getItem(k) || ""; } catch { return ""; } },
    set(k, v) { try { localStorage.setItem(k, v); return true; } catch { return false; } },
  };
  const STATUS = { solved: "Solved", in_progress: "In progress", open: "Open", none: "Not checked yet" };

  // ---------------------------------------------------------- switching
  function enter() {
    if (document.body.classList.contains("structure")) document.querySelector('#views button[data-view="review"]').click();
    document.body.classList.add("learn");
    document.querySelectorAll("#views button").forEach((b) => { b.classList.toggle("active", b === btn); b.setAttribute("aria-pressed", b === btn); });
    history.replaceState(null, "", "#learn");
    load();
  }
  function leave() {
    if (!isOn()) return;
    document.body.classList.remove("learn");
    if (location.hash === "#learn") history.replaceState(null, "", location.pathname + location.search);
    if (S.report) requestAnimationFrame(() => overview());     // the graph was laid out while hidden
  }
  btn.addEventListener("click", enter);
  document.querySelectorAll('#views button:not([data-view="learn"])').forEach((b) => b.addEventListener("click", leave));
  el("repo").addEventListener("change", () => { if (isOn()) load(); });

  // ---------------------------------------------------------- data
  async function load() {
    const token = ++L.token, repo = el("repo").value;
    if (!repo || !S.report || S.repo !== repo) return setTimeout(() => token === L.token && isOn() && load(), 150);
    root.innerHTML = '<p class="hint lpad">Loading…</p>';
    const data = await fetch(`${BASE}${encodeURIComponent(repo)}/learn.json`, { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null)).catch(() => null);
    if (token !== L.token) return;
    L.data = data && data.base === S.meta.head_sha ? data : null;   // checks of an older analysis don't apply
    L.repo = repo;
    render();
  }

  // ---------------------------------------------------------- view
  const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40);
  function goal(it) {
    const e = (it.findings || []).flatMap((f) => f.evidence?.cut_these || f.evidence?.examples || [])[0];
    const mod = (p) => (S.metrics.find((m) => m.path === p) || {}).module || p.split("/").slice(0, -1).join("/");
    if (!e) return esc(it.title);
    const [s, t] = e.split(" -> ");
    return it.types?.includes("violation")
      ? `Remove the imports that break the rule “${esc(it.title.replace(/\s*\(\d+ imports?\)$/, ""))}”.`
      : `Make <b>${esc(short(mod(s), 2))}</b> independent of <b>${esc(short(mod(t), 2))}</b>, so the two modules no longer depend on each other.`;
  }
  function feedback(r) {
    if (!r) return "";
    const imp = r.imports.map((x) => `<li class="${x.state}">
        <span class="mark">${x.state === "removed" ? "✓" : x.state === "present" ? "✗" : "?"}</span>
        <span><span class="mono">${esc(short(x.source, 2))}</span> imports <span class="mono">${esc(short(x.target, 1))}</span>:
        ${x.state === "removed" ? esc(x.note) : x.state === "present" ? `still imported on line ${x.line_now}` : esc(x.note)}</span></li>`).join("");
    const warn = r.warnings.map((w) => `<li class="warn"><span class="mark">!</span><span>${esc(w.message)}<br><span class="mono small">${esc(short(w.path, 3))}: ${esc(w.code)}</span></span></li>`).join("");
    const latest = r.latest ? `<p class="hint small">Solved on <span class="mono">${esc(r.branch)}</span>. Your latest check (${esc(r.latest.branch)}) shows it ${esc(STATUS[r.latest.status].toLowerCase())}.</p>` : "";
    return `<div class="lfeed"><h3>Feedback <span class="hint small">branch <span class="mono">${esc(r.branch)}</span>, ${esc(new Date(r.checked_at).toLocaleString())}</span></h3>
      <ul>${imp}${warn}</ul>${latest}</div>`;
  }
  function reflection(it, r) {
    if (!r || r.status === "open") return "";
    const k = (q) => `learn:${L.repo}:${it.key}:${q}`;
    return `<div class="lrefl"><h3>Reflection</h3>
      <label>Why was this dependency a problem?<textarea data-k="${esc(k("why"))}" rows="2">${esc(store.get(k("why")))}</textarea></label>
      <label>Where did the code it needed go, and why there?<textarea data-k="${esc(k("where"))}" rows="2">${esc(store.get(k("where")))}</textarea></label>
      <p class="hint small saved" aria-live="polite"></p></div>`;
  }
  function card(it, i) {
    const r = L.data?.challenges?.[it.key], st = r ? r.status : "none";
    const n = (it.findings || []).flatMap((f) => f.evidence?.cut_these || f.evidence?.examples || []).length || it.locations?.length || 0;
    const branch = `fix-${slug(it.title)}`;
    const cmd = `git checkout -b ${branch}\n# edit the lines above, then commit\npython src/check_fix.py ${L.repo} ${branch}`;
    return `<article class="lcard ${st}" data-i="${i}">
      <div class="lcard-head"><span class="lnum">${i + 1}</span><h2>${esc(it.title)}</h2><span class="lstatus ${st}">${STATUS[st]}</span></div>
      <p class="lgoal">${goal(it)}</p>
      <p class="hint small">${n} import${n === 1 ? "" : "s"} to remove${r ? ` · ${r.removed} of ${r.total} done` : ""}</p>
      <details ${st === "solved" ? "" : "open"}><summary>What to change</summary>${changeList(it.locations)}</details>
      <div class="lact"><h3>Your fix</h3><pre class="mono">${esc(cmd)}</pre><button class="lcopy" data-cmd="${esc(cmd)}">Copy commands</button>
        <button class="lgraph">Show in graph</button></div>
      ${feedback(r)}${reflection(it, r)}
    </article>`;
  }
  function render() {
    const wins = S.report.quick_wins || [];
    const solved = wins.filter((w) => L.data?.challenges?.[w.key]?.status === "solved").length;
    const pct = wins.length ? Math.round((100 * solved) / wins.length) : 0;
    root.innerHTML = `<div class="lwrap">
      <div class="lhead"><div><p class="leyebrow">Learn with real code</p>
        <h1>Fix a quick win in ${esc(L.repo)}</h1>
        <p class="lintro">Each challenge is a real dependency cycle in this codebase that you can break by removing a few imports. Fix it on your own branch, then let Blueprint check it.</p></div>
        <div class="lprog"><p><b>${solved}</b> of ${wins.length} solved</p><div class="lbar" role="img" aria-label="${solved} of ${wins.length} challenges solved"><i style="width:${pct}%"></i></div>
        ${L.data ? "" : '<p class="hint small">No checks yet for this analysis.</p>'}</div></div>
      <ol class="lsteps"><li><b>Challenge</b>pick a quick win</li><li><b>Action</b>fix it on your branch</li><li><b>Feedback</b>run the check</li><li><b>Reflection</b>answer two questions</li><li><b>Progress</b>watch the count go up</li></ol>
      <div class="lcards">${wins.map(card).join("") || '<p class="hint">This analysis has no quick wins. Try another repository.</p>'}</div></div>`;
    root.querySelectorAll(".lcopy").forEach((b) => (b.onclick = () => {
      navigator.clipboard?.writeText(b.dataset.cmd).then(() => { b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy commands"), 1500); }).catch(() => {});
    }));
    root.querySelectorAll(".lgraph").forEach((b) => (b.onclick = () => {
      const it = wins[+b.closest(".lcard").dataset.i];
      document.querySelector('#views button[data-view="review"]').click();
      setTimeout(() => showItem(it), 50);
    }));
    root.querySelectorAll("textarea[data-k]").forEach((t) => (t.oninput = () => {
      const ok = store.set(t.dataset.k, t.value);
      t.closest(".lrefl").querySelector(".saved").textContent = ok ? "Saved in this browser." : "Could not save in this browser.";
    }));
  }

  if (location.hash === "#learn") enter();
})();