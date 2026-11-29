// "Repo structure" view: folder tree + zoomable treemap of every file, with a short explanation per file.
// Uses S, esc, short, typeName, dimTag, DIM_OF, showFinding, overview and cy from app.js.
(() => {
  const T = { repo: null, root: null, zoom: null, sel: null, open: new Set(), color: "kind", all: false, token: 0, drawnFor: null };
  const LANG_COLORS = { Java: "#2a78d6", TypeScript: "#eb6834", Python: "#1baf7a", Go: "#eda100" };   // fixed per language
  const OTHER = "#C9CFD7", NONE = "#DDE2E8";
  const RED = ["#E4E8ED", "#F3C9BF", "#E58C78", "#C8463A", "#8E1F1F"], BLUE = ["#E4E8ED", "#BFD6F2", "#7FAFE3", "#2a78d6", "#154A8C"];
  const MODES = {
    kind: { label: "Language" },
    findings: { label: "Findings", ramp: RED, steps: [1, 2, 3, 5], value: (f) => f.findings.length },
    bugs: { label: "Bug fixes", ramp: RED, steps: [1, 3, 6, 10], value: (f) => +f.m.bugfixes },
    commits: { label: "Change frequency (commits)", ramp: BLUE, steps: [1, 10, 25, 50], value: (f) => +f.m.commits },
  };
  const el = (id) => document.getElementById(id);
  const num = (n) => (+n || 0).toLocaleString("en-US");
  const count = (n, one) => `${num(n)} ${one}${n === 1 ? "" : "s"}`;
  const isOn = () => document.body.classList.contains("structure");

  // ---------------------------------------------------------- page
  document.querySelector("main").insertAdjacentHTML("beforeend", `
    <aside id="stree-panel" aria-label="Folder tree">
      <div class="s-mode"><button data-smode="map">Map</button><button data-smode="flow">Flow</button></div>
      <div class="s-search"><input id="sq" type="search" placeholder="Search files" aria-label="Search files"></div>
      <div id="stree"></div>
    </aside>
    <section id="scenter">
      <div id="sbar">
        <nav id="scrumbs" aria-label="Current folder"></nav>
        <label>Color by <select id="scolor">${Object.entries(MODES).map(([k, m]) => `<option value="${k}">${m.label}</option>`).join("")}</select></label>
        <label><input type="checkbox" id="sall"> Show all files (tests, config, docs)</label>
      </div>
      <div id="smap"></div>
      <div id="slegend"></div>
    </section>
    <aside id="sdetail"></aside>`);
  document.body.insertAdjacentHTML("beforeend", `<div id="stip" role="tooltip" hidden></div>`);

  // ---------------------------------------------------------- data
  // app.js loads a repo's data on its own; wait until it holds the repo we want
  async function reviewData(repo) {
    for (let i = 0; i < 600; i++) {
      if (S.repo === repo && S.meta && S.meta.repo === repo && S.metrics && S.graph) return;
      await new Promise((r) => setTimeout(r, 50));
    }
    throw new Error("The analysis data could not be loaded.");
  }

  async function load() {
    const repo = el("repo").value, token = ++T.token;
    if (!repo) return setTimeout(() => token === T.token && isOn() && load(), 100);   // app.js is still filling the dropdown
    if (T.repo === repo) { render(); return emit("loaded", repo); }
    T.root = null; hideTip();
    message("Loading…"); emit("loading", repo);
    try {
      const [data] = await Promise.all([fetch(`${BASE}${encodeURIComponent(repo)}/structure.json`).then((r) => (r.ok ? r.json() : null)), reviewData(repo)]);
      if (token !== T.token) return;
      if (!data) {
        T.repo = null;
        return fail(`No structure data for ${esc(repo)} yet. Run the analysis again, or only this step: <code>python src/structure.py ${esc(repo)}</code>`);
      }
      build(data);
      Object.assign(T, { repo, zoom: null, sel: null, open: new Set([""]) });
      el("sq").value = "";
      render();
      emit("loaded", repo);
    } catch (e) {
      if (token === T.token) { T.repo = null; fail(esc(e.message)); }
    }
  }

  const emit = (name, detail) => window.dispatchEvent(new CustomEvent("structure:" + name, { detail }));
  function fail(html) { message(html); emit("failed", html); }
  function message(html) {
    el("stree").innerHTML = ""; el("scrumbs").innerHTML = ""; el("slegend").innerHTML = ""; el("sdetail").innerHTML = "";
    el("smap").innerHTML = `<p class="s-note">${html}</p>`;
  }

  function build(data) {
    const metrics = new Map(S.metrics.map((m) => [m.path, m])), findings = new Map();
    for (const f of S.findings) for (const p of f.files) { if (!findings.has(p)) findings.set(p, []); findings.get(p).push(f); }
    T.sha = data.head_sha;
    T.files = new Map();
    for (const d of data.files) {
      const m = metrics.get(d.p);
      T.files.set(d.p, { path: d.p, name: d.p.split("/").pop(), lines: d.n, kind: d.k, text: d.t, source: d.s, m, findings: findings.get(d.p) || [],
        size: Math.max(1, m ? +m.nloc : d.n) });
    }
    T.out = new Map(); T.in = new Map();
    const push = (map, k, v) => (map.has(k) ? map.get(k).push(v) : map.set(k, [v]));
    for (const e of S.graph.edges) { push(T.out, e.source, e.target); push(T.in, e.target, e.source); }
    buildTree();
  }

  // folders with a single subfolder and no files are merged into one entry: src/main/java/...
  function buildTree() {
    const root = { path: "", name: T.repo || el("repo").value, dirs: new Map(), files: [] };
    for (const f of T.files.values()) {
      if (!T.all && !f.m) continue;
      let d = root;
      const parts = f.path.split("/").slice(0, -1);
      parts.forEach((p, i) => {
        if (!d.dirs.has(p)) d.dirs.set(p, { path: parts.slice(0, i + 1).join("/"), name: p, dirs: new Map(), files: [] });
        d = d.dirs.get(p);
      });
      d.files.push(f);
    }
    T.dirs = new Map();
    const finish = (d, parent) => {
      if (parent) while (d.dirs.size === 1 && !d.files.length) {
        const c = [...d.dirs.values()][0];
        d = { ...c, name: d.name + "/" + c.name };
      }
      d.parent = parent; d.isDir = true;
      d.dirs = [...d.dirs.values()].map((c) => finish(c, d)).sort((a, b) => a.name.localeCompare(b.name));
      d.files.sort((a, b) => a.name.localeCompare(b.name));
      d.size = d.files.reduce((s, f) => s + f.size, 0) + d.dirs.reduce((s, c) => s + c.size, 0);
      d.count = d.files.length + d.dirs.reduce((s, c) => s + c.count, 0);
      d.findings = new Set([...d.files.flatMap((f) => f.findings), ...d.dirs.flatMap((c) => [...c.findings])]);
      T.dirs.set(d.path, d);
      return d;
    };
    T.root = finish(root, null);
  }

  const dirOf = (path) => {                                  // nearest folder that exists as an entry
    let p = path;
    while (p && !T.dirs.has(p)) p = p.includes("/") ? p.slice(0, p.lastIndexOf("/")) : "";
    return T.dirs.get(p) || T.root;
  };
  const chain = (d) => { const out = []; for (; d; d = d.parent) out.unshift(d); return out; };
  const current = () => (T.zoom !== null && T.dirs.get(T.zoom)) || T.root;

  // ---------------------------------------------------------- colors
  function colorOf(f) {
    if (T.color === "kind") return LANG_COLORS[f.kind] || OTHER;
    if (!f.m) return NONE;
    const mode = MODES[T.color], v = mode.value(f);
    return mode.ramp[mode.steps.filter((s) => v >= s).length];
  }
  function inkOn(hex) {
    const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
    const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    return 1.05 / (l + 0.05) > (l + 0.05) / 0.0664 ? "#FFFFFF" : "#1B2330";      // the one with more contrast
  }
  function legend() {
    const key = (c, t) => `<span><i style="background:${c}"></i>${t}</span>`;
    let html;
    if (T.color === "kind") {
      const kinds = new Set([...T.files.values()].filter((f) => T.all || f.m).map((f) => f.kind));
      html = Object.keys(LANG_COLORS).filter((k) => kinds.has(k)).map((k) => key(LANG_COLORS[k], k)).join("") +
        ([...kinds].some((k) => !LANG_COLORS[k]) ? key(OTHER, "Other") : "");
    } else {
      const { ramp, steps } = MODES[T.color], lo = [0, ...steps];
      html = ramp.map((c, i) => key(c, i === 4 ? lo[4] + " or more" : lo[i + 1] - 1 > lo[i] ? `${lo[i]}–${lo[i + 1] - 1}` : lo[i])).join("") +
        (T.all ? key(NONE, "Not analysed") : "");
    }
    el("slegend").innerHTML = html + "<span>Size: lines of code</span>";
  }

  // ---------------------------------------------------------- treemap (squarified)
  function squarify(items, x, y, w, h) {
    const total = items.reduce((s, i) => s + i.size, 0), out = [];
    if (!total || w <= 0 || h <= 0) return out;
    const k = (w * h) / total;
    const list = items.map((i) => ({ i, a: i.size * k })).sort((p, q) => q.a - p.a);
    let row = [], sum = 0;
    const worst = (max, min, s, side) => Math.max((side * side * max) / (s * s), (s * s) / (side * side * min));
    const place = () => {
      const side = Math.min(w, h), t = sum / side;
      let o = 0;
      for (const r of row) {
        const l = r.a / t;
        out.push(w >= h ? [r.i, x, y + o, t, l] : [r.i, x + o, y, l, t]);
        o += l;
      }
      if (w >= h) { x += t; w -= t; } else { y += t; h -= t; }
      row = []; sum = 0;
    };
    for (const r of list) {
      const side = Math.min(w, h);
      if (row.length && worst(row[0].a, r.a, sum + r.a, side) > worst(row[0].a, row[row.length - 1].a, sum, side)) place();
      row.push(r); sum += r.a;
    }
    if (row.length) place();
    return out;
  }

  function drawMap() {
    const box = el("smap"), W = box.clientWidth, H = box.clientHeight, html = [];
    if (!W || !H) return;
    const GAP = 0.5, HEAD = 17;
    const pos = (x, y, w, h) => `left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;width:${w.toFixed(1)}px;height:${h.toFixed(1)}px`;
    const put = (d, x, y, w, h, depth) => {
      for (const [n, x0, y0, w0, h0] of squarify([...d.dirs, ...d.files], x, y, w, h)) {
        const nx = x0 + GAP, ny = y0 + GAP, nw = w0 - 2 * GAP, nh = h0 - 2 * GAP;
        if (nw < 1 || nh < 1) continue;
        if (n.isDir) {
          const head = nw >= 46 && nh >= 32 ? HEAD : 0;       // small folders: files only, no name
          html.push(`<div class="s-dir ${depth % 2 ? "d1" : ""}" data-d="${esc(n.path)}" style="${pos(nx, ny, nw, nh)}">${head ? `<b>${esc(n.name)}</b>` : ""}</div>`);
          const pad = head ? 2 : 1;
          put(n, nx + pad, ny + (head || pad), nw - 2 * pad, nh - (head || pad) - pad, depth + 1);
        } else {
          const c = colorOf(n);
          html.push(`<div class="s-file ${T.sel === n.path ? "sel" : ""}" data-f="${esc(n.path)}" style="${pos(nx, ny, nw, nh)};background:${c};color:${inkOn(c)}${nw < 34 || nh < 16 ? ";padding:0" : ""}">${nw >= 34 && nh >= 16 ? esc(n.name) : ""}</div>`);
        }
      }
    };
    const root = current();
    put(root, 0, 0, W, H, 0);
    box.innerHTML = html.join("") || '<p class="s-note">No files in this folder.</p>';
    el("scrumbs").innerHTML = chain(root).map((d, i, a) => `${i ? "<span>/</span>" : ""}<button data-d="${esc(d.path)}" ${i === a.length - 1 ? "disabled" : ""}>${esc(d.name)}</button>`).join("") +
      `<span style="margin-left:auto">${count(root.count, "file")}, ${num(root.size)} lines</span>`;
    legend();
  }

  // ---------------------------------------------------------- tree
  function drawTree() {
    const q = el("sq").value.trim().toLowerCase(), box = el("stree"), top = box.scrollTop;
    if (q) {
      const hits = [...T.files.values()].filter((f) => f.path.toLowerCase().includes(q));
      hits.sort((a, b) => b.name.toLowerCase().includes(q) - a.name.toLowerCase().includes(q) || b.size - a.size);
      box.innerHTML = `<p class="s-note">${count(hits.length, "file")}${hits.length > 200 ? ", showing 200" : ""}</p>` + hits.slice(0, 200).map((f) =>
        `<button class="s-row hit ${T.sel === f.path ? "sel" : ""}" data-f="${esc(f.path)}">${esc(f.name)}<small>${esc(f.path)}</small></button>`).join("");
      return;
    }
    const html = [];
    const row = (d, depth) => {
      const open = T.open.has(d.path);
      html.push(`<button class="s-row ${d === current() ? "sel" : ""}" data-d="${esc(d.path)}" aria-expanded="${open}" style="padding-left:${12 + depth * 14}px"><span class="tw">${open ? "▼" : "▶"}</span><span class="nm">${esc(d.name)}</span><span class="ct">${num(d.count)}</span></button>`);
      if (!open) return;
      d.dirs.forEach((c) => row(c, depth + 1));
      d.files.forEach((f) => html.push(`<button class="s-row ${T.sel === f.path ? "sel" : ""}" data-f="${esc(f.path)}" style="padding-left:${12 + (depth + 1) * 14}px"><span class="tw"></span><span class="dot" style="background:${LANG_COLORS[f.kind] || OTHER}"></span><span class="nm">${esc(f.name)}</span></button>`));
    };
    row(T.root, 0);
    box.innerHTML = html.join("");
    box.scrollTop = top;
  }
  const keepFocus = (draw) => {                              // redrawing must not drop keyboard focus
    const a = document.activeElement, { f, d } = (a && a.dataset) || {}, inTree = a && el("stree").contains(a);
    draw();
    if (inTree) [...el("stree").children].find((x) => (f !== undefined && x.dataset.f === f) || (d !== undefined && x.dataset.d === d))?.focus({ preventScroll: true });
  };
  function render() {
    if (!T.root) return;
    keepFocus(drawTree); drawMap();
    T.sel ? fileDetail(T.files.get(T.sel)) : folderDetail(current());
  }

  function selectDir(path, toggle) {
    const d = T.dirs.get(path); if (!d) return;
    if (toggle && T.open.has(path) && current() === d) T.open.delete(path);
    else chain(d).forEach((x) => T.open.add(x.path));
    T.zoom = path; T.sel = null; hideTip(); render();
    el("sdetail").scrollTop = 0;
  }
  function selectFile(path) {
    const f = T.files.get(path); if (!f) return;
    if (!f.m && !T.all) { T.all = true; el("sall").checked = true; buildTree(); }
    const d = dirOf(path.split("/").slice(0, -1).join("/"));
    chain(d).forEach((x) => T.open.add(x.path));
    if (!chain(d).includes(current())) T.zoom = d.path;
    T.sel = path; hideTip(); render();
    const tile = [...el("smap").children].find((x) => x.dataset.f === path);
    if (!tile) { T.zoom = d.path; render(); }               // too small to see from here: go into its folder
    el("sdetail").scrollTop = 0;
    document.querySelector("#stree .s-row.sel[data-f]")?.scrollIntoView({ block: "nearest" });
  }

  // ---------------------------------------------------------- right panel
  const findingLinks = (fs) => fs.map((f) => `<a class="loc" href="#" data-finding="${esc(f.id)}">${esc(f.title)}<span>${typeName(f.type)}</span></a>`).join("");
  function nodeLinks(ids) {
    return ids.slice(0, 15).map((id) => T.files.has(id) ? `<a class="loc" href="#" data-f="${esc(id)}"><span class="p">${esc(short(id))}</span></a>`
      : T.dirs.has(id) ? `<a class="loc" href="#" data-d="${esc(id)}"><span class="p">${esc(short(id))}</span></a>`
      : `<div class="loc">${esc(short(id))}</div>`).join("") + (ids.length > 15 ? `<p class="hint">and ${ids.length - 15} more</p>` : "") || '<p class="hint">None found.</p>';
  }
  function fileDetail(f) {
    const node = f.m && f.m.graph_node, pkg = node && node !== f.path;
    const url = `${S.meta.web_url}/blob/${T.sha}/${f.path.split("/").map(encodeURIComponent).join("/")}`;
    const rows = f.m ? ["nloc", "functions", "ccn_total", "ccn_max", "commits", "bugfixes", "authors"].map((k) => [typeName(k), num(f.m[k])]) : [["Lines", num(f.lines)]];
    el("sdetail").innerHTML = `<h2>${esc(f.name)}</h2><p class="path">${esc(f.path)}</p>
      <div class="explain"><p class="lead">${esc(f.text)}</p><p class="src">Source: ${esc(f.source)}</p></div>
      <a target="_blank" rel="noopener" href="${esc(url)}">Open on GitHub</a>
      <h3>Metrics</h3><table><tr><td>Type</td><td>${esc(f.kind)}</td></tr>${rows.map(([k, v]) => `<tr><td>${esc(k)}</td><td>${v}</td></tr>`).join("")}</table>
      ${f.m ? `<h3>Findings</h3>${findingLinks(f.findings) || '<p class="hint">None.</p>'}
      ${node ? `<h3>${pkg ? "Package imports" : "Uses"} (${(T.out.get(node) || []).length})</h3>${nodeLinks(T.out.get(node) || [])}
      <h3>${pkg ? "Package imported by" : "Used by"} (${(T.in.get(node) || []).length})</h3>${nodeLinks(T.in.get(node) || [])}` : ""}` : '<p class="hint">This file is outside the analysed source code, so it has no findings or dependencies.</p>'}`;
  }
  function folderDetail(d) {
    const kinds = {};
    const walk = (x) => { x.files.forEach((f) => (kinds[f.kind] = (kinds[f.kind] || 0) + 1)); x.dirs.forEach(walk); };
    walk(d);
    const fs = [...d.findings].sort((a, b) => b.severity - a.severity);
    const biggest = [...d.files].sort((a, b) => b.size - a.size).slice(0, 8);
    el("sdetail").innerHTML = `<h2>${esc(d.name)}</h2>${d.path ? `<p class="path">${esc(d.path)}</p>` : `<p class="hint">Each box is a folder and each colored tile is a file. Move the mouse over a file for a short explanation, click it for details, or click a folder to zoom in.</p>`}
      <table><tr><td>Files</td><td>${num(d.count)}</td></tr><tr><td>Lines of code</td><td>${num(d.size)}</td></tr><tr><td>Findings involving it</td><td>${num(fs.length)}</td></tr></table>
      <h3>File types</h3><table>${Object.entries(kinds).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => `<tr><td>${esc(k)}</td><td>${num(n)}</td></tr>`).join("")}</table>
      ${biggest.length ? `<h3>Largest files here</h3>${biggest.map((f) => `<a class="loc" href="#" data-f="${esc(f.path)}"><span class="p">${esc(f.name)}</span><span>${count(f.size, "line")}</span></a>`).join("")}` : ""}
      ${fs.length ? `<h3>Findings</h3>${findingLinks(fs.slice(0, 10))}` : ""}`;
  }

  // ---------------------------------------------------------- hover
  const firstSentence = (t) => { const m = /^.{30,}?[.!?](?=\s+[A-Z])/.exec(t); const s = m ? m[0] : t; return s.length > 220 ? s.slice(0, 220) + " …" : s; };
  function showTip(e, t) {
    let html;
    if (t.dataset.f !== undefined) {
      const f = T.files.get(t.dataset.f); if (!f) return;
      const facts = [count(f.size, "line")];
      if (f.m) facts.push(count(+f.m.commits, "commit"), count(+f.m.bugfixes, "bug fix").replace("fixs", "fixes"), count(f.findings.length, "finding"));
      html = `<b>${esc(f.name)}</b><p>${esc(firstSentence(f.text))}</p><p class="m">${facts.join(" · ")}</p>`;
    } else {
      const d = T.dirs.get(t.dataset.d); if (!d) return;
      html = `<b>${esc(d.name)}</b><p class="m">${count(d.count, "file")} · ${count(d.size, "line")} · ${count(d.findings.size, "finding")}</p>`;
    }
    const tip = el("stip");
    tip.innerHTML = html; tip.hidden = false;
    placeTip(e.clientX, e.clientY);
  }
  function placeTip(x, y) {
    const tip = el("stip"), w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, x + 16 + w > innerWidth ? x - w - 12 : x + 16) + "px";
    tip.style.top = Math.max(8, y + 16 + h > innerHeight ? y - h - 12 : y + 16) + "px";
  }
  function hideTip() { el("stip").hidden = true; }

  // ---------------------------------------------------------- events
  const target = (e) => e.target.closest && e.target.closest("[data-f],[data-d]");
  for (const id of ["smap", "stree", "scrumbs", "sdetail"]) {
    el(id).addEventListener("click", (e) => {
      const find = e.target.closest("[data-finding]");
      if (find) { e.preventDefault(); const f = S.byId[find.dataset.finding]; setView("review"); if (f) showFinding(f); return; }
      const t = target(e); if (!t || t.disabled) return;
      if (t.tagName === "A") e.preventDefault();
      t.dataset.f !== undefined ? selectFile(t.dataset.f) : selectDir(t.dataset.d, id === "stree");
    });
  }
  for (const id of ["smap", "stree"]) {
    el(id).addEventListener("mouseover", (e) => { const t = target(e); t ? showTip(e, t) : hideTip(); });
    el(id).addEventListener("mousemove", (e) => { if (!el("stip").hidden) placeTip(e.clientX, e.clientY); });
    el(id).addEventListener("mouseleave", hideTip);
    el(id).addEventListener("scroll", hideTip);
  }
  el("stree").addEventListener("focusin", (e) => {           // keyboard users get the explanation too
    const t = target(e); if (!t || !t.matches(":focus-visible")) return;
    const r = t.getBoundingClientRect(); showTip({ clientX: r.left + 40, clientY: r.bottom }, t);
  });
  el("stree").addEventListener("focusout", hideTip);
  let timer;
  el("sq").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => T.root && drawTree(), 120); });
  el("scolor").addEventListener("change", (e) => { T.color = e.target.value; if (T.root) drawMap(); });
  el("sall").addEventListener("change", (e) => {
    T.all = e.target.checked; if (!T.root) return;
    buildTree();
    if (T.sel && !T.all && !T.files.get(T.sel).m) T.sel = null;
    if (T.zoom !== null) { const d = dirOf(T.zoom); T.zoom = d.path; chain(d).forEach((x) => T.open.add(x.path)); }
    render();
  });
  new ResizeObserver(() => { if (isOn() && T.root) drawMap(); }).observe(el("smap"));

  // ---------------------------------------------------------- switching views
  function setView(v) {
    const on = v === "structure", was = isOn();
    document.querySelectorAll("#views button").forEach((b) => { b.classList.toggle("active", b.dataset.view === v); b.setAttribute("aria-pressed", b.dataset.view === v); });
    document.body.classList.toggle("structure", on);
    hideTip();
    history.replaceState(null, "", on ? "#structure" : location.pathname + location.search);
    if (on) load();
    else if (was && S.report) overview();                    // the module graph may have been laid out while hidden
  }
  document.querySelectorAll("#views button").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
  el("repo").addEventListener("change", () => { if (isOn()) load(); });
  const startFlow = location.hash === "#flow";
  setView(startFlow || location.hash === "#structure" ? "structure" : "review");
  // a chip in the header opens the review list
  el("counts").addEventListener("click", (e) => { if (isOn() && e.target.closest(".chip")) setView("review"); });
  // flow.js adds the Flow mode on top of this view
  window.Structure = { T, el, num, count, fileDetail, selectFile, firstSentence, placeTip, hideTip, startFlow, folderDetail: () => folderDetail(current()) };
  const css = document.createElement("link"); css.rel = "stylesheet"; css.href = "flow.css";
  const js = document.createElement("script"); js.src = "flow.js";
  document.head.append(css, js);
})();
