// UI glue: HUD, side panel, modals, Oracle chat streaming.
(() => {
  let V = null;            // latest view from the server
  let quest = null;        // { pid, boss }
  let tab = "quests";
  let streaming = false;
  let pendingQuest = null; // quest to open when the walk arrives
  let focusTimer = null;
  let retryText = "";      // chat text to restore after a failed send
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const DIFF = { E: "Easy", M: "Medium", H: "Hard" };
  const pat = (id) => V.patterns.find((p) => p.id === id);
  const prob = (id) => V.problems.find((p) => p.id === id);

  async function api(path, opts = {}) {
    const r = await fetch(path, { headers: { "Content-Type": "application/json" }, ...opts,
      body: opts.body ? JSON.stringify(opts.body) : undefined });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || `Request failed (${r.status})`);
    return j;
  }

  // ---------- tiny markdown ----------
  function inline(s) {
    return esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
      .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<i>$2</i>");
  }
  function md(src) {
    const parts = String(src).split("```");
    return parts.map((part, i) => {
      if (i % 2) return `<pre><code>${esc(part.replace(/^[a-zA-Z0-9]*\n/, ""))}</code></pre>`;
      const out = []; let list = null;
      part = part.replace(/\$\$?([^$\n]{1,60})\$\$?/g, (_, m) => "`" + m.replace(/\\/g, "") + "`");  // stray LaTeX
      for (const line of part.split("\n")) {
        const m = line.match(/^\s*(?:[-*]|\d+\.)\s+(.*)/);
        if (m) { if (!list) { list = []; } list.push(`<li>${inline(m[1])}</li>`); continue; }
        if (list) { out.push(`<ul>${list.join("")}</ul>`); list = null; }
        if (line.trim() === "") out.push("\n\n"); else out.push(inline(line) + "\n");
      }
      if (list) out.push(`<ul>${list.join("")}</ul>`);
      return out.join("").split(/\n\n+/).map((p) => p.trim()).filter(Boolean)
        .map((p) => (p.startsWith("<ul>") ? p : `<p>${p.replace(/\n/g, "<br>")}</p>`)).join("");
    }).join("");
  }

  // ---------- feedback effects ----------
  let toastTimer;
  function toast(msg, ms = 2600) {
    const t = $("#toast"); t.innerHTML = msg; t.classList.remove("hidden");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.add("hidden"), ms);
  }
  function floater(text, color) {
    const p = World.playerScreen(), s = World.toScreen(p.x, p.y - 8);
    const el = document.createElement("div");
    el.className = "floater"; el.textContent = text; el.style.left = s.x + "px"; el.style.top = s.y + "px";
    if (color) el.style.color = color;
    $("#floaters").appendChild(el); setTimeout(() => el.remove(), 1700);
  }
  function banner(html) {
    const b = $("#banner"); b.innerHTML = html; b.classList.remove("hidden");
    b.style.animation = "none"; void b.offsetWidth; b.style.animation = "";
    setTimeout(() => b.classList.add("hidden"), 2400);
  }
  function celebrate(result) {
    const p = World.playerScreen();
    if (result.xp > 0) { floater(`+${result.xp} XP`); World.burst(p.x, p.y, ["#ffd84a", "#fff3a0", "#ffffff"], 18); Sfx.coin(); }
    if (result.level > result.old_level) {
      setTimeout(() => { banner(`LEVEL UP!<small>You reached level ${result.level}</small>`); Sfx.levelup();
        World.burst(p.x, p.y, ["#ffd84a", "#6aa8ff", "#5fdf6f", "#ff7aa8"], 60); }, 500);
    }
    (result.events || []).forEach((e, i) => setTimeout(() => {
      const pt = pat(e.pattern);
      if (e.type === "unlocked") { toast(`New region unlocked: <b>${esc(pt.place)}</b> (${esc(pt.name)})`, 4000); Sfx.unlock(); }
      if (e.type === "cleared") toast(`${esc(pt.place)} cleared! Its Guardian awaits.`, 4000);
      if (e.type === "mastered") { banner(`MASTERED<small>${esc(pt.name)}</small>`); Sfx.levelup(); }
      if (e.type === "boss") toast(`The Guardian of ${esc(pt.place)} is defeated!`, 4000);
    }, 900 + i * 1400));
  }

  // ---------- HUD ----------
  function renderHUD() {
    const pl = V.player;
    $("#hud-name").textContent = pl.name || "???";
    $("#hud-level").textContent = pl.level;
    const span = pl.xp_next - pl.xp_level_start, into = pl.xp - pl.xp_level_start;
    $("#xp-fill").style.width = Math.min(100, (100 * into) / span) + "%";
    $("#xp-text").textContent = `${pl.xp} / ${pl.xp_next} XP`;
    $("#hud-streak").textContent = pl.streak;
    $("#hud-solved").textContent = `${V.totals.solved}/${V.totals.total}`;
    $("#hud-due").textContent = V.reviews_due.length;
    $("#chip-due").classList.toggle("on", V.reviews_due.length > 0);
    $("#chip-mute").textContent = Sfx.muted ? "×" : "♪";
    $("#oracle-status").textContent = V.ai ? `Oracle awake · ${V.model}` : "Oracle asleep (no API key) · offline hints";
  }

  async function refresh() {
    V = await api("/api/state");
    World.setData(V);
    renderHUD();
  }

  // ---------- what to do next ----------
  function nextQuest() {
    const open = (id) => { const p = pat(id); return p && p.unlocked; };
    const firstUnsolved = (id) => {
      const qs = V.problems.filter((q) => q.pattern === id && !q.solves && !(q.resolve_due && q.resolve_due > V.today));
      return qs.find((q) => !q.premium) || qs[0];
    };
    // Prefer finishing the region you're in, then the next uncleared region, then anything left.
    const here = V.player.pos, unlocked = V.patterns.filter((p) => p.unlocked);
    const order = [here, ...unlocked.filter((p) => !p.cleared).map((p) => p.id), ...unlocked.map((p) => p.id)];
    for (const [i, id] of order.entries()) {
      if (!open(id) || (i === 0 && pat(id).cleared)) continue;
      const q = firstUnsolved(id);
      if (q) return q;
    }
    return null;
  }
  const solvedToday = () => V.log.filter((l) => l.type === "accept" && l.date === V.today).length;

  function goNext() {
    if (V.reviews_due.length) { ambushModal(); return; }
    const q = nextQuest();
    if (!q) { toast("Every open quest is solved. Face a Guardian or run a practice duel!"); return; }
    if (q.pattern === World.playerAt) { openQuest(q.id, false); return; }
    pendingQuest = q.id; World.walkTo(q.pattern);
  }

  function dailyCard() {
    const n = solvedToday(), due = V.reviews_due.length, done = n >= 1 && !due;
    return `<div class="card daily ${done ? "ok" : ""}"><div class="row spread"><h3>TODAY'S GOAL</h3>
      <button class="gold" id="go-next">${due ? "FIGHT BUGS" : "▶ NEXT QUEST"}</button></div>
      <div class="check ${n >= 1 ? "ok" : ""}"><span class="box">${n >= 1 ? "■" : "□"}</span>Solve 1 quest (${Math.min(n, 1)}/1)</div>
      <div class="check ${!due ? "ok" : ""}"><span class="box">${!due ? "■" : "□"}</span>${due ? `Beat ${due} due Ambush${due > 1 ? "es" : ""}` : "No Ambushes due"}</div>
      ${done ? `<div class="note">Done for today. Come back tomorrow to keep your ${V.player.streak}-day streak.${n < 3 ? " Or keep going!" : ""}</div>` : ""}</div>`;
  }

  // ---------- panel: location ----------
  function questRow(p, next) {
    const st = p.solves ? `<span class="status done">✓</span>` : (p.hints || p.revealed) ? `<span class="status wip">◐</span>` : `<span class="status">·</span>`;
    return `<button class="quest" data-pid="${p.id}">${st}<span class="diff ${p.diff}">${p.diff}</span>
      <span class="title">${esc(p.title)}${next ? ` <span class="next-tag">▶ NEXT</span>` : ""}</span><span class="num">#${p.id}${p.premium ? " ★P" : ""}</span></button>`;
  }

  function renderLocation(id) {
    quest = null; stopFocus();
    const p = pat(id);
    const probs = V.problems.filter((q) => q.pattern === id);
    const due = V.reviews_due.includes(id);
    const boss = prob(p.boss);
    let body = "";
    if (tab === "quests") {
      body += due ? `<div class="card"><div class="row spread"><span>A <b>Bug</b> lurks here! Time to review this pattern.</span>
        <button class="danger" id="fight">FIGHT</button></div></div>` : "";
      const nq = nextQuest();
      body = dailyCard() + body;
      body += probs.map((q) => questRow(q, nq && nq.id === q.id)).join("");
      if (p.cleared) {
        body += `<div class="card boss"><h3>GUARDIAN ${p.boss_defeated ? "· DEFEATED ✓" : ""}</h3>
          <p>${esc(boss.title)} <span class="diff ${boss.diff}">${boss.diff}</span></p>
          <p class="note">No hints. Double XP. Prove you own this pattern.</p>
          <button class="gold" id="boss">${p.boss_defeated ? "REMATCH" : "CHALLENGE"}</button></div>`;
      } else {
        body += `<p class="note">Solve ${Math.max(0, Math.min(3, p.total) - p.solved)} more quest(s) here to clear this region and unlock the roads beyond.</p>`;
      }
      const clean = Math.min(p.clean, 3);
      body += `<div class="card"><h3>MASTERY ${p.mastered ? "★" : ""}</h3>
        <div class="check ${clean >= 3 ? "ok" : ""}"><span class="box">${clean >= 3 ? "■" : "□"}</span>3 solves with ≤1 hint (${clean}/3)</div>
        <div class="check ${p.review_passed_7d ? "ok" : ""}"><span class="box">${p.review_passed_7d ? "■" : "□"}</span>Win an Ambush 7+ days after your first solve</div>
        <div class="note">${p.due ? `Next Ambush: ${p.due}` : "Ambushes begin after your first solve here."}</div>
        ${p.due && !due ? `<button id="practice" style="margin-top:8px">PRACTICE DUEL</button>` : ""}</div>`;
    } else if (tab === "spells") {
      body += `<p class="note">Python spells for this region. Learn them; you'll use them constantly.</p>`;
      body += p.spells.map((s) => `<div class="spell"><h3>${esc(s.name)}</h3><pre><code>${esc(s.code)}</code></pre><div class="note">${inline(s.note)}</div></div>`).join("");
    } else {
      body += `<p class="note">Spot these signals in a problem statement and you'll know you're in ${esc(p.name)} territory:</p><ul>${p.tells.map((t) => `<li>${inline(t)}</li>`).join("")}</ul>`;
    }
    $("#panel").innerHTML = `
      <div class="panel-head"><h2>${esc(p.place)}</h2>
        <div class="sub">${esc(p.name)} · ${p.solved}/${p.total} solved ${p.cleared ? "· cleared" : ""} ${p.mastered ? "· ★ mastered" : ""}</div></div>
      <div class="panel-body"><p class="lore">${esc(p.lore)}</p>
        <div class="tabs">${[["quests", "QUESTS"], ["spells", "SPELLS"], ["tells", "TELLS"]].map(([k, l]) => `<button data-tab="${k}" class="${tab === k ? "on" : ""}">${l}</button>`).join("")}</div>
        ${body}</div>`;
    $("#panel").querySelectorAll("[data-tab]").forEach((b) => b.onclick = () => { tab = b.dataset.tab; Sfx.select(); renderLocation(id); });
    $("#panel").querySelectorAll("[data-pid]").forEach((b) => b.onclick = () => openQuest(+b.dataset.pid, false));
    if ($("#boss")) $("#boss").onclick = () => openQuest(p.boss, true);
    if ($("#fight")) $("#fight").onclick = () => ambushModal(id);
    if ($("#practice")) $("#practice").onclick = () => ambushModal(id);
    if ($("#go-next")) $("#go-next").onclick = goNext;
  }

  // ---------- focus timer: nudge before frustration turns into quitting ----------
  function stopFocus() { if (focusTimer) { clearInterval(focusTimer.id); focusTimer = null; } }
  function startFocus(pid) {
    stopFocus();
    const t0 = Date.now(); let nudged = 0;
    focusTimer = { pid, id: setInterval(() => {
      const el = $("#focus"); if (!el) return;
      const sec = Math.floor((Date.now() - t0) / 1000), m = Math.floor(sec / 60);
      el.textContent = `${m}:${String(sec % 60).padStart(2, "0")}`;
      const q = prob(pid);
      if (m >= 12 && nudged < 1 && !quest.boss) {
        nudged = 1;
        toast((q.hints || 0) < 3 ? "12 minutes in. Stuck? A <b>HINT</b> costs a little XP; quitting costs all of it." : "Still stuck? Press <b>FAILED</b> and paste your code. The Oracle will find the bug with you.", 6000);
        const h = $("#hint"); if (h && !h.disabled) h.classList.add("pulse");
      }
      if (m >= 25 && nudged < 2) { nudged = 2; toast("25 minutes: good time for a 5-minute break. Your chat will be here when you're back.", 6000); }
    }, 1000) };
  }

  // ---------- panel: quest + Oracle ----------
  async function openQuest(pid, boss) {
    Sfx.select();
    quest = { pid, boss };
    renderQuest();
    startFocus(pid);
    const { display } = await api(`/api/chat/${pid}`);
    const chat = $("#chat");
    display.forEach((m) => chat.appendChild(msgEl(m.role, m.text, m.label)));
    scrollChat();
    if (!display.length || boss) sendChat("start");
  }

  function msgEl(role, text, label) {
    const el = document.createElement("div");
    el.className = `msg ${role}`;
    if (role === "oracle") el.innerHTML = `<div class="who">ORACLE</div><div class="body">${md(text)}</div>`;
    else el.innerHTML = `${label ? `<div class="label">${esc(label)}</div>` : ""}${text ? `<div>${esc(text)}</div>` : ""}`;
    return el;
  }
  const scrollChat = () => { const b = $("#panel .panel-body"); if (b) b.scrollTop = b.scrollHeight; };

  function renderQuest() {
    const q = prob(quest.pid), p = pat(q.pattern), boss = quest.boss;
    const hints = q.hints || 0;
    const resolveLater = q.revealed && q.resolve_due && q.resolve_due > V.today;
    $("#panel").innerHTML = `
      <div class="panel-head">
        <div class="row spread"><button id="back">◀ ${esc(p.place.toUpperCase())}</button>
          <span class="focus" title="Time on this quest">⏱ <span id="focus">0:00</span></span>
          ${boss ? `<span class="label">GUARDIAN BATTLE</span>` : `<span class="pips" title="Hints used">${[1, 2, 3].map((i) => `<span class="pip ${i <= hints ? "used" : ""}"></span>`).join("")}</span>`}</div>
        <h2 style="margin-top:10px">#${q.id} ${esc(q.title)}</h2>
        <div class="row" style="margin-top:6px"><span class="diff ${q.diff}">${DIFF[q.diff]}</span>
          <span class="tag">${esc(p.name)}${q.solves ? ` · solved ×${q.solves}` : ""}</span>
          <a class="grow" style="text-align:right" href="${q.url}" target="_blank" rel="noopener">Open on LeetCode ↗</a></div>
        ${q.premium ? `<div class="note">LeetCode Premium problem. A free version is on neetcode.io (search the title).</div>` : ""}
        ${resolveLater ? `<div class="note">You've seen the solution. Re-solve it from a blank editor on <b>${q.resolve_due}</b> to earn XP.</div>` : ""}
      </div>
      <div class="panel-body"><div class="chat" id="chat"></div></div>
      <div class="panel-foot">
        <textarea id="ask" rows="2" placeholder="${V.ai ? "Ask the Oracle, explain your idea, or paste code... (Ctrl+Enter to send)" : "The Oracle is asleep without an API key"}" ${V.ai ? "" : "disabled"}></textarea>
        <div class="actions">
          <button id="send" ${V.ai ? "" : "disabled"}>SEND</button>
          <button id="hint" ${boss || hints >= 3 ? "disabled" : ""}>${boss ? "NO HINTS" : `HINT (${3 - hints} LEFT)`}</button>
          <button id="reveal" class="danger" ${boss || hints < 3 || q.revealed ? "disabled" : ""} title="Unlocks after 3 hints">REVEAL</button>
          <button id="newchat" title="Start a fresh conversation">NEW CHAT</button>
          <button id="failed" class="danger">FAILED</button>
          <button id="accepted" class="primary">ACCEPTED!</button>
        </div>
      </div>`;
    $("#back").onclick = () => { Sfx.select(); renderLocation(q.pattern); };
    $("#send").onclick = () => { const t = $("#ask").value.trim(); if (t) { $("#ask").value = ""; sendChat("chat", t); } };
    $("#ask").onkeydown = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) $("#send").click(); };
    $("#hint").onclick = () => { Sfx.hint(); sendChat("hint"); };
    $("#reveal").onclick = () => confirmModal("Reveal the full solution?", "You'll study it now, and the XP only counts after you re-solve it from a blank editor tomorrow. That delayed re-solve is what makes it stick.", "REVEAL", () => sendChat("reveal"));
    $("#newchat").onclick = async () => { await api(`/api/chat/${q.id}`, { method: "DELETE" }); openQuest(q.id, quest.boss); };
    $("#failed").onclick = failModal;
    $("#accepted").onclick = acceptModal;
    setBusy(streaming);
  }

  function setBusy(b) {
    streaming = b;
    ["#send", "#hint", "#reveal", "#failed", "#newchat"].forEach((s) => { const el = $(s); if (el && b) el.disabled = true; });
  }

  async function sendChat(action, text = "") {
    if (streaming || !quest) return;
    const pid = quest.pid, chat = $("#chat");
    const labels = { hint: `Hint ${(prob(pid).hints || 0) + 1}/3`, reveal: "Reveal solution", fail: "Submission failed", start: quest.boss ? "Guardian challenged" : "Quest accepted" };
    if (labels[action] || text) chat.appendChild(msgEl("user", text, labels[action]));
    const out = msgEl("oracle", ""); out.querySelector(".body").classList.add("typing");
    chat.appendChild(out); scrollChat();
    setBusy(true);
    let acc = "";
    try {
      const r = await fetch(`/api/chat/${pid}`, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action, text, boss: quest.boss }) });
      if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error(j.error || "The Oracle is silent."); }
      const reader = r.body.getReader(), dec = new TextDecoder(); let buf = "";
      for (;;) {
        const { value, done } = await reader.read(); if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf("\n\n")) >= 0) {
          const line = buf.slice(0, i); buf = buf.slice(i + 2);
          if (!line.startsWith("data: ")) continue;
          const ev = JSON.parse(line.slice(6));
          if (ev.text) { acc += ev.text; out.querySelector(".body").innerHTML = md(acc); if (quest && quest.pid === pid) scrollChat(); }
          if (ev.error) throw new Error(ev.error);
        }
      }
    } catch (e) {
      out.querySelector(".body").innerHTML = `<p style="color:var(--red)">${esc(e.message)}${action === "chat" ? " Your message is back in the box; press SEND to retry." : ""}</p>`;
      if (action === "chat") retryText = text;
    } finally {
      out.querySelector(".body").classList.remove("typing");
      streaming = false;
      await refresh();
      if (quest && quest.pid === pid) {  // update hint pips/buttons without wiping the chat
        const html = $("#chat").innerHTML; renderQuest(); $("#chat").innerHTML = html; scrollChat();
        if (retryText) { $("#ask").value = retryText; retryText = ""; }
      }
    }
  }

  // ---------- modals ----------
  function modal(html, onMount) {
    $("#modal-box").innerHTML = html; $("#modal").classList.remove("hidden");
    if (onMount) onMount($("#modal-box"));
    const f = $("#modal-box").querySelector("input, textarea, button"); if (f) f.focus();
  }
  function closeModal() { $("#modal").classList.add("hidden"); if (ambushTimer) { clearInterval(ambushTimer); ambushTimer = null; } }
  $("#modal").addEventListener("mousedown", (e) => { if (e.target.id === "modal" && !ambushTimer) closeModal(); });

  function confirmModal(title, text, okLabel, onOk) {
    modal(`<h2>${esc(title)}</h2><p>${esc(text)}</p><div class="row" style="justify-content:flex-end">
      <button id="m-cancel">CANCEL</button><button class="danger" id="m-ok">${esc(okLabel)}</button></div>`, (b) => {
      b.querySelector("#m-cancel").onclick = closeModal;
      b.querySelector("#m-ok").onclick = () => { closeModal(); onOk(); };
    });
  }

  function failModal() {
    modal(`<h2>LeetCode said no</h2>
      <p>No penalty: failed attempts are how you learn. Paste the failing test case or error, and your code if you like. The Oracle will help you find the bug without rewriting it for you.</p>
      <textarea id="f-text" rows="8" placeholder="Wrong Answer
Input: nums = [3,3], target = 6
Output: []  Expected: [0,1]

class Solution: ..."></textarea>
      <div class="row" style="justify-content:flex-end;margin-top:10px"><button id="m-cancel">CANCEL</button><button class="danger" id="m-ok">ASK THE ORACLE</button></div>`, (b) => {
      b.querySelector("#m-cancel").onclick = closeModal;
      b.querySelector("#m-ok").onclick = () => { const t = b.querySelector("#f-text").value.trim(); closeModal(); Sfx.hit(); sendChat("fail", t); };
    });
  }

  function acceptModal() {
    const q = prob(quest.pid);
    const pick = { time: "", space: "" };
    modal(`<h2>Accepted on LeetCode?</h2>
      <p>Paste your accepted Python solution and state its complexity. ${V.ai ? "The Oracle reviews it for Pythonic style, and a correct complexity earns <b>+5 XP</b>." : "<i>Offline: no code review or complexity bonus without an API key.</i>"}</p>
      <textarea id="a-code" rows="10" placeholder="class Solution:
    def ...(self, ...):"></textarea>
      ${["time", "space"].map((k) => `<div class="bigo" data-k="${k}"><span class="pix">${k.toUpperCase()}</span>
        ${["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)", "O(2^n)", "not sure"].map((o) => `<button type="button" data-v="${o}">${o}</button>`).join("")}</div>`).join("")}
      <p class="note">Not sure? Count the loops: one pass is O(n), a loop inside a loop is O(n^2). Space counts the extra lists/sets/dicts you build.</p>
      <p class="note">Honor system: only claim it once LeetCode shows <b>Accepted</b>.</p>
      <div class="row" style="justify-content:flex-end"><button id="m-cancel">CANCEL</button><button class="primary" id="m-ok">CLAIM REWARD</button></div>`, (b) => {
      b.querySelector("#m-cancel").onclick = closeModal;
      b.querySelectorAll(".bigo").forEach((g) => g.querySelectorAll("button").forEach((x) => x.onclick = () => {
        g.querySelectorAll("button").forEach((y) => y.classList.remove("on")); x.classList.add("on");
        pick[g.dataset.k] = x.dataset.v === "not sure" ? "" : x.dataset.v; Sfx.select();
      }));
      b.querySelector("#m-ok").onclick = async (ev) => {
        ev.target.disabled = true; ev.target.textContent = "...";
        const sub = { problem_id: q.id, code: b.querySelector("#a-code").value, time: pick.time, space: pick.space };
        try {
          const res = await api("/api/accept", { method: "POST", body: { ...sub, boss: quest.boss } });
          await refresh();
          showReward(res, q, sub);
        } catch (e) { toast(esc(e.message)); ev.target.disabled = false; ev.target.textContent = "CLAIM REWARD"; }
      };
    });
  }

  function reviewHTML(r) {
    return `${r.takeaway ? `<div class="card takeaway"><h3>REMEMBER THIS</h3><p>${inline(r.takeaway)}</p></div>` : ""}
      <div class="card"><h3>ORACLE'S REVIEW</h3><p>${inline(r.praise)}</p>
      <p>${r.complexity_correct ? "<span style='color:var(--green)'>Complexity correct: +5 XP.</span>" : "<span style='color:var(--gold)'>Complexity not quite.</span>"} ${inline(r.complexity_note)}</p>
      ${r.pythonic_tips.length ? `<h3>PYTHON TIPS</h3><ul>${r.pythonic_tips.map((t) => `<li>${inline(t)}</li>`).join("")}</ul>` : "<p class='note'>Clean, idiomatic Python. Nothing to add.</p>"}</div>`;
  }

  async function loadReview(box, sub) {
    box.innerHTML = `<div class="card"><h3>ORACLE'S REVIEW</h3><p class="typing">The Oracle is reading your code</p></div>`;
    try {
      const { review, bonus } = await api("/api/review", { method: "POST", body: sub });
      if (!box.isConnected) return;
      box.innerHTML = reviewHTML(review);
      if (bonus && bonus.xp) { await refresh(); Sfx.coin(); toast(`+${bonus.xp} XP complexity bonus!`); }
    } catch (e) {
      if (!box.isConnected) return;
      box.innerHTML = `<div class="card"><p class="note">${esc(e.message)}</p><button id="rv-retry">TRY REVIEW AGAIN</button></div>`;
      box.querySelector("#rv-retry").onclick = () => loadReview(box, sub);
    }
  }

  function showReward(res, q, sub) {
    const ev = (res.events || []).map((e) => {
      const p = pat(e.pattern);
      return { unlocked: `New region unlocked: ${p.place}`, cleared: `${p.place} cleared, Guardian unlocked`, mastered: `★ ${p.name} mastered`, boss: `Guardian of ${p.place} defeated` }[e.type];
    }).filter(Boolean);
    const next = nextQuest();
    modal(`<h2 class="center">${res.counted ? "QUEST COMPLETE" : "NOT YET"}</h2>
      <div class="bigxp">+${res.xp} XP</div>
      <p class="center note">${esc((res.notes || []).join(" · "))}</p>
      ${res.message ? `<p>${esc(res.message)}</p>` : ""}
      ${ev.map((e) => `<p class="event center">${esc(e)}</p>`).join("")}
      <div id="rv"></div>
      ${res.review_error ? `<p class="note">${esc(res.review_error)}</p>` : ""}
      ${res.counted && !res.review_pending && !res.review_error && V.ai ? `<p class="note">Tip: paste your code next time and the Oracle will review it (+5 XP if your Big-O is right).</p>` : ""}
      <div class="row" style="justify-content:flex-end"><button id="m-ok">BACK TO MAP</button>
        ${next ? `<button class="primary" id="m-next">▶ NEXT: ${esc(next.title.toUpperCase())}</button>` : ""}</div>`, (b) => {
      if (res.review_pending) loadReview(b.querySelector("#rv"), sub);
      b.querySelector("#m-ok").onclick = () => { closeModal(); renderLocation(q.pattern); celebrate(res); };
      if (next) b.querySelector("#m-next").onclick = () => { closeModal(); renderLocation(q.pattern); celebrate(res); setTimeout(goNext, 400); };
    });
  }

  // ---------- ambush ----------
  let ambushTimer = null;
  async function ambushModal(patternId) {
    let a;
    modal(`<h2>Something stirs...</h2><p class="typing">A Bug is summoning a problem</p>`);
    try { a = await api("/api/ambush" + (patternId ? `?pattern=${patternId}` : "")); }
    catch (e) { closeModal(); toast(esc(e.message)); return; }
    Sfx.alarm();
    const mon = Sprites.get("bug"), c = document.createElement("canvas");
    c.width = mon.width * 6; c.height = mon.height * 6;
    const g = c.getContext("2d"); g.imageSmoothingEnabled = false; g.drawImage(mon, 0, 0, c.width, c.height);
    c.className = "monster"; c.style.width = "108px";
    modal(`<h2 class="center">${a.scheduled ? "AMBUSH!" : "PRACTICE DUEL"}</h2><div id="mon"></div>
      <p class="center note">Which pattern defeats this Bug? Name it before the timer runs out.</p>
      <div class="statement">${esc(a.statement)}</div>
      <div class="timer"><div id="tbar" style="width:100%"></div></div>
      <div class="opts">${a.options.map((o) => `<button data-o="${o.id}">${esc(o.name)}</button>`).join("")}</div>
      <div id="a-result"></div>`, (b) => {
      b.querySelector("#mon").appendChild(c);
      c.animate([{ transform: "translateY(0)" }, { transform: "translateY(-6px)" }], { duration: 400, iterations: Infinity, direction: "alternate", easing: "steps(3)" });
      const start = Date.now(), total = a.seconds * 1000;
      let answered = false;
      const answer = async (choice) => {
        if (answered) return; answered = true;
        clearInterval(ambushTimer); ambushTimer = null;
        b.querySelectorAll("[data-o]").forEach((x) => (x.disabled = true));
        let res;
        try { res = await api("/api/ambush", { method: "POST", body: { token: a.token, choice } }); }
        catch (e) { toast(esc(e.message)); closeModal(); return; }
        b.querySelectorAll("[data-o]").forEach((x) => {
          if (x.dataset.o === res.answer) x.classList.add("right");
          else if (x.dataset.o === choice) x.classList.add("wrong");
        });
        res.passed ? Sfx.coin() : Sfx.hit();
        await refresh();
        const more = V.reviews_due.length > 0;
        b.querySelector("#a-result").innerHTML = `<div class="card">
          <h3>${res.passed ? "BUG SQUASHED!" : choice ? "THE BUG BITES!" : "TOO SLOW!"}</h3>
          <p>It was <b>${esc(res.answer_name)}</b>. The tell: ${inline(res.tell)}</p>
          <p class="note">${res.scheduled ? (res.passed ? `+${res.xp} XP. This pattern returns on ${res.next_due}.` : `No penalty, but it comes back tomorrow (${res.next_due}).`) : `Practice round${res.xp ? `: +${res.xp} XP` : ""}.`}</p></div>
          <div class="row" style="justify-content:flex-end">${more ? `<button class="danger" id="next">NEXT AMBUSH (${V.reviews_due.length})</button>` : ""}<button class="primary" id="done">CONTINUE</button></div>`;
        b.querySelector("#done").onclick = () => { closeModal(); if (!quest) renderLocation(World.playerAt || V.player.pos); celebrate(res); };
        if (more) b.querySelector("#next").onclick = () => { celebrate(res); ambushModal(); };
      };
      b.querySelectorAll("[data-o]").forEach((x) => (x.onclick = () => answer(x.dataset.o)));
      ambushTimer = setInterval(() => {
        const left = Math.max(0, total - (Date.now() - start));
        const bar = b.querySelector("#tbar"); if (bar) bar.style.width = (100 * left) / total + "%";
        if (left <= 0) answer(null);
      }, 250);
    });
  }

  // ---------- info modals ----------
  function spellbookModal() {
    const html = V.patterns.map((p) => p.unlocked
      ? `<div class="card"><h3>${esc(p.name.toUpperCase())}</h3>${p.spells.map((s) => `<div class="spell"><b>${esc(s.name)}</b><pre><code>${esc(s.code)}</code></pre><div class="note">${inline(s.note)}</div></div>`).join("")}</div>`
      : `<div class="card note">??? · unlock ${esc(p.place)} to learn these spells</div>`).join("");
    modal(`<div class="row spread"><h2>PYTHON SPELLBOOK</h2><button id="m-x">CLOSE</button></div>
      <p class="note">Every idiom here shows up again and again on LeetCode. New pages appear as you unlock regions.</p>${html}`,
      (b) => b.querySelector("#m-x").onclick = closeModal);
  }

  function progressModal() {
    const rows = V.patterns.map((p) => `<div style="margin-bottom:10px;${p.unlocked ? "" : "opacity:.45"}">
      <div class="row spread"><span>${p.mastered ? "★ " : p.cleared ? "✓ " : ""}${esc(p.name)}</span><span class="note">${p.solved}/${p.total}${p.due ? ` · ambush ${p.due}` : ""}</span></div>
      <div class="progress"><div style="width:${(100 * p.solved) / p.total}%"></div></div></div>`).join("");
    const log = V.log.slice(-8).reverse().map((l) => {
      if (l.type === "accept") return `${l.date} · solved #${l.problem} +${l.xp} XP${l.boss ? " (Guardian)" : ""}`;
      if (l.type === "review") return `${l.date} · ambush ${pat(l.pattern).name}: ${l.passed ? "won" : "lost"}`;
      if (l.type === "fail") return `${l.date} · attempt on #${l.problem}`;
      if (l.type === "reveal") return `${l.date} · revealed #${l.problem}`;
      return "";
    }).filter(Boolean);
    modal(`<div class="row spread"><h2>JOURNEY</h2><button id="m-x">CLOSE</button></div>
      <p>${V.totals.solved}/150 problems · ${V.totals.mastered}/${V.patterns.length} patterns mastered · ${V.player.xp} XP · streak ${V.player.streak}</p>
      ${rows}<h3>RECENT</h3>${log.length ? `<ul>${log.map((l) => `<li>${esc(l)}</li>`).join("")}</ul>` : "<p class='note'>Your story hasn't started yet.</p>"}`,
      (b) => b.querySelector("#m-x").onclick = closeModal);
  }

  function helpModal() {
    modal(`<div class="row spread"><h2>HOW TO PLAY</h2><button id="m-x">CLOSE</button></div>
      <ul>
        <li><b>Walk</b> by clicking a region, or with the arrow keys / WASD along the roads.</li>
        <li><b>Quests</b> are real LeetCode problems. Solve them in Python on LeetCode, then come back and press <b>ACCEPTED!</b>. LeetCode is the judge.</li>
        <li><b>The Oracle</b> (Gemini) tutors you Socratically. It won't hand you the answer, but it helps you get there.</li>
        <li><b>Hints</b> cost 30% of the quest's XP each. After 3 hints you may <b>Reveal</b> the solution, but you only earn XP by re-solving it from scratch the next day.</li>
        <li><b>Clear</b> a region with 3 solves to open the roads beyond. Then face its <b>Guardian</b>: no hints, double XP.</li>
        <li><b>Ambushes</b> are spaced-repetition reviews. A Bug describes a new problem and you name the pattern in 30 seconds. Win and it returns later (1→3→7→14→30 days); lose and it returns tomorrow.</li>
        <li><b>Mastery ★</b>: 3 solves with ≤1 hint (one Medium or harder) plus an Ambush won 7+ days after your first solve.</li>
      </ul>
      <p class="note">XP: Easy 10 · Medium 25 · Hard 50 · +5 for correct complexity. Keys: <span class="kbd">N</span> next quest <span class="kbd">B</span> spellbook <span class="kbd">J</span> journey <span class="kbd">?</span> help <span class="kbd">ESC</span> close.</p>`,
      (b) => b.querySelector("#m-x").onclick = closeModal);
  }

  function quickStartModal() {
    modal(`<h2>HOW IT WORKS</h2>
      <ol class="steps">
        <li>Pick a quest. It's a real LeetCode problem.</li>
        <li>Tell the Oracle your idea. Stuck? Take a hint.</li>
        <li>Solve it on LeetCode in Python, then press <b>ACCEPTED!</b> for XP.</li>
      </ol>
      <p class="note">That's it. Every day, aim for <b>one quest</b>. Press <span class="kbd">?</span> any time for the full rules.</p>
      <div class="row" style="justify-content:flex-end"><button class="primary" id="m-ok">▶ FIRST QUEST</button></div>`, (b) => {
      b.querySelector("#m-ok").onclick = () => { closeModal(); goNext(); };
    });
  }

  function nameModal() {
    modal(`<h2>WELCOME TO PYQUEST</h2>
      <p>A realm of 18 regions and 150 trials, mapped from the NeetCode roadmap. You'll learn Python and algorithms by solving real LeetCode problems, with the Oracle as your guide.</p>
      <label>What shall we call you, Pythonista?<input type="text" id="n-name" maxlength="20" placeholder="Ada"></label>
      <div class="row" style="justify-content:flex-end;margin-top:12px"><button class="primary" id="m-ok">BEGIN</button></div>`, (b) => {
      const go = async () => {
        await api("/api/name", { method: "POST", body: { name: b.querySelector("#n-name").value } });
        await refresh(); Sfx.levelup(); renderLocation(V.player.pos); quickStartModal();
      };
      b.querySelector("#m-ok").onclick = go;
      b.querySelector("#n-name").onkeydown = (e) => { if (e.key === "Enter") go(); };
    });
  }

  // ---------- world callbacks ----------
  const tip = $("#tooltip");
  function onHover(p, e) {
    if (!p) { tip.classList.add("hidden"); return; }
    const wrap = $("#world-wrap").getBoundingClientRect();
    const status = !p.unlocked ? "Sealed" : p.mastered ? "★ Mastered" : p.cleared ? "Cleared" : `${p.solved}/${p.total} solved`;
    tip.innerHTML = `<span class="pix">${esc(p.place)}</span>${esc(p.name)} · ${status}${V.reviews_due.includes(p.id) ? " · <b style='color:var(--red)'>Ambush!</b>" : ""}`;
    tip.classList.remove("hidden");
    const x = Math.min(e.clientX - wrap.left + 14, wrap.width - tip.offsetWidth - 6);
    tip.style.left = x + "px"; tip.style.top = e.clientY - wrap.top + 14 + "px";
  }
  function onBlocked(id) {
    const p = pat(id);
    const need = p.prereqs.map(pat).filter((q) => !q.cleared).map((q) => q.place);
    Sfx.hit();
    toast(`<b>${esc(p.place)}</b> is sealed. Clear ${need.map(esc).join(" and ")} first.`);
  }
  async function onArrive(id) {
    tab = "quests";
    try { await api("/api/travel", { method: "POST", body: { pattern: id } }); await refresh(); } catch (e) {}
    renderLocation(id);
    if (pendingQuest && prob(pendingQuest).pattern === id) { const p = pendingQuest; pendingQuest = null; openQuest(p, false); return; }
    pendingQuest = null;
    if (V.reviews_due.includes(id)) toast("A Bug blocks the road! Press <b>FIGHT</b> to review this pattern.");
  }

  // ---------- canvas sizing ----------
  function fit() {
    const wrap = $("#world-wrap"), c = $("#world");
    const s = Math.min((wrap.clientWidth - 16) / World.W, (wrap.clientHeight - 16) / World.H);
    const scale = s >= 1 ? Math.floor(s) : s;
    c.style.width = World.W * scale + "px"; c.style.height = World.H * scale + "px";
  }
  window.addEventListener("resize", fit);

  // ---------- keys ----------
  document.addEventListener("keydown", (e) => {
    const typing = /INPUT|TEXTAREA/.test(document.activeElement.tagName);
    if (e.key === "Escape" && !$("#modal").classList.contains("hidden") && !ambushTimer) { closeModal(); return; }
    if (typing || !$("#modal").classList.contains("hidden") || !V) return;
    const dirs = { ArrowUp: [0, -1], w: [0, -1], ArrowDown: [0, 1], s: [0, 1], ArrowLeft: [-1, 0], a: [-1, 0], ArrowRight: [1, 0], d: [1, 0] };
    if (dirs[e.key]) { e.preventDefault(); World.step(...dirs[e.key]); return; }
    if (e.key === "b" || e.key === "B") spellbookModal();
    if (e.key === "j" || e.key === "J") progressModal();
    if (e.key === "?") helpModal();
    if (e.key === "n" || e.key === "N") goNext();
  });

  $("#chip-book").onclick = spellbookModal;
  $("#chip-help").onclick = helpModal;
  $("#chip-solved").onclick = progressModal;
  $("#chip-streak").onclick = progressModal;
  $("#chip-due").onclick = () => (V.reviews_due.length ? ambushModal() : toast("No Bugs are due. Practice duels appear at regions you've visited."));
  $("#chip-mute").onclick = () => { Sfx.toggle(); renderHUD(); };

  // ---------- boot ----------
  (async () => {
    World.init($("#world"), { onArrive, onHover, onBlocked });
    fit();
    try { await refresh(); }
    catch (e) { $("#panel").innerHTML = `<div class="panel-body"><p>Couldn't reach the PyQuest server. Is <code>python server.py</code> running?</p></div>`; return; }
    fit();
    if (!V.player.name) nameModal();
    renderLocation(V.player.pos);
  })();
})();
