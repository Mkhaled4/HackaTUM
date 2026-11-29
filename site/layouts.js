// Layout selector for the module graph in Review. Only changes where modules are placed and how they are labelled;
// "Network" is the original layout. Works on top of app.js: it wraps draw() for the module overview.
(() => {
  const W_CELL = 112, H_CELL = 58, FONT = 11;
  const flagged = (id) => (S.sections[id] || {}).flagged || 0;
  const LAYOUTS = {
    network: ["Network", "Connected modules are close together"],
    spread: ["Network, spread out", "As Network, with more space between modules"],
    grid: ["Grid", "Most findings first, from left to right"],
    sides: ["Frontend and backend", "One block per part, most findings on top"],
    order: ["Dependency order", "Top uses others, bottom is used"],
    circle: ["Circle", "Grouped by frontend and backend"],
    rings: ["Rings", "Most findings in the center"],
  };
  let choice = "network";
  try { const c = localStorage.getItem("graph-layout"); if (LAYOUTS[c]) choice = c; } catch (e) { /* storage blocked */ }

  // softer lines for the other layouts; placed before .dim and .hl so highlighting still wins
  STYLE.splice(STYLE.findIndex((s) => s.selector === ".dim"), 0, { selector: "edge.soft", style: { opacity: 0.3 } });

  document.querySelector("#graphbar label").insertAdjacentHTML("beforebegin",
    `<label id="layoutpick">Layout <select id="layout">${Object.entries(LAYOUTS).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join("")}</select><span></span></label>`);
  const pick = document.getElementById("layoutpick"), select = document.getElementById("layout");
  select.value = choice;

  // ---------------------------------------------------------- placing
  function partOf() {
    const part = new Map(S.metrics.map((m) => [m.module, m.part]));
    return (id) => part.get(id) || "";
  }
  function cells(nodes, cols, x0 = 0) {
    nodes.forEach((n, i) => n.position({ x: x0 + (i % cols + 0.5) * W_CELL, y: (Math.floor(i / cols) + 0.5) * H_CELL }));
  }
  // columns so that the block has about the shape of the panel
  const columns = (n, w) => Math.max(1, Math.min(n, Math.max(Math.floor(w / W_CELL), Math.round(Math.sqrt((n * H_CELL * w) / (W_CELL * (cy.height() || 600)))))));
  const byFindings = (a, b) => flagged(b.id()) - flagged(a.id()) || a.id().localeCompare(b.id());
  const byOrder = (a, b) => ((S.sections[b.id()] || {}).instability || 0) - ((S.sections[a.id()] || {}).instability || 0) || a.id().localeCompare(b.id());

  function blocks(compare, heads) {                          // one block per part, side by side
    const of = partOf(), all = cy.nodes().toArray(), parts = [...new Set(all.map((n) => of(n.id())))].sort((a, b) => (a !== "frontend") - (b !== "frontend") || a.localeCompare(b));
    const w = (cy.width() || 700) / parts.length, gap = parts.length > 1 ? W_CELL * 0.4 : 0;
    let x = 0;
    for (const p of parts) {
      const nodes = all.filter((n) => of(n.id()) === p).sort(compare), cols = columns(nodes.length, w - gap);
      cells(nodes, cols, x);
      if (heads && parts.length > 1) cy.add({ data: { id: "col:" + p, label: p ? p[0].toUpperCase() + p.slice(1) : "Other", size: 1, color: "#F7F8F6" }, classes: "colhead", position: { x: x + (cols * W_CELL) / 2, y: -26 } }).style("events", "no");
      x += cols * W_CELL + gap;
    }
  }
  function circle() {
    const of = partOf(), nodes = cy.nodes().toArray().sort((a, b) => of(a.id()).localeCompare(of(b.id())) || a.id().localeCompare(b.id()));
    const r = Math.max(140, (nodes.length * 15) / (2 * Math.PI));
    nodes.forEach((n, i) => {
      const t = ((i + 0.5) / nodes.length) * 2 * Math.PI - Math.PI / 2, right = Math.cos(t) >= 0;
      n.position({ x: r * Math.cos(t), y: r * Math.sin(t) });
      n.style({ "text-valign": "center", "text-halign": right ? "right" : "left", "text-rotation": right ? t : t + Math.PI, "text-margin-y": 0, "text-margin-x": 0 });
    });
  }
  function place() {
    const nodes = cy.nodes();
    if (choice === "grid") { const list = nodes.toArray().sort(byFindings); cells(list, columns(list.length, cy.width() || 700)); }
    else if (choice === "sides") blocks(byFindings, true);
    else if (choice === "order") blocks(byOrder, true);
    else if (choice === "circle") circle();
    const real = cy.nodes().not(".colhead"), biggest = Math.max(1, ...real.map((n) => n.data("size")));
    const limit = choice === "circle" ? 13 : 32, k = Math.min(1, limit / biggest);
    real.forEach((n) => { const s = Math.max(5, n.data("size") * k); n.style({ width: s, height: s }); });
    real.style({ "font-size": FONT, "text-max-width": choice === "circle" ? 130 : W_CELL - 6 });
    fitAboveLegend();
  }

  function fitAboveLegend() {
    const PAD = 20, LEGEND = 52, b = cy.elements().boundingBox(), w = cy.width(), h = cy.height();
    const z = Math.min(1.4, (w - 2 * PAD) / b.w, (h - PAD - LEGEND) / b.h);
    cy.viewport({ zoom: z, pan: { x: w / 2 - z * (b.x1 + b.w / 2), y: PAD + (h - PAD - LEGEND) / 2 - z * (b.y1 + b.h / 2) } });
  }

  // ---------------------------------------------------------- drawing
  const original = draw;
  window.draw = function (elements, layout) {
    const overviewGraph = !layout;                           // file views bring their own layout
    pick.hidden = !overviewGraph;
    if (!overviewGraph || choice === "network") return original(elements, layout);
    const soft = elements.map((e) => ({ ...e, classes: "soft" }));
    if (choice === "spread" || choice === "rings") {
      original(soft, choice === "spread"
        ? { name: "cose", animate: false, randomize: false, nodeDimensionsIncludeLabels: true, nodeRepulsion: 30000, idealEdgeLength: 110, nodeOverlap: 30, componentSpacing: 20 }
        : { name: "concentric", concentric: (n) => flagged(n.id()), levelWidth: () => 3, minNodeSpacing: 6, padding: 20 });
      cy.nodes().style("font-size", Math.max(6, Math.min(20, 10 / cy.zoom())));
      return undefined;
    }
    original(soft, { name: "preset" });
    place();
    return undefined;
  };
  function caption() { pick.querySelector("span").textContent = LAYOUTS[choice][1]; }
  select.addEventListener("change", () => {
    choice = select.value; caption();
    try { localStorage.setItem("graph-layout", choice); } catch (e) { /* storage blocked */ }
    if (S.report) overview();
  });
  caption();
  if (choice !== "network" && S.report && cy) overview();    // app.js was faster
})();
