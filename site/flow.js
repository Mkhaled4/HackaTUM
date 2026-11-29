// Flow mode of "Repo structure": the layers of the code base, and the calls behind one REST endpoint.
(() => {
  const { T, el, num, count, fileDetail, firstSentence, placeTip, hideTip } = window.Structure;
  const F = { repo: null, data: null, token: 0, view: null, ep: null, levels: 3, open: new Map(), sel: null };
  const LANES = [["web", "Web", "#2a78d6"], ["service", "Services", "#eb6834"], ["repository", "Repositories", "#1baf7a"], ["other", "Other code", "#9AA5B1"]];
  const COLORS = { web: "#2a78d6", service: "#eb6834", repository: "#1baf7a", domain: "#9AA5B1", routes: "#2a78d6", component: "#eb6834", fe_service: "#1baf7a" };
  const MAX_NODES = 300, AUTO_NODES = 60;
  const on = () => document.body.classList.contains("flow");
  const cut = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
  const fold = (f) => f.split("/").pop();

  document.querySelector("main").insertAdjacentHTML("beforeend", `
    <aside id="fleft" aria-label="Flows">
      <div class="s-mode"><button data-smode="map">Map</button><button data-smode="flow">Flow</button></div>
      <div class="s-search"><input id="fq" type="search" placeholder="Search endpoints" aria-label="Search endpoints"></div>
      <div id="flist"></div>
    </aside>
    <section id="fcenter"><div id="fbar"></div><div id="fchart"></div><div id="fnote"></div></section>`);

  // ---------------------------------------------------------- loading
  function message(html) {
    el("flist").innerHTML = el("fbar").innerHTML = el("fnote").innerHTML = "";
    el("fchart").innerHTML = `<p class="s-note">${html}</p>`;
  }
  async function load() {
    if (!on() || !T.root) return;
    const repo = T.repo, token = ++F.token;
    if (F.repo === repo) return show();
    message("Loading…"); el("sdetail").innerHTML = "";
    let data = null, error = "";
    try { data = await fetch(`${BASE}${encodeURIComponent(repo)}/flow.json`).then((r) => (r.ok ? r.json() : null)); } catch (e) { error = e.message; }
    if (token !== F.token || !on()) return;
    if (!data) return message(error ? esc(error) : `No flow data for ${esc(repo)} yet. Run <code>python src/structure.py ${esc(repo)}</code>`);
    Object.assign(F, { repo, data, view: "layers", ep: null, sel: null });
    el("fq").value = "";
    const at = new Map();
    data.parts.forEach((p, i) => p.layers.forEach((l, j) => l.files.forEach((f) => at.set(f, i + ":" + j))));
    F.links = new Map();                                     // "part:from>part:to" -> imports
    for (const e of S.graph.edges) {
      const a = at.get(e.source), b = at.get(e.target);
      if (!a || !b || a === b || a.split(":")[0] !== b.split(":")[0]) continue;
      const k = a + ">" + b;
      F.links.has(k) ? F.links.get(k).push(e) : F.links.set(k, [e]);
    }
    show();
  }
  function show() {
    list();
    if (F.view === "endpoint") { endpoint(); return stepDetail(F.nodes.has(F.sel) ? F.sel : "start"); }
    layers();
    if (F.sel !== null) F.sel.includes(">") ? linkDetail(F.sel) : layerDetail(F.sel);
  }

  // ---------------------------------------------------------- left list
  function row(e, i) {
    const s = F.data.steps[e.s];
    return `<button class="f-ep ${F.ep === i && F.view === "endpoint" ? "sel" : ""}" data-ep="${i}"><span class="v">${esc(e.v)}</span><span class="u">${esc(e.u)}</span><small>${esc(s.c)}.${esc(s.m)}</small></button>`;
  }
  function list() {
    const E = F.data.endpoints, q = el("fq").value.trim().toLowerCase(), box = el("flist"), top = box.scrollTop;
    const focus = box.contains(document.activeElement) ? document.activeElement.dataset.ep ?? "over" : null;
    let html = `<button class="f-over ${F.view === "layers" ? "sel" : ""}" data-over="1">Layers overview</button>`;
    if (!E.length) html += `<h3>Endpoints</h3><p class="s-note">None found. Endpoint flows work for Java Spring repositories.</p>`;
    else if (q) {
      const words = q.split(/\s+/);
      const hits = E.map((e, i) => [e, i]).filter(([e]) => { const s = F.data.steps[e.s], t = `${e.v} ${e.u} ${s.c}.${s.m}`.toLowerCase(); return words.every((w) => t.includes(w)); });
      html += `<p class="s-note">${count(hits.length, "endpoint")}${hits.length > 200 ? ", showing 200" : ""}</p>` + hits.slice(0, 200).map(([e, i]) => row(e, i)).join("");
    } else {
      const by = new Map();
      E.forEach((e, i) => by.has(e.mod) ? by.get(e.mod).push(i) : by.set(e.mod, [i]));
      html += `<h3>${count(E.length, "endpoint")}</h3>` + [...by].map(([m, is]) =>
        `<details data-mod="${esc(m)}" ${(F.ep !== null && E[F.ep].mod === m) || (F.mods || new Set()).has(m) ? "open" : ""}><summary>${esc(fold(m))}<span>${is.length}</span></summary>${is.map((i) => row(E[i], i)).join("")}</details>`).join("");
    }
    box.innerHTML = html; box.scrollTop = top;
    if (focus !== null) (focus === "over" ? box.querySelector("[data-over]") : box.querySelector(`[data-ep="${focus}"]`))?.focus({ preventScroll: true });
  }

  // ---------------------------------------------------------- layers
  function layers() {
    const P = F.data.parts, W = 220, H = 76, GAP = 60, SIDE = 104, TOP = 44, COL = W + 2 * SIDE;
    const pos = (i, j) => ({ x: i * COL + SIDE, y: TOP + j * (H + GAP) });
    const rows = Math.max(1, ...P.map((p) => p.layers.length)), rest = P.some((p) => p.rest.length);
    const width = P.length * COL, height = TOP + rows * (H + GAP) + (rest ? 70 : 0);
    const max = Math.max(1, ...[...F.links.values()].map((l) => l.length));
    const thick = (n) => 1 + 5 * Math.sqrt(n / max);
    let svg = "", counts = "", back = 0, fwd = 0;
    for (const [k, edges] of F.links) {
      const [a, b] = k.split(">").map((s) => s.split(":").map(Number)), [i, j] = a, t = b[1], n = edges.length;
      const up = t < j, span = Math.abs(t - j), A = pos(i, j), B = pos(i, t);
      up ? (back += n) : (fwd += n);
      let d, tx, ty, anchor = "start";
      if (!up && span === 1) { const x = A.x + W / 2; d = `M${x},${A.y + H} V${B.y - 5}`; tx = x + 8; ty = A.y + H + GAP / 2 + 4; }
      else {
        const side = up ? -1 : 1, x = A.x + (up ? 0 : W), bend = side * (14 + span * 32), off = (span - 1) * 9;
        const y1 = A.y + H / 2 + (up ? -10 - off : 10 + off), y2 = B.y + H / 2 + (up ? 10 + off : -10 - off);
        d = `M${x},${y1} C${x + bend},${y1} ${x + bend},${y2} ${x + side * 5},${y2}`;
        tx = x + bend * 0.75; ty = (y1 + y2) / 2 + 4; anchor = "middle";
      }
      const la = P[i].layers[j].name, lb = P[i].layers[t].name;
      svg += `<g class="hit ${F.sel === k ? "sel" : ""}" data-link="${k}" tabindex="0" role="button" aria-label="${esc(`${la} to ${lb}: ${count(n, "import")}${up ? ", against the main direction" : ""}`)}">
        <path class="reach" d="${d}"/><path class="arrow ${up ? "back" : ""}" d="${d}" stroke-width="${thick(n).toFixed(1)}" marker-end="url(#${up ? "mb" : "mf"})"/></g>`;
      counts += `<text class="cnt ${up ? "back" : ""}" x="${tx}" y="${ty}" text-anchor="${anchor}" pointer-events="none">${num(n)}</text>`;
    }
    const fe = P.findIndex((p) => p.part === "frontend" && p.kind === "named"), be = P.findIndex((p) => p.part === "backend" && p.kind === "named" && p.layers[0].id === "web");
    const http = fe >= 0 && be >= 0 && P[fe].layers.some((l) => l.id === "fe_service");
    if (http) {
      const A = pos(fe, P[fe].layers.findIndex((l) => l.id === "fe_service")), B = pos(be, 0), x1 = A.x + W, y1 = A.y + H / 2 + 16, x2 = B.x - 5, y2 = B.y + H / 2 - 16;
      svg += `<path class="arrow http" d="M${x1},${y1} C${x1 + 130},${y1} ${x2 - 130},${y2} ${x2},${y2}" marker-end="url(#mf)"/><text class="mut cnt" x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 + 4}" text-anchor="middle">HTTP</text>`;
    }
    P.forEach((p, i) => {
      svg += `<text class="head" x="${pos(i, 0).x}" y="22">${esc(p.part === "frontend" ? "Frontend" : p.part === "backend" ? "Backend" : p.part)}</text>`;
      p.layers.forEach((l, j) => {
        const { x, y } = pos(i, j), c = COLORS[l.id] || "#9AA5B1";
        svg += `<g class="hit ${F.sel === i + ":" + j ? "sel" : ""}" data-layer="${i}:${j}" tabindex="0" role="button" aria-label="${esc(`${l.name}, ${count(l.files.length, "file")}`)}">
          <rect class="box" x="${x}" y="${y}" width="${W}" height="${H}" rx="6"/><rect x="${x}" y="${y}" width="5" height="${H}" rx="2" fill="${c}"/>
          <text class="head" x="${x + 16}" y="${y + 25}">${esc(cut(l.name, 28))}</text><text class="mut" x="${x + 16}" y="${y + 44}">${esc(l.about)}</text>
          <text class="mut" x="${x + 16}" y="${y + 62}">${count(l.files.length, p.language === "go" ? "package" : "file")}</text></g>`;
      });
      if (p.rest.length) {
        const { x } = pos(i, 0), y = TOP + p.layers.length * (H + GAP) - 8;
        svg += `<g class="hit ${F.sel === i + ":rest" ? "sel" : ""}" data-layer="${i}:rest" tabindex="0" role="button" aria-label="Supporting code, ${count(p.rest.length, "file")}"><rect class="box" x="${x}" y="${y}" width="${W}" height="46" rx="6" stroke-dasharray="4 3"/>
          <text class="head" x="${x + 16}" y="${y + 20}">Supporting code</text><text class="mut" x="${x + 16}" y="${y + 36}">${count(p.rest.length, "file")} outside the layers</text></g>`;
      }
    });
    const named = P.some((p) => p.kind === "named");
    el("fbar").innerHTML = `<h1>How the layers depend on each other</h1><span>${num(fwd)} imports follow the main direction, ${num(back)} go against it.</span>`;
    el("fnote").innerHTML = `Arrows count imports between files: what uses what, not what runs first. Red arrows go against the main direction.` +
      (http ? ` The dashed HTTP arrow is not counted.` : "") +
      (P.some((p) => p.kind === "modules") ? ` ${named ? "One part has" : "This repo has"} no layer names we recognise, so its modules are ordered by dependency: the first level depends most on the others.` : "");
    el("fchart").innerHTML = `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="margin:0 auto" role="group" aria-label="Layers">${defs()}${svg}${counts}</svg>`;
    fit(width, height, 0.7);
    if (F.sel === null) el("sdetail").innerHTML = `<h2>Layers overview</h2><p>Each box is a layer of the code. Arrows show how many imports go from one layer to another.</p><p class="hint">Click a layer to see its modules and main files, or an arrow to see the imports behind it. Pick an endpoint on the left to see the calls behind one request.</p>`;
  }
  function fit(width, height, min) {                         // shrink a little before scrolling sideways
    const z = Math.min(1, Math.max(min, (el("fchart").clientWidth - 40) / width)), svg = el("fchart").firstElementChild;
    svg.setAttribute("width", width * z); svg.setAttribute("height", height * z);
  }
  const defs = () => `<defs>${[["mf", "#8A95A3"], ["mb", "#C8322A"]].map(([id, c]) => `<marker id="${id}" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="${c}"/></marker>`).join("")}</defs>`;

  const fileLink = (p, extra) => T.files.has(p) ? `<a class="loc" href="#" data-f="${esc(p)}"><span class="p">${esc(short(p) || "root")}</span>${extra ? `<span>${extra}</span>` : ""}</a>` : `<div class="loc">${esc(short(p) || "root")}${extra ? `<span>${extra}</span>` : ""}</div>`;
  function layerDetail(id) {
    const [i, j] = id.split(":"), p = F.data.parts[i], l = j === "rest" ? { name: "Supporting code", about: "Code that belongs to none of the layers, such as data transfer objects, configuration and helpers.", files: p.rest } : p.layers[j];
    const deg = new Map(S.graph.nodes.map((n) => [n.id, n.fan_in])), mod = new Map(S.metrics.map((m) => [m.path, m.module])), by = {};
    for (const f of l.files) { const m = mod.get(f) || f; by[m] = (by[m] || 0) + 1; }
    el("sdetail").innerHTML = `<h2>${esc(l.name)}</h2><p>${esc(l.about)}</p>
      <table><tr><td>${p.language === "go" ? "Packages" : "Files"}</td><td>${num(l.files.length)}</td></tr></table>
      <h3>Modules</h3><table>${Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([m, n]) => `<tr><td>${esc(short(m) || "root")}</td><td>${num(n)}</td></tr>`).join("")}</table>
      <h3>Most used files</h3>${[...l.files].sort((a, b) => (deg.get(b) || 0) - (deg.get(a) || 0)).slice(0, 12).map((f) => fileLink(f, `used by ${count(deg.get(f) || 0, "file")}`)).join("")}`;
  }
  function linkDetail(k) {
    const [a, b] = k.split(">").map((s) => s.split(":").map(Number)), L = F.data.parts[a[0]].layers, up = b[1] < a[1], edges = F.links.get(k);
    const from = new Map();
    for (const e of edges) from.has(e.source) ? from.get(e.source).push(e.target) : from.set(e.source, [e.target]);
    const rows = [...from].sort((x, y) => y[1].length - x[1].length);
    el("sdetail").innerHTML = `<h2>${esc(L[a[1]].name)} → ${esc(L[b[1]].name)}</h2>
      <p>${count(edges.length, "import")} in ${count(rows.length, "file")}.${up ? " These go against the main direction." : ""}</p>
      <h3>${up ? "Files to look at" : "Files with the most imports"}</h3>${rows.slice(0, 30).map(([f, ts]) => fileLink(f, "uses " + esc(ts.slice(0, 3).map((t) => short(t, 1)).join(", ")) + (ts.length > 3 ? ` and ${ts.length - 3} more` : ""))).join("")}
      ${rows.length > 30 ? `<p class="hint">and ${rows.length - 30} more files</p>` : ""}`;
  }

  // ---------------------------------------------------------- endpoint chart
  // Rows = steps in code order (depth first); columns = layers. A method that appears again is not expanded twice.
  function expand(root, levels) {
    const steps = F.data.steps, out = [], seen = new Set();
    const go = (s, parent, no, depth, line) => {
      if (out.length >= MAX_NODES) return false;
      const key = no || "start", again = seen.has(s), kids = steps[s].to;
      const n = { s, parent, no, depth, line, again, key, kids: kids.length, open: false };
      out.push(n);
      if (again || !kids.length) return true;
      seen.add(s);
      n.open = F.open.has(key) ? F.open.get(key) : depth < levels;
      return !n.open || kids.every(([k, l], i) => go(k, n, (no ? no + "." : "") + (i + 1), depth + 1, l));
    };
    out.full = go(root, null, "", 0, 0);
    return out;
  }
  function autoLevels(root) {
    F.open = new Map();
    for (const l of [3, 2]) if (expand(root, l).length <= AUTO_NODES) return l;
    return 1;
  }
  function endpoint() {
    const e = F.data.endpoints[F.ep], steps = F.data.steps, nodes = expand(e.s, F.levels);
    const ROW = 56, BOX = 42, IND = 16, BW = 206, HEAD = 78, PAD = 12;
    const used = LANES.filter(([id]) => nodes.some((n) => steps[n.s].l === id));
    for (const n of nodes) {
      n.lane = steps[n.s].l; n.ind = 0;
      for (let p = n.parent; p; p = p.parent) if (p.lane === n.lane) n.ind++;
    }
    const laneX = {}; let x = 0;
    for (const [id] of used) {
      const w = BW + 2 * PAD + IND * Math.max(0, ...nodes.filter((n) => n.lane === id).map((n) => n.ind)) + 14;
      laneX[id] = [x, w]; x += w + 10;
    }
    const width = x, height = HEAD + nodes.length * ROW + 10;
    nodes.forEach((n, i) => { n.x = laneX[n.lane][0] + PAD + n.ind * IND; n.y = HEAD + i * ROW; });
    let svg = used.map(([id, name, c]) => `<rect class="lane" x="${laneX[id][0]}" y="0" width="${laneX[id][1]}" height="${height}" rx="6"/><rect x="${laneX[id][0] + PAD}" y="12" width="10" height="10" rx="2" fill="${c}"/><text class="head" x="${laneX[id][0] + PAD + 18}" y="21">${name}</text>`).join("");
    const first = nodes[0];
    svg += `<text class="mut" x="${first.x + 2}" y="54">Request arrives</text><path class="wire" d="M${first.x + 9},59 V${first.y - 3}" marker-end="url(#mf)"/>`;
    for (const n of nodes) if (n.parent) {                   // down from the caller, then across to the step
      const vx = n.parent.x + 9, y = n.y + BOX / 2, right = n.x > vx;
      svg += `<path class="wire" d="M${vx},${n.parent.y + BOX} V${y} H${right ? n.x - 2 : n.x + BW + 2}" marker-end="url(#mf)"/>`;
    }
    for (const n of nodes) {
      const s = steps[n.s], c = LANES.find(([id]) => id === s.l)[2], label = `${n.no ? "Step " + n.no + ": " : ""}${s.c}.${s.m}`;
      svg += `<g class="hit ${n.again ? "again" : ""} ${F.sel === n.key ? "sel" : ""}" data-step="${n.key}" tabindex="0" role="button" aria-label="${esc(label + (n.again ? ", shown above" : ""))}">
        <rect class="box" x="${n.x}" y="${n.y}" width="${BW}" height="${BOX}" rx="5"/><rect x="${n.x}" y="${n.y}" width="4" height="${BOX}" rx="2" fill="${c}"/>
        <text class="mut" x="${n.x + 13}" y="${n.y + 16}">${n.no ? n.no + "  " : ""}${esc(cut(s.c, 29 - n.no.length))}</text>
        <text class="meth" x="${n.x + 13}" y="${n.y + 33}">${esc(cut(s.m, n.again ? 14 : 24))}</text>${n.again ? `<text class="mut" x="${n.x + BW - 8}" y="${n.y + 33}" text-anchor="end">shown above</text>` : ""}</g>`;
      if (n.kids && !n.again) svg += `<g class="tog" data-tog="${n.key}" tabindex="0" role="button" aria-expanded="${n.open}" aria-label="${n.open ? "Collapse" : "Expand"} ${esc(label)}, ${count(n.kids, "call")}"><circle cx="${n.x + BW}" cy="${n.y + BOX / 2}" r="9"/><text x="${n.x + BW}" y="${n.y + BOX / 2 + 4.5}">${n.open ? "−" : "+"}</text></g>`;
    }
    F.nodes = new Map(nodes.map((n) => [n.key, n]));
    el("fbar").innerHTML = `<h1><code>${esc(e.v)}</code>${esc(e.u)}</h1><span>${count(nodes.length - 1, "step")} in ${count(new Set(nodes.map((n) => steps[n.s].f)).size, "file")}</span>
      <span class="f-levels">Levels of calls ${[1, 2, 3, 4].map((l) => `<button data-level="${l}" class="${F.levels === l ? "active" : ""}" aria-pressed="${F.levels === l}">${l}</button>`).join("")}</span>`;
    el("fnote").innerHTML = `Calls in the order they are written in the code. Conditions are not evaluated, so a step may be skipped at run time. Events, static helpers and some dynamic calls are missing.` +
      (nodes.full ? "" : ` Only the first ${MAX_NODES} steps are shown: choose fewer levels.`) + (nodes.length === 1 ? " No calls were found behind this endpoint." : "");
    const box = el("fchart"), at = [box.scrollLeft, box.scrollTop], a = document.activeElement, keep = box.contains(a) && { ...a.dataset };
    box.innerHTML = `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="group" aria-label="Calls behind ${esc(e.v + " " + e.u)}">${defs()}${svg}</svg>`;
    fit(width, height, 0.8);
    [box.scrollLeft, box.scrollTop] = at;
    if (keep) { const [k, v] = Object.entries(keep)[0] || []; if (k) box.querySelector(`[data-${k}="${v}"]`)?.focus({ preventScroll: true }); }
  }
  function stepDetail(key) {
    const n = F.nodes.get(key); if (!n) return;
    const s = F.data.steps[n.s], f = T.files.get(s.f), p = n.parent && F.data.steps[n.parent.s];
    const link = (file, a, b) => esc(`${S.meta.web_url}/blob/${F.data.head_sha}/${file.split("/").map(encodeURIComponent).join("/")}${a ? `#L${a}${b > a ? "-L" + b : ""}` : ""}`);
    if (f) fileDetail(f); else el("sdetail").innerHTML = "";
    el("sdetail").insertAdjacentHTML("afterbegin", `<h2>${esc(s.c)}.${esc(s.m)}</h2>
      <p class="hint">${n.no ? `Step ${n.no}, called by ` + `<a target="_blank" rel="noopener" href="${link(p.f, n.line, 0)}">${esc(p.c)} on line ${n.line}</a>` : "Entry point of this request"}${n.again ? ". Its own calls are shown further up." : ""}</p>
      <p><a target="_blank" rel="noopener" href="${link(s.f, s.a, s.b)}">${s.a ? `Open line${s.b > s.a ? `s ${s.a}–${s.b}` : " " + s.a} on GitHub` : "Open the file on GitHub"}</a></p>
      ${s.a ? "" : '<p class="hint">This method is provided by Spring Data, so it has no lines of its own.</p>'}
      ${fold(s.f).replace(/\.\w+$/, "") !== s.c ? `<p class="hint">Inherited from ${esc(fold(s.f))}.</p>` : ""}
      <h3 style="border-top:1px solid var(--rule);padding-top:16px">File</h3>`);
    el("sdetail").scrollTop = 0;
  }

  // ---------------------------------------------------------- events
  function pick(i) {
    F.view = "endpoint"; F.ep = i; F.sel = "start";
    F.levels = autoLevels(F.data.endpoints[i].s);
    el("fchart").scrollTo(0, 0); hideTip(); show();
  }
  function act(t) {
    const d = t.dataset;
    if (d.over) { F.view = "layers"; F.ep = null; F.sel = null; hideTip(); el("fchart").scrollTo(0, 0); show(); }
    else if (d.ep !== undefined) pick(+d.ep);
    else if (d.level) { F.levels = +d.level; F.open = new Map(); endpoint(); el("fbar").querySelector(`[data-level="${d.level}"]`).focus(); }
    else if (d.tog) { const n = F.nodes.get(d.tog); F.open.set(d.tog, !n.open); hideTip(); endpoint(); }
    else if (d.step) { F.sel = d.step; endpoint(); stepDetail(d.step); }
    else if (d.layer) { F.sel = d.layer; layers(); layerDetail(d.layer); el("fchart").querySelector(`[data-layer="${d.layer}"]`)?.focus({ preventScroll: true }); el("sdetail").scrollTop = 0; }
    else if (d.link) { F.sel = d.link; layers(); linkDetail(d.link); el("fchart").querySelector(`[data-link="${d.link}"]`)?.focus({ preventScroll: true }); el("sdetail").scrollTop = 0; }
  }
  const HIT = "[data-over],[data-ep],[data-level],[data-tog],[data-step],[data-layer],[data-link]";
  for (const id of ["flist", "fbar", "fchart"]) el(id).addEventListener("click", (e) => { const t = e.target.closest(HIT); if (t) act(t); });
  el("fchart").addEventListener("keydown", (e) => {
    const t = e.target.closest(HIT);
    if (t && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); act(t); }
  });
  function tip(e) {
    const t = e.target.closest("[data-step],[data-link],[data-layer]"); if (!t) return hideTip();
    let html;
    if (t.dataset.step) {
      const n = F.nodes.get(t.dataset.step), s = F.data.steps[n.s], f = T.files.get(s.f);
      html = `<b>${esc(s.c)}.${esc(s.m)}</b>${f ? `<p>${esc(firstSentence(f.text))}</p>` : ""}<p class="m">${s.a ? `${esc(fold(s.f))}, line ${s.a}` : "Provided by Spring Data"}</p>`;
    } else if (t.dataset.link) {
      const k = t.dataset.link, [a, b] = k.split(">").map((x) => x.split(":").map(Number)), L = F.data.parts[a[0]].layers;
      html = `<b>${esc(L[a[1]].name)} → ${esc(L[b[1]].name)}</b><p class="m">${count(F.links.get(k).length, "import")}${b[1] < a[1] ? ", against the main direction" : ""}</p>`;
    } else return hideTip();
    const box = el("stip"), r = t.getBoundingClientRect();
    box.innerHTML = html; box.hidden = false;
    placeTip(e.clientX ?? r.left + 40, e.clientY ?? r.bottom);
  }
  el("fchart").addEventListener("mouseover", tip);
  el("fchart").addEventListener("mousemove", (e) => { if (!el("stip").hidden) placeTip(e.clientX, e.clientY); });
  el("fchart").addEventListener("mouseleave", hideTip);
  el("fchart").addEventListener("scroll", hideTip);
  el("fchart").addEventListener("focusin", (e) => { if (e.target.matches(":focus-visible")) tip(e); });
  el("fchart").addEventListener("focusout", hideTip);
  let timer;
  el("fq").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => F.data && F.repo === T.repo && list(), 120); });
  el("flist").addEventListener("toggle", (e) => {
    const m = e.target.dataset.mod; if (!m) return;
    F.mods = F.mods || new Set(); e.target.open ? F.mods.add(m) : F.mods.delete(m);
  }, true);
  let wide = 0;
  new ResizeObserver(() => { const w = el("fchart").clientWidth; if (on() && F.data && F.repo === T.repo && w && Math.abs(w - wide) > 20) { wide = w; F.view === "layers" ? layers() : endpoint(); } }).observe(el("fchart"));

  // ---------------------------------------------------------- Map | Flow
  function mode(m) {
    document.body.classList.toggle("flow", m === "flow");
    document.querySelectorAll("[data-smode]").forEach((b) => { b.classList.toggle("active", b.dataset.smode === m); b.setAttribute("aria-pressed", b.dataset.smode === m); });
    hideTip();
    history.replaceState(null, "", m === "flow" ? "#flow" : "#structure");
    if (m === "flow") load();
    else if (T.root) T.sel ? fileDetail(T.files.get(T.sel)) : window.Structure.folderDetail();
  }
  document.querySelectorAll("[data-smode]").forEach((b) => b.addEventListener("click", () => mode(b.dataset.smode)));
  window.addEventListener("structure:loading", () => { F.token++; if (on()) message("Loading…"); });
  window.addEventListener("structure:failed", (e) => { if (on()) message(e.detail); });
  window.addEventListener("structure:loaded", () => { if (on()) { load(); history.replaceState(null, "", "#flow"); } });
  document.querySelectorAll("[data-smode]").forEach((b) => b.classList.toggle("active", b.dataset.smode === "map"));
  if (window.Structure.startFlow && document.body.classList.contains("structure")) mode("flow");
})();
