// Pixel-art sprites defined as character grids. '.' is transparent.
// Each building type maps to a template + palette. Outlines are added automatically.
const Sprites = (() => {
  const T = {
    house: [
      "................",
      ".......RR.......",
      "......RRrR......",
      ".....RRRRrR.....",
      "....RRRRRRrR....",
      "...RRRRRRRRrR...",
      "..RRRRRRRRRRrR..",
      ".RRRRRRRRRRRRrR.",
      "..WWWWWWWWWWWW..",
      "..WwwWWWWWWwwW..",
      "..WwwWWWWWWwwW..",
      "..WWWWWDDWWWWW..",
      "..WWWWWDDWWWWW..",
      "..WWWWWDDWWWWW..",
      "..WWWWWDDWWWWW..",
      "................",
    ],
    tower: [
      "................",
      ".......FFF......",
      ".......F........",
      "......RRRR......",
      ".....RRRRrR.....",
      "....RRRRRRrR....",
      ".....WWWWWW.....",
      ".....WWwwWW.....",
      ".....WWwwWW.....",
      ".....WWWWWW.....",
      ".....WsWWsW.....",
      ".....WWwwWW.....",
      ".....WWWWWW.....",
      ".....WWDDWW.....",
      ".....WWDDWW.....",
      "................",
    ],
    castle: [
      "................",
      ".......FFF......",
      ".W.W.W.F..W.W.W.",
      ".WWWWW.F..WWWWW.",
      ".WwWWWWWWWWWWwW.",
      ".WWWWWWWWWWWWWW.",
      ".WWWsWWWWWWsWWW.",
      ".WWwWWWWWWWWwWW.",
      ".WWWWWWWWWWWWWW.",
      ".WWWWWWDDWWWWWW.",
      ".WWWWWDDDDWWWWW.",
      ".WWsWWDDDDWWsWW.",
      ".WWWWWDDDDWWWWW.",
      ".WWWWWDDDDWWWWW.",
      "................",
      "................",
    ],
    cave: [
      "................",
      "................",
      "................",
      "......SSSS......",
      "....SSSSSSSS....",
      "...SSsSSSSSSS...",
      "..SSSSSSSSsSSS..",
      "..SSSSDDDDSSSS..",
      ".SSsSDDDDDDSSSS.",
      ".SSSDDDDDDDDSsS.",
      ".SSSDDDDDDDDSSS.",
      "SSSSDDDDDDDDSSSS",
      "SSsSDDDDDDDDSSSS",
      "................",
      "................",
      "................",
    ],
    bigtree: [
      "......LLLL......",
      "....LLLLLLLL....",
      "...LLlLLLLLLL...",
      "..LLLLLLLLlLLL..",
      "..LlLLLLLLLLLL..",
      ".LLLLLLlLLLLLLL.",
      ".LLLLLLLLLLLlLL.",
      ".LlLLLLLLLLLLLL.",
      "..LLLLLLLLLLLL..",
      "...LLLLLLLLLL...",
      ".....LLTTLL.....",
      ".......TT.......",
      ".......TT.......",
      "......TDDT......",
      ".....TTDDTT.....",
      "................",
    ],
    tent: [
      "................",
      "................",
      "........FF......",
      "........FFF.....",
      "........F.......",
      ".......RR.......",
      "......RRRr......",
      ".....RRRRRr.....",
      "....RRRWRRRr....",
      "...RRRRWRRRRr...",
      "..RRRRDDDRRRRr..",
      ".RRRRDDDDDRRRRr.",
      ".RRRRDDDDDRRRRr.",
      "................",
      "................",
      "................",
    ],
    player: [
      "...BB...",
      "..BBBB..",
      ".BBYBBB.",
      "BBBBBBBB",
      "..SSSS..",
      "..SKSK..",
      "..SSSS..",
      ".bbbbbb.",
      ".bbbbbb.",
      "..K..K..",
    ],
    player2: [
      "...BB...",
      "..BBBB..",
      ".BBYBBB.",
      "BBBBBBBB",
      "..SSSS..",
      "..SKSK..",
      "..SSSS..",
      ".bbbbbb.",
      ".bbbbbb.",
      ".K....K.",
    ],
    sage: [
      "....P.....",
      "...PPP....",
      "..PPYPP...",
      ".PPPPPPP..",
      "PPPPPPPPP.",
      "...SSSS...",
      "...SKSK...",
      "...WSSW...",
      "..pWWWWp.b",
      ".ppWWWWppb",
      ".pppWWpppb",
      ".ppppppppb",
      ".pppppppp.",
      "..pp..pp..",
    ],
    tree: [
      "..LLLL..",
      ".LLlLLL.",
      "LLLLLlLL",
      "LlLLLLLL",
      ".LLLLLL.",
      "...TT...",
      "...TT...",
      "........",
    ],
    rock: [
      "........",
      "........",
      "...SS...",
      "..SSsS..",
      ".SSSSSS.",
      ".SsSSSS.",
      "........",
      "........",
    ],
    bug: [
      "................",
      "....A......A....",
      ".....A....A.....",
      "......GGGG......",
      "....GGGGGGGG....",
      "...GGgGGGGGGG...",
      "..GGWKGGGGWKGG..",
      "..GGKKGGGGKKGG..",
      ".GGGGGGGGGGGGGG.",
      ".GgGGGGMMGGGGGG.",
      ".GGGGGMMMMGGGgG.",
      ".GGGGGGGGGGGGGG.",
      "..GGGGGGGGGGGG..",
      "..G.G..GG..G.G..",
      "................",
      "................",
    ],
    lock: [
      ".KKK.",
      "K...K",
      "YYYYY",
      "YYKYY",
      "YYYYY",
    ],
    star: [
      "..Y..",
      ".YYY.",
      "YYYYY",
      ".Y.Y.",
    ],
  };

  const PAL = {
    house:       { tpl: "house",   R: "#c4473c", r: "#8e2f2a", W: "#efe2bd", w: "#4f7fc8", D: "#6b4226" },
    bridge:      { tpl: "house",   R: "#3f8fa8", r: "#2b6377", W: "#e6dcc0", w: "#ffd84a", D: "#5b3a22" },
    dock:        { tpl: "house",   R: "#2f6f9f", r: "#1f4a6b", W: "#a77d52", w: "#cfe8ff", D: "#4a2e18" },
    island:      { tpl: "house",   R: "#3f9f6f", r: "#2a6b4a", W: "#f0e2b8", w: "#4f7fc8", D: "#6b4226" },
    tower:       { tpl: "tower",   R: "#6a3fa0", r: "#44276a", W: "#c6c6d4", w: "#ffd84a", D: "#4a3a5a", F: "#e04848", s: "#9a9aae" },
    clock:       { tpl: "tower",   R: "#c89a2a", r: "#8a6a1a", W: "#e8dcc0", w: "#fffbe6", D: "#6b4226", F: "#4f7fc8", s: "#b9ab90" },
    spire:       { tpl: "tower",   R: "#3a3a9a", r: "#26266a", W: "#6c6c9e", w: "#9ef0ff", D: "#2a2a4a", F: "#9ef0ff", s: "#55557f" },
    observatory: { tpl: "tower",   R: "#3a4e7a", r: "#263553", W: "#d6d6e4", w: "#ffd84a", D: "#3a3a5a", F: "#ffd84a", s: "#a8a8bc" },
    castle:      { tpl: "castle",  W: "#a9a9bb", w: "#ffd84a", D: "#4a3a2a", F: "#e04848", s: "#8a8a9c" },
    gate:        { tpl: "castle",  W: "#9b8466", w: "#2a2a2a", D: "#3a2a1a", F: "#5fbf5f", s: "#7a6650" },
    temple:      { tpl: "castle",  W: "#ece2c6", w: "#4f7fc8", D: "#7a5a2a", F: "#4f7fc8", s: "#cbbf9f" },
    ruins:       { tpl: "castle",  W: "#8d8f7c", w: "#2a2a2a", D: "#2a2a24", F: "#5f8f3f", s: "#5f8f3f" },
    cave:        { tpl: "cave",    S: "#7c7c88", s: "#5a5a66", D: "#16121e" },
    mine:        { tpl: "cave",    S: "#8a6a4a", s: "#ffd84a", D: "#1e140c" },
    bigtree:     { tpl: "bigtree", L: "#2f7f3f", l: "#5fbf5f", T: "#6b4226", D: "#2a1a0e" },
    hut:         { tpl: "tent",    R: "#7a8f4a", r: "#556a2f", W: "#3a2a1a", D: "#2a1a0e", F: "#c4e05f" },
    stall:       { tpl: "tent",    R: "#d84a4a", r: "#9a2f2f", W: "#ffffff", D: "#3a1a1a", F: "#ffd84a" },
    player:      { B: "#3b6fd4", Y: "#ffd84a", S: "#f0c8a0", K: "#1a1420", b: "#f2c94c" },
    sage:        { P: "#6a3fa0", Y: "#ffd84a", S: "#f0c8a0", K: "#1a1420", W: "#eeeef4", p: "#44276a", b: "#a0703a" },
    tree:        { L: "#2e7d3a", l: "#4fae55", T: "#6b4226" },
    rock:        { S: "#8c8c96", s: "#b4b4bc" },
    bug:         { G: "#7ad04a", g: "#b4f07a", W: "#ffffff", K: "#1a1420", M: "#c03040", A: "#3a6a2a" },
    lock:        { K: "#d0d0d8", Y: "#c89a2a" },
    star:        { Y: "#ffd84a" },
  };

  const OUTLINE = "#1a1420";

  function gray(hex) {
    const n = parseInt(hex.slice(1), 16);
    const r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    const y = Math.round((0.3 * r + 0.59 * g + 0.11 * b) * 0.55 + 20);
    return `rgb(${y},${y},${y + 12})`;
  }

  function render(grid, pal, { outline = true, locked = false } = {}) {
    const h = grid.length, w = Math.max(...grid.map((r) => r.length));
    const c = document.createElement("canvas");
    c.width = w + 2; c.height = h + 2;
    const g = c.getContext("2d");
    const at = (x, y) => (grid[y] && grid[y][x] && grid[y][x] !== "." ? grid[y][x] : null);
    if (outline) {
      g.fillStyle = OUTLINE;
      for (let y = -1; y <= h; y++) for (let x = -1; x <= w; x++) {
        if (at(x, y)) continue;
        if (at(x - 1, y) || at(x + 1, y) || at(x, y - 1) || at(x, y + 1)) g.fillRect(x + 1, y + 1, 1, 1);
      }
    }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const ch = at(x, y);
      if (!ch) continue;
      const col = pal[ch] || "#ff00ff";
      g.fillStyle = locked ? gray(col) : col;
      g.fillRect(x + 1, y + 1, 1, 1);
    }
    return c; // canvas is 1px larger on each side (outline)
  }

  const cache = {};
  function get(name, opts = {}) {
    const key = name + JSON.stringify(opts);
    if (!cache[key]) {
      const pal = PAL[name];
      const tpl = pal && pal.tpl ? T[pal.tpl] : T[name];
      cache[key] = render(tpl, pal || {}, opts);
    }
    return cache[key];
  }
  function player(frame, flip) {
    const key = "player" + frame + (flip ? "f" : "");
    if (!cache[key]) {
      const base = render(frame ? T.player2 : T.player, PAL.player);
      if (!flip) cache[key] = base;
      else {
        const c = document.createElement("canvas"); c.width = base.width; c.height = base.height;
        const g = c.getContext("2d"); g.translate(c.width, 0); g.scale(-1, 1); g.drawImage(base, 0, 0);
        cache[key] = c;
      }
    }
    return cache[key];
  }
  return { get, player, render, T, PAL };
})();
