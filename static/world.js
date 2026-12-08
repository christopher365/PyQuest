// The overworld: a 48x27 tile map (8px tiles -> 384x216 logical pixels), scaled up crisply.
const World = (() => {
  const TW = 8, GW = 48, GH = 27, W = GW * TW, H = GH * TW;
  const GRASS = 0, PATH = 1, WATER = 2, TREE = 3, ROCK = 4, FLOWER = 5, PLAZA = 6;

  let canvas, g, terrain, tiles, plazaTheme, nodes = {}, data = null;
  let player = { x: 0, y: 0, tx: 0, ty: 0, path: [], frame: 0, flip: false, at: null };
  let hoverId = null, selectedId = null, onArrive = () => {}, onHover = () => {}, onBlocked = () => {};
  let particles = [], clouds = [], t0 = performance.now();

  // ---- deterministic randomness ----
  function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function valueNoise(seed, scale) {
    const r = rng(seed), grid = [];
    const gw = Math.ceil(GW / scale) + 2, gh = Math.ceil(GH / scale) + 2;
    for (let i = 0; i < gw * gh; i++) grid.push(r());
    const s = (t) => t * t * (3 - 2 * t);
    return (x, y) => {
      const fx = x / scale, fy = y / scale, ix = Math.floor(fx), iy = Math.floor(fy);
      const ax = s(fx - ix), ay = s(fy - iy), v = (i, j) => grid[(iy + j) * gw + ix + i];
      return (v(0, 0) * (1 - ax) + v(1, 0) * ax) * (1 - ay) + (v(0, 1) * (1 - ax) + v(1, 1) * ax) * ay;
    };
  }

  const THEME = {
    house: null, bridge: "sand", dock: "sand", island: "sand", stall: "sand",
    tower: "stone", clock: "stone", spire: "stone", observatory: "stone", castle: "stone", gate: "stone", temple: "stone", ruins: "moss",
    cave: "dirt", mine: "dirt", bigtree: "forest", hut: "marsh",
  };

  function buildMap(patterns) {
    tiles = new Array(GW * GH).fill(GRASS);
    plazaTheme = new Array(GW * GH).fill(null);
    const idx = (x, y) => y * GW + x;
    const setPath = (x, y) => { if (x >= 0 && y >= 0 && x < GW && y < GH) tiles[idx(x, y)] = PATH; };
    const byId = Object.fromEntries(patterns.map((p) => [p.id, p]));

    // Z-shaped roads between each region and its prerequisites
    for (const p of patterns) for (const q of p.prereqs.map((id) => byId[id])) {
      const [qx, qy] = q.pos, [px, py] = p.pos, mx = Math.floor((qx + px) / 2);
      for (let x = Math.min(qx, mx); x <= Math.max(qx, mx); x++) setPath(x, qy);
      for (let y = Math.min(qy, py); y <= Math.max(qy, py); y++) setPath(mx, y);
      for (let x = Math.min(mx, px); x <= Math.max(mx, px); x++) setPath(x, py);
    }
    // a little spawn road west of the village
    for (let x = 1; x <= patterns[0].pos[0]; x++) setPath(x, patterns[0].pos[1]);

    const pathTiles = [];
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) if (tiles[idx(x, y)] === PATH) pathTiles.push([x, y]);
    const near = (x, y, list, d) => list.some(([a, b]) => Math.abs(a - x) <= d && Math.abs(b - y) <= d);
    const nodeTiles = patterns.map((p) => p.pos);

    // plazas around buildings
    for (const p of patterns) {
      const th = THEME[p.building];
      if (!th) continue;
      const [nx, ny] = p.pos;
      for (let y = ny - 3; y <= ny + 1; y++) for (let x = nx - 2; x <= nx + 2; x++) {
        if (x < 0 || y < 0 || x >= GW || y >= GH) continue;
        if (Math.abs(x - nx) + Math.abs(y - (ny - 1)) > 3) continue;
        plazaTheme[idx(x, y)] = th;
        if (tiles[idx(x, y)] === GRASS) tiles[idx(x, y)] = PLAZA;
      }
    }

    const lake = valueNoise(7, 6), woods = valueNoise(21, 4), r = rng(99);
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      const i = idx(x, y);
      if (tiles[i] !== GRASS) continue;
      const edge = Math.min(x, y, GW - 1 - x, GH - 1 - y);
      const nearPath = near(x, y, pathTiles, 1), nearNode = near(x, y, nodeTiles, 2);
      if (!nearPath && !nearNode && (edge + lake(x, y) * 2.2 < 1.6 || lake(x, y) > 0.78)) tiles[i] = WATER;
      else if (!nearPath && !nearNode && ((woods(x, y) > 0.56 && r() < 0.8) || r() < 0.06)) tiles[i] = TREE;
      else if (!nearPath && !nearNode && r() < 0.025) tiles[i] = ROCK;
      else if (r() < 0.07) tiles[i] = FLOWER;
    }

    nodes = {};
    for (const p of patterns) nodes[p.id] = { x: p.pos[0], y: p.pos[1] };
    renderTerrain();
  }

  function renderTerrain() {
    terrain = document.createElement("canvas"); terrain.width = W; terrain.height = H;
    const tg = terrain.getContext("2d"), r = rng(5);
    const px = (x, y, c) => { tg.fillStyle = c; tg.fillRect(x, y, 1, 1); };
    const PLAZA_COL = {
      stone: ["#8f8fa0", "#7a7a8c", "#a3a3b3"], sand: ["#e0c98a", "#cdb574", "#efdba4"],
      dirt: ["#8a6a4a", "#76583c", "#9c7c58"], forest: ["#2d6a34", "#255a2c", "#3a7a40"],
      marsh: ["#4d6b3a", "#3f5a30", "#5f7f45"], moss: ["#6f7a5a", "#5a664a", "#8a9a6a"],
    };
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      const t = tiles[y * GW + x], ox = x * TW, oy = y * TW;
      let base = "#3f8f3f", spots = ["#4aa04a", "#367a36"];
      if (t === PATH) { base = "#c8a26b"; spots = ["#b48d58", "#d8b47c"]; }
      if (t === WATER) { base = "#2b5fa8"; spots = ["#2a56a0", "#3166b0"]; }
      if (t === PLAZA) { const c = PLAZA_COL[plazaTheme[y * GW + x]]; base = c[0]; spots = [c[1], c[2]]; }
      tg.fillStyle = base; tg.fillRect(ox, oy, TW, TW);
      for (let k = 0; k < 6; k++) px(ox + Math.floor(r() * TW), oy + Math.floor(r() * TW), spots[k % 2]);
      if (t === PLAZA && plazaTheme[y * GW + x] === "stone") { // cobble grid
        tg.fillStyle = "#6e6e80"; tg.fillRect(ox, oy + 7, 8, 1); tg.fillRect(ox + ((y % 2) ? 3 : 7), oy, 1, 7);
      }
      if (t === WATER) { // shoreline highlight
        const land = (dx, dy) => { const xx = x + dx, yy = y + dy; return xx >= 0 && yy >= 0 && xx < GW && yy < GH && tiles[yy * GW + xx] !== WATER; };
        tg.fillStyle = "#8fc0ef";
        if (land(0, -1)) tg.fillRect(ox, oy, 8, 1);
        if (land(0, 1)) tg.fillRect(ox, oy + 7, 8, 1);
        if (land(-1, 0)) tg.fillRect(ox, oy, 1, 8);
        if (land(1, 0)) tg.fillRect(ox + 7, oy, 1, 8);
      }
      if (t === FLOWER) {
        const cols = ["#ffd84a", "#ff7aa8", "#ffffff", "#9ec8ff"];
        px(ox + 2 + Math.floor(r() * 4), oy + 2 + Math.floor(r() * 4), cols[Math.floor(r() * 4)]);
        px(ox + 1 + Math.floor(r() * 6), oy + 1 + Math.floor(r() * 6), cols[Math.floor(r() * 4)]);
      }
    }
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      const t = tiles[y * GW + x];
      if (t === TREE) tg.drawImage(Sprites.get("tree"), x * TW - 1, y * TW - 2);
      if (t === ROCK) tg.drawImage(Sprites.get("rock"), x * TW - 1, y * TW - 1);
    }
  }

  // ---- pathfinding over road tiles ----
  function walkable(x, y) { return x >= 0 && y >= 0 && x < GW && y < GH && tiles[y * GW + x] === PATH; }
  function bfs(sx, sy, tx, ty) {
    const prev = new Map(), key = (x, y) => x + "," + y, q = [[sx, sy]];
    prev.set(key(sx, sy), null);
    while (q.length) {
      const [x, y] = q.shift();
      if (x === tx && y === ty) break;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, ny = y + dy;
        if (!walkable(nx, ny) || prev.has(key(nx, ny))) continue;
        prev.set(key(nx, ny), [x, y]); q.push([nx, ny]);
      }
    }
    if (!prev.has(key(tx, ty))) return null;
    const out = []; let cur = [tx, ty];
    while (cur) { out.push(cur); cur = prev.get(key(cur[0], cur[1])); }
    return out.reverse().slice(1);
  }

  const patById = (id) => data && data.patterns.find((p) => p.id === id);
  const nodeAtTile = (x, y) => Object.keys(nodes).find((id) => nodes[id].x === x && nodes[id].y === y);

  function walkTo(id) {
    const n = nodes[id]; if (!n) return;
    const p = bfs(player.tx, player.ty, n.x, n.y);
    if (!p) return;
    if (!p.length) { onArrive(id); return; }
    player.path = p; player.at = null; player.dest = id;
  }

  function step(dx, dy) {
    if (player.path.length) return;
    const nx = player.tx + dx, ny = player.ty + dy;
    if (!walkable(nx, ny)) return;
    const id = nodeAtTile(nx, ny);
    if (id && !patById(id).unlocked) { onBlocked(id); return; }
    if (dx) player.flip = dx < 0;
    player.path = [[nx, ny]]; player.at = null; player.dest = id || null;
  }

  // ---- effects ----
  function burst(x, y, colors, n = 24) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, s = 0.6 + Math.random() * 1.6;
      particles.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 1, life: 40 + Math.random() * 30, c: colors[i % colors.length] });
    }
  }
  function playerScreen() { return { x: player.x + 4, y: player.y - 4 }; }

  // ---- drawing ----
  function draw(now) {
    const t = (now - t0) / 1000;
    g.drawImage(terrain, 0, 0);

    // water shimmer
    g.fillStyle = "#7fb0ea";
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      if (tiles[y * GW + x] !== WATER) continue;
      const ph = Math.sin(t * 2 + x * 1.7 + y * 2.3);
      if (ph > 0.6) g.fillRect(x * TW + ((x * 3 + y) % 5) + 1, y * TW + 3 + Math.round(ph), 3, 1);
    }

    // buildings, sorted by y so lower ones overlap upper ones
    const pats = [...data.patterns].sort((a, b) => a.pos[1] - b.pos[1]);
    for (const p of pats) {
      const [nx, ny] = p.pos, bx = nx * TW + 4 - 9, by = ny * TW - 17;
      if (p.id === hoverId || p.id === selectedId) {
        const pulse = 0.35 + 0.25 * Math.sin(t * 6);
        g.fillStyle = `rgba(255,236,140,${pulse})`;
        g.fillRect(nx * TW - 6, ny * TW + 6, 20, 3);
      }
      g.drawImage(Sprites.get(p.building, { locked: !p.unlocked }), bx, by);
      const topY = by - 2 + Math.round(Math.sin(t * 3 + nx) * 1.5);
      if (!p.unlocked) g.drawImage(Sprites.get("lock"), nx * TW + 1, by + 4);
      if (p.cleared) { // waving pennant
        g.fillStyle = "#3a2a1a"; g.fillRect(bx + 16, by + 1, 1, 8);
        g.fillStyle = "#5fdf6f"; const w = Math.floor(t * 4) % 2;
        g.fillRect(bx + 17, by + 1, 4, 2); g.fillRect(bx + 17, by + 3, 2 + w, 1);
      }
      if (p.mastered) {
        g.drawImage(Sprites.get("star"), nx * TW + 1, topY - 6);
        if (Math.sin(t * 5 + nx) > 0.8) { g.fillStyle = "#fff"; g.fillRect(nx * TW + 9, topY - 7, 1, 1); }
      }
      if (data.reviews_due.includes(p.id)) { // review bubble
        const bob = Math.round(Math.sin(t * 6) * 1.5);
        g.fillStyle = "#1a1420"; g.fillRect(nx * TW - 4, by - 9 + bob, 7, 9);
        g.fillStyle = "#e04848"; g.fillRect(nx * TW - 3, by - 8 + bob, 5, 7);
        g.fillStyle = "#fff"; g.fillRect(nx * TW - 1, by - 7 + bob, 1, 3); g.fillRect(nx * TW - 1, by - 3 + bob, 1, 1);
      }
    }

    // player movement
    if (player.path.length) {
      const [tx, ty] = player.path[0], gx = tx * TW, gy = ty * TW, sp = 1.25;
      const dx = gx - player.x, dy = gy - player.y;
      if (Math.abs(dx) <= sp && Math.abs(dy) <= sp) {
        player.x = gx; player.y = gy; player.tx = tx; player.ty = ty; player.path.shift();
        Sfx.step();
        if (!player.path.length && player.dest) { player.at = player.dest; onArrive(player.dest); }
      } else {
        player.x += Math.sign(dx) * Math.min(sp, Math.abs(dx));
        player.y += Math.sign(dy) * Math.min(sp, Math.abs(dy));
        if (dx) player.flip = dx < 0;
      }
      player.frame = Math.floor(now / 140) % 2;
    } else player.frame = 0;
    const bob = player.path.length ? 0 : Math.round(Math.sin(t * 3));
    g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(player.x + 1, player.y + 7, 8, 2);
    g.drawImage(Sprites.player(player.frame, player.flip), player.x, player.y - 4 + bob);

    // particles
    particles = particles.filter((q) => q.life > 0);
    for (const q of particles) {
      q.x += q.vx; q.y += q.vy; q.vy += 0.05; q.life--;
      g.fillStyle = q.c; g.fillRect(Math.round(q.x), Math.round(q.y), 1, 1);
    }

    // drifting cloud shadows
    g.fillStyle = "rgba(20,30,60,0.10)";
    for (const c of clouds) {
      c.x += c.v; if (c.x > W + 40) c.x = -60;
      for (const [ox, oy, w, h] of [[0, 4, 34, 8], [6, 0, 20, 14], [22, 2, 14, 10]]) g.fillRect(Math.round(c.x + ox), c.y + oy, w, h);
    }
    requestAnimationFrame(draw);
  }

  // ---- input ----
  function toLogical(e) {
    const r = canvas.getBoundingClientRect();
    return { x: ((e.clientX - r.left) * W) / r.width, y: ((e.clientY - r.top) * H) / r.height };
  }
  function hitNode(lx, ly) {
    return data.patterns.find((p) => {
      const cx = p.pos[0] * TW + 4, cy = p.pos[1] * TW;
      return Math.abs(lx - cx) < 10 && ly > cy - 20 && ly < cy + 9;
    });
  }

  function init(c, opts) {
    canvas = c; g = c.getContext("2d"); g.imageSmoothingEnabled = false;
    onArrive = opts.onArrive; onHover = opts.onHover; onBlocked = opts.onBlocked;
    for (let i = 0; i < 3; i++) clouds.push({ x: i * 140 - 40, y: 20 + i * 60, v: 0.08 + i * 0.03 });
    canvas.addEventListener("mousemove", (e) => {
      if (!data) return;
      const { x, y } = toLogical(e), p = hitNode(x, y);
      hoverId = p ? p.id : null; canvas.style.cursor = p ? "pointer" : "default";
      onHover(p || null, e);
    });
    canvas.addEventListener("mouseleave", () => { hoverId = null; onHover(null); });
    canvas.addEventListener("click", (e) => {
      if (!data) return;
      const { x, y } = toLogical(e), p = hitNode(x, y);
      if (!p) return;
      if (!p.unlocked) { onBlocked(p.id); return; }
      Sfx.select(); selectedId = p.id; walkTo(p.id);
    });
  }

  function setData(view, first) {
    const firstLoad = !data;
    data = view;
    if (firstLoad) {
      buildMap(view.patterns);
      const start = nodes[view.player.pos] || nodes.arrays;
      Object.assign(player, { x: start.x * TW, y: start.y * TW, tx: start.x, ty: start.y, at: view.player.pos });
      selectedId = view.player.pos;
      requestAnimationFrame(draw);
    }
  }

  function toScreen(lx, ly) {
    const r = canvas.getBoundingClientRect(), wrap = canvas.parentElement.getBoundingClientRect();
    return { x: r.left - wrap.left + (lx * r.width) / W, y: r.top - wrap.top + (ly * r.height) / H };
  }

  return {
    W, H, init, setData, walkTo, step, burst, toScreen, playerScreen,
    get playerAt() { return player.path.length ? null : player.at; },
    select(id) { selectedId = id; },
  };
})();
