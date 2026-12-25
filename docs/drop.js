// The solver from sim/drop.hpp, line for line, so the game and the study share one bend.
// tests/parity.mjs checks that both give the same answer.
(function (root) {
  const EARTH = 9810, PI = Math.PI, FINGER = 17, PAD = 16, DROP_UL = 50;
  const rad = d => d * PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const ramp = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

  const MAN = { rise: 22, climb: 27, hang: 55, free_len: 65, r_bulb: 4.5, r_pen: 2.6, drag: 2, grip: .25,
                nu: .8, gamma: 5.4e4, couple: .05, reflex: 0, g: EARTH };
  const ROUTINE = { wait: 3, sweeps: 0, start: 3, speed: 40, seal: .9, shakes: 0, freq: 3.5, amp: 20, lean: 0, settle: 1.5 };

  class Sim {
    constructor(man = {}, ds = 1, dt = 5e-4) {
      const m = this.m = { ...MAN, ...man }, turn = 22, over = 24;
      this.ds = ds; this.dt = dt; this.t = 0; this.out = 0;
      this.L = turn + m.climb + over + m.free_len;
      this.scrotum = turn + .75 * m.climb; this.pivot = turn + m.climb + .5 * over; this.base = this.pivot;
      const n = this.n = Math.round(this.L / ds), arr = k => new Float64Array(n + (k || 0));
      Object.assign(this, { x: arr(), y: arr(), tx: arr(), ty: arr(), cap0: arr(), per: arr(), w: arr(), R: arr(),
                            A: arr(), H: arr(), cap: arr(), U: arr(1), Q: arr(1) });
      let px = 0, py = 0;
      for (let i = 0; i < n; i++) {
        const s = (i + .5) * ds;
        const a = -80 + (m.rise + 80) * ramp(s / turn) - (m.rise + m.hang) * ramp((s - turn - m.climb) / over);
        this.tx[i] = Math.cos(rad(a)); this.ty[i] = Math.sin(rad(a));
        this.x[i] = px + this.tx[i] * ds / 2; this.y[i] = py + this.ty[i] * ds / 2;
        px += this.tx[i] * ds; py += this.ty[i] * ds;
        const R = this.R[i] = m.r_pen + (m.r_bulb - m.r_pen) * ramp(s / 8) * (1 - ramp((s - turn - 6) / 26));
        this.cap0[i] = PI * R * R; this.per[i] = 2 * PI * R;
        this.w[i] = ramp((s - this.pivot + 10) / 20);
        this.A[i] = .7 * this.cap0[i] * (s < turn + m.climb ? 1 - m.reflex : 1);
      }
      this.hands = { finger: -1e9, press: 0, phi: 0, om: 0, al: 0, tip: 0 };
    }
    left() { let v = 0; for (const a of this.A) v += a * this.ds; return v; }

    // What the hands do is decided outside: by a script in the study, by you in the game.
    step(h = this.hands) {
      const { n, ds, dt, m, A, U, H, Q, cap, cap0, per, tx, ty, x, y, w } = this;
      const ip = Math.min(n - 1, Math.floor(this.pivot / ds));
      const hx = Math.cos(rad(m.hang)), hy = -Math.sin(rad(m.hang));
      const jolt = m.couple * m.free_len * h.al, fx = jolt * hy, fy = -jolt * hx;
      for (let i = 0; i < n; i++) {
        const d = Math.abs((i + .5) * ds - h.finger) / (PAD / 2);
        cap[i] = cap0[i] * (1 - h.press * (d < 1.5 ? 1 - ramp(d - .5) : 0));
        const f = A[i] / cap[i], D = per[i] / PI, c = Math.max(.2, Math.abs(tx[i]));
        H[i] = m.g * D * Math.min(f, 1) * c + EARTH * 60 * clamp(f - 1, 0, 6);
      }
      for (let i = 1; i <= n; i++) {
        const a = i - 1, b = Math.min(i, n - 1), Af = .5 * (A[a] + A[b]);
        if (Af < 1e-7) { U[i] = 0; continue; }
        const Tx = .5 * (tx[a] + tx[b]), Ty = .5 * (ty[a] + ty[b]), W = .5 * (w[a] + w[b]);
        const c = Math.cos(h.phi * W - h.tip), sn = Math.sin(h.phi * W - h.tip);
        let F = -m.g * (sn * Tx + c * Ty) + fx * Tx + fy * Ty;
        const rx = .5 * (x[a] + x[b]) - x[ip], ry = .5 * (y[a] + y[b]) - y[ip];
        F += W * (h.om * h.om * (rx * Tx + ry * Ty) - h.al * (-ry * Tx + rx * Ty));
        F -= ((i < n ? H[b] : 0) - H[a]) / ds;
        let u = U[i];
        const adv = u > 0 ? u * (u - U[i - 1]) / ds : (i < n ? u * (U[i + 1] - u) / ds : 0);
        const wet = per[a] / Af, stop = m.gamma * m.grip * wet / 40 * dt;
        u += dt * (F - adv);
        u = Math.abs(u) <= stop ? 0 : u - Math.sign(u) * stop;
        u /= 1 + dt * 3 * m.nu * m.drag * wet * wet;
        U[i] = clamp(u, -.45 * ds / dt, .45 * ds / dt);
      }
      U[0] = 0; Q[0] = 0;
      for (let i = 1; i <= n; i++) Q[i] = U[i] > 0 ? U[i] * A[i - 1] : (i < n ? U[i] * A[i] : 0);
      for (let i = 0; i < n; i++) {
        const o = Math.max(0, Q[i + 1]) + Math.max(0, -Q[i]), lim = A[i] * ds / dt;
        if (o > lim) { const k = lim / o; if (Q[i + 1] > 0) Q[i + 1] *= k; if (Q[i] < 0) Q[i] *= k; }
      }
      for (let i = 0; i < n; i++) A[i] += dt / ds * (Q[i] - Q[i + 1]);
      this.out += dt * Q[n]; this.t += dt;
    }

    // The scripted routine from the study. Returns the volume left behind, in uL.
    follow(routine = {}) {
      const r = { ...ROUTINE, ...routine }, h = this.hands;
      const from = Math.max(-PAD, this.scrotum - r.start * FINGER), to = this.base, one = Math.max(0, to - from) / r.speed + .6;
      const t1 = r.wait, t2 = t1 + r.sweeps * one, end = t2 + r.shakes / r.freq + r.settle + (r.lean ? 3 : 0), run = one - .6;
      while (this.t < end) {
        const t = this.t; Object.assign(h, { finger: -1e9, press: 0, phi: 0, om: 0, al: 0 });
        if (t >= t1 && t < t2) {
          const q = (t - t1) % one;
          h.finger = from + r.speed * clamp(q - .2, 0, run);
          h.press = r.seal * ramp(q / .2) * (1 - ramp((q - .2 - run) / .2));
        }
        const q = t - t2, k = 2 * PI * r.freq, a = rad(r.amp);
        if (r.shakes && q >= 0 && q < r.shakes / r.freq) { h.phi = a * Math.sin(k * q); h.om = a * k * Math.cos(k * q); h.al = -a * k * k * Math.sin(k * q); }
        h.tip = rad(r.lean) * ramp((t - t1) / .8) * (1 - ramp((t - end + 1) / .8));
        this.step();
      }
      return this.left();
    }
  }
  const api = { Sim, MAN, ROUTINE, EARTH, FINGER, PAD, DROP_UL, ramp, rad, clamp };
  if (typeof module !== "undefined") module.exports = api; else root.LastDrop = api;
})(this);
