// Tiny chiptune sound effects with WebAudio (no files).
const Sfx = (() => {
  let ctx = null;
  let muted = false;
  try { muted = localStorage.getItem("pyquest-muted") === "1"; } catch (e) {}

  function ac() {
    if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }
  function tone(freq, dur, { type = "square", vol = 0.06, at = 0, slide = 0 } = {}) {
    if (muted) return;
    try {
      const a = ac(), t = a.currentTime + at;
      const o = a.createOscillator(), g = a.createGain();
      o.type = type; o.frequency.setValueAtTime(freq, t);
      if (slide) o.frequency.linearRampToValueAtTime(freq + slide, t + dur);
      g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02);
    } catch (e) {}
  }
  const seq = (notes, step = 0.08, opts = {}) => notes.forEach((f, i) => tone(f, step * 1.2, { ...opts, at: i * step }));
  return {
    get muted() { return muted; },
    toggle() { muted = !muted; try { localStorage.setItem("pyquest-muted", muted ? "1" : "0"); } catch (e) {} return muted; },
    select: () => tone(660, 0.06, { vol: 0.04 }),
    step: () => tone(180, 0.03, { type: "triangle", vol: 0.03 }),
    coin: () => seq([988, 1319], 0.07),
    levelup: () => seq([523, 659, 784, 1047, 784, 1047], 0.09, { vol: 0.07 }),
    hit: () => tone(220, 0.25, { type: "sawtooth", slide: -150, vol: 0.06 }),
    alarm: () => seq([880, 660, 880, 660], 0.09, { vol: 0.05 }),
    unlock: () => seq([392, 523, 659, 784], 0.07),
    hint: () => seq([523, 784], 0.06, { type: "triangle", vol: 0.06 }),
  };
})();
