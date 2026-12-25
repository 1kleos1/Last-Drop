const { Sim, EARTH, FINGER, DROP_UL, ramp, rad, clamp } = LastDrop, $ = id => document.getElementById(id);
const cv = $("c"), g = cv.getContext("2d"), pen = Marker(g);
const DRY = 10, MOVES = ["shake", "sweep", "bow", "zip"], DAY_ONE = Date.UTC(2026, 11, 23);
let sim, W, H, k, ox, oy, demo = null, mode = "free", man, grab, aim, bow, script, over, start, falling, lastOut, swing, half, log, shakes, sweeps, clock, face, idle, good, bad, bowed, plan, spotAt = null, soaked = 0;

// ---- small tools ----
const seeded = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
let random = Math.random; const rnd = (a, b) => a + (b - a) * random();
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem("lastdrop." + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem("lastdrop." + k, JSON.stringify(v)); } catch {} } };
const say = t => { if ($("say").textContent !== t) $("say").textContent = t; };
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
const today = () => Math.max(1, Math.floor((Date.now() - DAY_ONE) / 864e5) + 1);

// ---- sound, off until asked for ----
let audio = null, sound = false;
function blip(from, to, len, vol, type = "sine") {
  if (!sound) return; audio ??= new (window.AudioContext || window.webkitAudioContext)();
  const t = audio.currentTime, o = audio.createOscillator(), v = audio.createGain(); o.type = type;
  o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + len);
  v.gain.setValueAtTime(vol, t); v.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(v).connect(audio.destination); o.start(t); o.stop(t + len);
}
$("sound").onclick = () => { sound = !sound; $("sound").textContent = sound ? "Sound on" : "Sound off"; $("sound").setAttribute("aria-pressed", String(sound)); blip(500, 900, .09, .15); };

// ---- the collection ----
const TYPE = Object.fromEntries(TYPES.map(t => [t.id, t]));
for (const t of TYPES) {
  const b = document.createElement("button"), p = document.createElement("span"), l = document.createElement("small"); p.style.backgroundImage = `url(cards/${t.id}.png)`; l.textContent = t.name.slice(4); b.append(p, l);
  b.dataset.id = t.id; b.title = `Watch ${t.name.toLowerCase()} do it`; b.onclick = () => { history.replaceState(null, "", "#" + t.id); mode = "free"; demo = t; deal(); }; $("types").append(b);
}
function paintTypes() {
  const got = store.get("types", []); for (const b of $("types").children) { b.classList.toggle("got", got.includes(b.dataset.id)); b.setAttribute("aria-pressed", String(!!demo && demo.id === b.dataset.id)); }
  $("found").textContent = `${got.length} of 8 found`;
}
// What he did decides who he is.
const kind = () => bowed ? "gentleman" : good >= 3 ? "perfectionist" : good ? "plumber" : bad ? "skimmer" : shakes >= 12 ? "helicopter" : shakes ? "shaker" : idle > 25 ? "scroller" : "rusher";

// ---- a new man ----
function deal() {
  if (mode === "daily") { const r = seeded(today() * 7919); random = r; } else random = Math.random;
  man = { rise: rnd(14, 30), climb: rnd(22, 32), hang: rnd(42, 68), free_len: rnd(50, 80), r_bulb: rnd(4, 5.5), r_pen: rnd(2.2, 3), drag: rnd(1, 4), grip: rnd(.1, .5), couple: rnd(0, .2), reflex: rnd(0, .4) };
  random = Math.random;
  sim = new Sim(man); grab = script = null; aim = bow = shakes = sweeps = swing = half = clock = idle = good = bad = 0; bowed = false; over = false; falling = []; log = [];
  for (let i = 0; i < 6000; i++) sim.step();                    // the three polite seconds
  start = sim.left(); soaked = 0; face = { until: 0, look: null }; lastOut = sim.out; $("end").classList.remove("on"); $("bow").setAttribute("aria-pressed", "false");
  for (const b of MOVES) $(b).disabled = !!demo; plan = demo ? PLANS[demo.id].slice() : [];
  document.body.style.setProperty("--sky", sky()); $("where").textContent = mode === "daily" ? `Man ${today()}` : demo ? demo.name : "Last drop";
  $("free").setAttribute("aria-selected", String(mode === "free")); $("daily").setAttribute("aria-selected", String(mode === "daily"));
  say(demo ? demo.say : "I'm done. Get the rest out before I zip up."); paintTypes(); fit();
  const done = mode === "daily" && store.get("daily", null); if (done && done.day === today()) { over = true; for (const b of MOVES) $(b).disabled = true; card(done); }
}
$("free").onclick = () => { mode = "free"; demo = null; deal(); }; $("daily").onclick = () => { mode = "daily"; demo = null; deal(); };
const sky = () => demo ? demo.sky : "#C0F904";
const PLANS = { rusher: [.8, "zip"], shaker: [.8, ...Array(8).fill("shake"), .5, "zip"], helicopter: [.5, ...Array(26).fill("shake"), .4, "zip"], scroller: [27, "zip"], skimmer: [.8, "skim", "skim", .4, "zip"],
  plumber: [.8, "sweep", "sweep", "shake", "shake", .4, "zip"], perfectionist: [.8, ...Array(5).fill("sweep"), "shake", .4, "zip"], gentleman: [.8, "bow", 4, "bow", 1, "shake", .4, "zip"] };

function fit() {
  const r = cv.getBoundingClientRect(), d = Math.min(3, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0);
  const tall = H > W; k = tall ? Math.min(W / 124, H * .66 / 100) : Math.min(W * .66 / 122, H / 108); ox = tall ? W / 2 - 50 * k : W * .39; oy = (tall ? 24 : 26) * k;
  face0 = tall ? { x: W * .2, y: H - 14, k: Math.min(W * .36, H * .3) / 500 } : { x: W * .165, y: H - 16, k: Math.min(W * .3, H * .74) / 500 };
}
let face0 = { x: 0, y: 0, k: .1 };
addEventListener("resize", fit);

// ---- drawing ----
function shape() {                                              // centreline on screen
  const p = [], h = sim.hands; let x = 0, y = 0;
  for (let i = 0; i < sim.n; i++) {
    const a = Math.atan2(sim.ty[i], sim.tx[i]) + h.phi * sim.w[i] - h.tip, c = Math.cos(a), s = Math.sin(a);
    x += c; y += s; p.push({ x: ox + x * k, y: oy - y * k, nx: -s, ny: -c, up: c >= 0 || i < 30 ? 1 : -1, s: i + .5 });
  }
  return p;
}
const FAT = 1.35, SKINNY = 2.3;
function draw(now) {
  const p = shape(), h = sim.hands, ink = demo && (demo.id === "scroller" || demo.id === "helicopter") ? "#fff" : INK; pen.boil = Math.floor(now / 190) % 3; g.fillStyle = sky(); g.fillRect(0, 0, W, H);
  const sq = i => 1 - .72 * h.press * Math.max(0, 1 - ramp(Math.abs(p[i].s - h.finger) / 8 - .5)), R = i => sim.R[i] * FAT * k * sq(i), lw = Math.max(3.5, 1.05 * k);
  const at = (i, f, more = 0) => { const q = p[i], r = (R(i) + more * k) * f; return [q.x + q.nx * r, q.y + q.ny * r]; };
  const a0 = Math.atan2(sim.ty[0], sim.tx[0]) - h.tip, bx = -Math.cos(a0) * 18 * k, by = Math.sin(a0) * 18 * k, up = q => [q[0] + bx, q[1] + by];
  const hose = more => { const u = [], v = []; for (let i = 0; i < p.length; i += 2) { u.push(at(i, 1, more)); v.push(at(i, -1, more)); } u.push(at(p.length - 1, 1, more)); v.push(at(p.length - 1, -1, more)); return [up(u[0]), ...u, ...v.reverse(), up(v[v.length - 1])]; };
  pen.shape(hose(SKINNY), SKY, lw); pen.shape(hose(0), "#fff", lw * .8);
  const full = i => { let v = 0, c = 0; for (let j = Math.max(0, i - 2); j <= Math.min(sim.n - 1, i + 2); j++) { v += Math.min(1, sim.A[j] / sim.cap0[j]); c++; } return v / c; };
  for (let i = 0; i < p.length;) {                              // liquid, filled from the low side
    if (full(i) < .045) { i++; continue; }
    const a = i; while (i < p.length && full(i) >= .045) i++;
    if (i - a < 3) continue; const o = []; for (let j = a; j < i; j++) o.push(at(j, -p[j].up)); for (let j = i; j-- > a;) o.push(at(j, (-1 + 2 * full(j)) * p[j].up)); pen.shape(o, PEE, lw * .55);
  }
  for (const f of [1, -1]) pen.line(p.map((_, i) => at(i, f)), lw * .8);
  pen.line([at(0, 1), at(0, -1)], lw);
  // finger
  const under = s => { const i = clamp(Math.round(s), 0, sim.n - 1), q = p[i], e = Math.min(0, s), d = R(i) + (SKINNY + 5.4) * k; return [q.x - q.nx * d * q.up + e * k * .4, q.y - q.ny * d * q.up - e * k, q]; };
  const show = h.press > .02 || (grab && grab.kind === "finger"), hint = !show && !over && !bow && !demo; let [fx, fy, fq] = under(show ? h.finger : 0);
  if (!show) { let low = 0; for (let i = 0; i < sim.pivot; i++) low = Math.max(low, at(i, -1)[1]); fx = p[0].x + 1 * k; fy = low + 11 * k; }
  if (show || hint) {
    g.save(); g.translate(fx, fy); g.rotate(show ? Math.atan2(-fq.ny * fq.up, -fq.nx * fq.up) - Math.PI / 2 : .12);
    const pill = (w, y0, y1) => { const o = [], r = w / 2; for (let i = 0; i <= 8; i++) o.push([-r * Math.cos(i * Math.PI / 8), y0 + r - r * Math.sin(i * Math.PI / 8)]); for (let i = 0; i <= 8; i++) o.push([r * Math.cos(i * Math.PI / 8), y1 - r + r * Math.sin(i * Math.PI / 8)]); return o; };
    pen.shape(pill(9.6 * k, -4.8 * k, 17 * k), SKY, lw); pen.shape(pill(5 * k, -3 * k, 2.6 * k), "#fff", lw * .7); g.restore();
  }
  g.fillStyle = ink; g.font = `800 ${clamp(3.1 * k, 14, 24)}px Shantell`; g.textBaseline = "middle"; g.textAlign = "left";
  if (hint) { g.fillText("Press and slide", fx + 8 * k, fy + 9 * k); pen.line([[fx + 8 * k, fy + 3 * k], [fx + 25 * k, fy + 3 * k]], lw, ink); pen.line([[fx + 22 * k, fy], [fx + 25 * k, fy + 3 * k], [fx + 22 * k, fy + 6 * k]], lw, ink); }
  const mid = p[Math.round(sim.n * .8)]; if (hint && !grab && !script) { g.textAlign = "center"; const tall = H > W, X = mid.x + (tall ? -20 : 17) * k, Y = mid.y + (tall ? 5 : -7) * k; g.fillText("Grab and", X, Y); g.fillText("shake", X, Y + 4.6 * k); }
  for (const f of falling) { const s = 1.4 * k * (f.r || 1); pen.drop(f.x, f.y, s, lw * .6); }
  // him
  const t = now / 1000, eye = spotAt || (show ? [fx, fy] : [draw.tip ? draw.tip.x : W, H * .5]), ex = eye[0] - face0.x, ey = eye[1] - (face0.y - 130 * face0.k), e = Math.hypot(ex, ey) || 1, dry = Math.round(sim.left() / DROP_UL) <= DRY;
  const look = over ? (dry ? "happy" : "worried") : face.until > t ? face.look : Math.abs(h.phi) > .1 ? "yell" : show ? "flat" : bow ? "relief" : demo && demo.id === "scroller" ? "flat" : "worried"; soaked += ((over && !dry ? clamp(.8 + sim.left() / DROP_UL * .03, .9, 2.2) : 0) - soaked) * .12;
  drawMan(pen, face0.x, face0.y, face0.k, { look, wet: soaked > .05 ? soaked : 0, gaze: over ? [0, 0] : [ex / e, ey / e], turn: h.phi * .35 + h.tip * .35, blink: t % 3.7 < .13, gear: demo && demo.id });
  draw.p = p; draw.tip = p[p.length - 1];
}
const feel = (look, secs) => { face = { look, until: performance.now() / 1000 + secs }; };

// ---- hands ----
const near = (x, y, lo, hi) => { let b = 1e9, s = 0; for (const q of draw.p) if (q.s >= lo && q.s <= hi) { const d = Math.hypot(q.x - x, q.y - y); if (d < b) b = d, s = q.s; } return [s, b]; };
const spot = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
cv.addEventListener("pointerdown", e => {
  if (over) return; const [x, y] = spot(e), [, far] = near(x, y, sim.pivot + 14, 1e9), [, close] = near(x, y, 0, sim.pivot);
  try { cv.setPointerCapture(e.pointerId); } catch {} cv.classList.add("held"); script = null; half = 0;
  grab = far < close && far < 22 * k ? { kind: "tip" } : { kind: "finger", s: x < draw.p[0].x + 2 * k ? -8 : near(x, y, 0, sim.base)[0], press: 0 };
  if (grab.kind === "finger") grab.from = grab.s; move(e); e.preventDefault();
});
function move(e) {
  if (!grab) return; const [x, y] = spot(e);
  if (grab.kind === "tip") { const q = draw.p[Math.round(sim.pivot)], a = Math.atan2(q.y - y, x - q.x), a0 = -rad(sim.m.hang) - sim.hands.tip; aim = clamp(Math.atan2(Math.sin(a - a0), Math.cos(a - a0)), -.62, .62); }
  else grab.want = x < draw.p[0].x + 2 * k && y > draw.p[0].y ? -8 : near(x, y, Math.max(0, grab.s - 40), grab.s + 40)[0];
}
cv.addEventListener("pointermove", e => { spotAt = spot(e); move(e); }); cv.addEventListener("pointerleave", () => { spotAt = null; });
function drop() { if (!grab) return; if (grab.kind === "finger" && sim.hands.finger - grab.from > 20) swept(grab.from, sim.hands.finger); grab = null; aim = 0; cv.classList.remove("held"); }
cv.addEventListener("pointerup", drop); cv.addEventListener("pointercancel", drop);
function swept(from, to) {
  sweeps++; log.push("👉"); const late = from > sim.scrotum - 1.4 * FINGER; if (late) bad++; else good++; if (demo) return;
  say(late ? "You started on top of the puddle, so you pushed nothing. Start further back." : good < 2 ? "That moved it. Once more: some always slips back." : good < 3 ? "That is what the NHS says. I could zip now." : "You are enjoying this.");
}
const act = { bow() { bow = bow ? 0 : 1; $("bow").setAttribute("aria-pressed", String(!!bow)); if (!bow) return; bowed = true; log.push("🙇"); if (!demo) say("Tip the pelvis far enough and the bend is no longer a bend."); }, zip: () => finish() };
for (const m of ["shake", "sweep", "skim"]) act[m] = () => { script = { kind: m, t: 0 }; };
for (const m of MOVES) $(m).onclick = act[m];

function hands(dt) {
  const h = sim.hands; let s = aim, fin = null;
  if (script) {
    script.t += dt;
    if (script.kind === "shake") { s = .36 * Math.sin(2 * Math.PI * 3.5 * script.t); if (script.t > 1 / 3.5) { script = null; s = 0; } }
    else {
      const a = sim.scrotum - (script.kind === "skim" ? 0 : 3) * FINGER, to = sim.base, run = (to - a) / 48, q = script.t;
      fin = [a + 48 * clamp(q - .2, 0, run), .92 * ramp(q / .2) * (1 - ramp((q - .2 - run) / .2))]; if (q > run + .5) { swept(a, to); script = null; }
    }
  }
  const K = 55 + (demo && demo.id === "helicopter" ? 20 : 0), al = K * K * (s - h.phi) - 1.6 * K * h.om;      // a hand is a spring with opinions
  h.om += al * dt; h.phi += h.om * dt; h.al = al;
  if (Math.abs(h.phi) > .13 && Math.sign(h.phi) !== swing) {
    swing = Math.sign(h.phi);
    if (++half % 2 === 0) { shakes++; log.push("👋"); if (demo) return; if (shakes === 4) feel("sad", 1.5), say("The tip moves. The puddle is bolted to the pelvis and does not."); if (shakes === 12) feel("scared", 2), say("Twelve shakes. The study tried a hundred. It did not help him either."); }
  }
  if (grab && grab.kind === "finger") { grab.press = Math.min(.92, grab.press + dt * 6); grab.s += clamp((grab.want ?? grab.s) - grab.s, -90 * dt, 90 * dt); fin = [grab.s, grab.press]; }
  h.finger = fin ? fin[0] : -1e9; h.press = fin ? fin[1] : 0;
  h.tip += clamp(bow * rad(38) - h.tip, -1.1 * dt, 1.1 * dt);
}

// ---- the verdict ----
const squash = a => { const out = []; for (const m of a) { const l = out[out.length - 1]; if (l && l[0] === m) l[1]++; else out.push([m, 1]); } return out.map(([m, n]) => n > 3 ? `${m}×${n} ` : m.repeat(n)).join(""); };
function finish() {
  if (over) return; over = true; grab = script = null; aim = 0; for (const b of MOVES) $(b).disabled = true;
  const n = Math.round(sim.left() / DROP_UL), dry = n <= DRY;       // judge him by the number he can see
  blip(180, 1400, .22, .12, "sawtooth"); setTimeout(() => dry ? blip(660, 990, .25, .15) : blip(300, 90, .5, .2), 260);
  const res = { day: today(), type: demo ? demo.id : kind(), demo: !!demo, n, from: Math.round(start / DROP_UL), dry, pairs: !dry ? 0 : n <= 4 ? 3 : n <= 7 ? 2 : 1, moves: squash(log) || "🤷", secs: Math.round(clock), daily: mode === "daily" };
  if (!demo) { const d = store.get("types", []); res.fresh = !d.includes(res.type); if (res.fresh) store.set("types", [...d, res.type]); paintTypes(); }
  if (res.daily) { const s = store.get("streak", { day: 0, n: 0 }); res.streak = dry ? (s.day === today() - 1 ? s.n + 1 : 1) : 0; store.set("streak", { day: today(), n: res.streak }); store.set("daily", res); }
  setTimeout(() => card(res), 1100);
}
function card(res) {
  const pair = on => `<svg viewBox="0 0 100 84"><path d="M9 6h82l5 70-36 2-10-28-9 28-37-3z" fill="${on ? "#fff" : "none"}" stroke="#000" stroke-width="8" stroke-linejoin="round"/>${on ? '<path d="M9 6h82l1 15H8z" fill="#1E1F55" stroke="#000" stroke-width="6" stroke-linejoin="round"/>' : ""}</svg>`;
  const w = TYPE[res.type], got = store.get("types", []).length; $("card").src = `cards/${w.id}.png`; $("card").alt = `${w.name}. ${w.line.join(" ")}`;
  $("floor").className = "floor" + (res.dry ? " dry" : ""); $("verdict").textContent = res.dry ? "Dry!" : "Wet."; $("who").textContent = res.demo ? `That was ${w.name.toLowerCase()}` : `You are ${w.name.toLowerCase()}`; $("log").textContent = res.moves;
  $("rate").innerHTML = [1, 2, 3].map(i => pair(res.pairs >= i)).join(""); $("rate").setAttribute("aria-label", `${res.pairs} of 3 pairs`);
  $("why").textContent = `${res.from} drops at the start, ${res.n} left.` + (res.daily ? (res.streak > 1 ? ` ${res.streak} dry days in a row.` : " A new man arrives at midnight UTC.") : res.demo ? " Can you do better?" : got === 8 ? " You have been all eight men." : res.fresh ? ` New card, ${got} of 8.` : "");
  $("again").textContent = res.daily ? "Free play" : res.demo ? "My turn" : "Next man"; $("share").textContent = "Copy result"; $("end").classList.add("on"); $("again").focus({ preventScroll: true });
  $("again").onclick = () => { if (res.daily) mode = "free"; demo = null; history.replaceState(null, "", location.pathname + location.search); deal(); };
  $("share").onclick = async () => {
    const text = `${res.daily ? `Last Drop, man ${res.day}\n` : ""}${res.demo ? "" : "I am "}${w.name} ${w.emoji}\n${res.moves}\n${"🩲".repeat(res.pairs) || "💦"} ${plural(res.n, "drop")} left\n${location.protocol === "file:" ? "https://1kleos1.github.io/Last-Drop/" : location.origin + location.pathname}`;
    try { await navigator.clipboard.writeText(text); $("share").textContent = "Copied"; } catch { prompt("Copy your result", text); }
    window.__shared = text;
  };
}

// ---- the clock ----
let last = 0;
function frame(now) {
  const dt = Math.min(.034, (now - last) / 1000 || 0); last = now;
  const fast = demo && demo.id === "scroller" && !over ? 5 : 1; if (!over && (grab || script || log.length)) clock += dt; else if (!over) idle += dt * fast;
  if (!over && !demo && !log.length && !grab && !script) { if (idle > 12 && idle < 13) say("Take your time. I will be on my phone."); if (idle > 25 && idle < 26) say("Has it been a while? It has been a while."); }
  if (!over && !script && plan.length) { if (typeof plan[0] === "number") { plan[0] -= dt * fast; if (plan[0] <= 0) plan.shift(); } else act[plan.shift()](); }
  const steps = Math.round(dt * fast / sim.dt); for (let i = 0; i < steps; i++) { hands(sim.dt); sim.step(); }
  while (sim.out - lastOut > DROP_UL) {
    lastOut += DROP_UL; if (falling.length > 60 || !draw.tip) continue; const q = draw.tip, a = Math.atan2(q.nx, -q.ny);
    falling.push({ x: draw.tip.x + rnd(-1, 1) * k, y: draw.tip.y + rnd(0, 3) * k, v: 40, r: rnd(.8, 1.3) }); blip(rnd(520, 760), 260, .07, .1); feel("relief", .7);
  }
  for (const f of falling) { f.v += 1500 * dt; f.y += f.v * dt; }
  falling = falling.filter(f => f.y < H + 20);
  $("n").textContent = Math.round(sim.left() / DROP_UL); draw(now); requestAnimationFrame(frame);
}
const host = location.hostname.match(/^(.+)\.github\.io$/), repo = host ? `https://github.com/${host[1]}/${location.pathname.split("/")[1]}` : "../README.md";
$("repo").innerHTML = `<a href="${repo}">Read the postmortem</a> to see how 1,000 other men did.`;
demo = TYPE[location.hash.slice(1)] || null; if (location.hash === "#daily") mode = "daily";
deal(); requestAnimationFrame(frame); document.fonts && document.fonts.ready.then(fit);
window.__game = { deal, get sim() { return sim; }, get p() { return draw.p; } };
