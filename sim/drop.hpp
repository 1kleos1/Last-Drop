// The Last Drop: one-dimensional free-surface flow in a curved, squeezable tube.
//
// Units: mm, s, mm^3 (1 mm^3 = 1 uL). Water-like liquid, density divided out.
// s = 0 is the closed external sphincter, s = L is the way out.
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>

namespace drop {

constexpr double EARTH = 9810, PI = 3.14159265358979323846;
constexpr double DROP_UL = 50;               // one drop = 0.05 mL
inline double rad(double d) { return d * PI / 180; }
inline double ramp(double x) { x = std::clamp(x, 0.0, 1.0); return x * x * (3 - 2 * x); }

struct Man {                                 // one virtual anatomy
  double rise = 22;        // deg, how steeply the tube climbs out of the bend
  double climb = 27;       // mm, length of that climb
  double hang = 55;        // deg below horizontal, the free part
  double free_len = 65;    // mm, the free part
  double r_bulb = 4.5;     // mm, lumen radius in the bend
  double r_pen = 2.6;      // mm, lumen radius further on
  double drag = 2;         // wall friction multiplier (1 = smooth round pipe)
  double grip = 0.25;      // contact angle hysteresis, cos(receding) - cos(advancing)
  double nu = 0.8;         // mm^2/s, kinematic viscosity at body temperature
  double gamma = 5.4e4;    // mm^3/s^2, surface tension / density
  double g = EARTH;        // mm/s^2, gravity
  double couple = 0.05;    // share of the shake that reaches the anchored bend
  double reflex = 0;       // share of the bend his own muscle has already emptied
};

struct Routine {                             // what he does about it
  double wait = 3;         // s, pause after the stream stops
  int sweeps = 0;          // forward finger sweeps
  double start = 3;        // finger-widths behind the scrotum
  double speed = 40;       // mm/s
  double seal = 0.9;       // how far the fingers close the tube, 0 to 1
  int shakes = 0;
  double freq = 3.5;       // Hz
  double amp = 20;         // deg, each way
  double lean = 0;         // deg, pelvis tipped forward for the whole routine
  double settle = 1.5;     // s, before measuring
};

constexpr double FINGER = 17;                // mm, one finger-width
constexpr double PAD = 16;                   // mm, length of tube under the fingertips

struct Sim {
  Man m; Routine r;
  double ds, dt, L, s_scrotum, s_pivot, T;
  int n;
  std::vector<double> x, y, tx, ty, cap0, per, w;     // geometry, per cell
  std::vector<double> A, U, H, cap;                   // state
  double t = 0, out = 0, phi = 0, finger = -1e9, bend0 = 0;
  double t_sweep, t_shake, t_end, one_sweep, s_from, s_to;

  Sim(const Man &man, const Routine &rt, double ds_ = 1.0, double dt_ = 5e-4)
      : m(man), r(rt), ds(ds_), dt(dt_) {
    const double turn = 22, over = 24;       // mm of tube spent on each corner
    L = turn + m.climb + over + m.free_len;
    s_scrotum = turn + 0.75 * m.climb;       // back edge of the scrotum
    s_pivot = turn + m.climb + 0.5 * over;   // where the anchored part ends
    n = int(std::round(L / ds));
    x.resize(n); y.resize(n); tx.resize(n); ty.resize(n); cap0.resize(n); per.resize(n); w.resize(n);
    A.assign(n, 0); U.assign(n + 1, 0); H.assign(n, 0); cap.assign(n, 0);
    double px = 0, py = 0;
    for (int i = 0; i < n; i++) {
      double s = (i + .5) * ds;
      double a = -80 + (m.rise + 80) * ramp(s / turn)
                 - (m.rise + m.hang) * ramp((s - turn - m.climb) / over);
      tx[i] = std::cos(rad(a)); ty[i] = std::sin(rad(a));
      x[i] = px + tx[i] * ds / 2; y[i] = py + ty[i] * ds / 2;
      px += tx[i] * ds; py += ty[i] * ds;
      double R = m.r_pen + (m.r_bulb - m.r_pen) * ramp(s / 8) * (1 - ramp((s - turn - 6) / 26));
      cap0[i] = PI * R * R; per[i] = 2 * PI * R;
      w[i] = ramp((s - s_pivot + 10) / 20);
      A[i] = 0.7 * cap0[i];                  // the stream has just stopped
      if (s < turn + m.climb) A[i] *= 1 - m.reflex;
    }
    s_from = std::max(-PAD, s_scrotum - r.start * FINGER);
    s_to = turn + m.climb + 0.5 * over;      // base of the penis
    one_sweep = std::max(0.0, s_to - s_from) / r.speed + 0.6;
    t_sweep = r.wait; t_shake = t_sweep + r.sweeps * one_sweep;
    t_end = t_shake + r.shakes / r.freq + r.settle + (r.lean ? 3 : 0);
  }

  double area(double a, double b) const {
    double v = 0;
    for (int i = 0; i < n; i++) { double s = (i + .5) * ds; if (s >= a && s < b) v += A[i] * ds; }
    return v;
  }
  double left() const { return area(0, 1e9); }
  double bend() const { return area(0, s_pivot - 15); }
  bool done() const { return t >= t_end; }

  void step() {
    // Fingers: a moving pinch that lifts off at the end of every sweep.
    double press = 0; finger = -1e9;
    if (t >= t_sweep && t < t_shake) {
      double q = std::fmod(t - t_sweep, one_sweep), run = one_sweep - 0.6;
      finger = s_from + r.speed * std::clamp(q - 0.2, 0.0, run);
      press = r.seal * ramp(q / 0.2) * (1 - ramp((q - 0.2 - run) / 0.2));
      if (press < 1e-6) finger = -1e9;
    }
    // Shake: the free part swings about the pivot, starting and ending at rest.
    phi = 0; double om = 0, al = 0;
    double q = t - t_shake, dur = r.shakes / r.freq;
    if (r.shakes > 0 && q >= 0 && q < dur) {
      double k = 2 * PI * r.freq, a = rad(r.amp);
      phi = a * std::sin(k * q); om = a * k * std::cos(k * q); al = -a * k * k * std::sin(k * q);
    }
    int ip = std::min(n - 1, int(s_pivot / ds));
    double hx = std::cos(rad(m.hang)), hy = -std::sin(rad(m.hang));   // along the free part
    double root = m.couple * m.free_len * al;                        // jolt passed to the root
    double fx = root * hy, fy = -root * hx;                           // inertial, across the tube
    double tip = rad(r.lean) * ramp((t - t_sweep) / 0.8) * (1 - ramp((t - t_end + 1) / 0.8));

    for (int i = 0; i < n; i++) {
      double s = (i + .5) * ds, d = std::fabs(s - finger) / (PAD / 2);
      cap[i] = cap0[i] * (1 - press * (d < 1.5 ? 1 - ramp((d - .5)) : 0));
      double f = A[i] / cap[i], D = per[i] / PI;
      // Depth while there is room, elastic back-pressure once it is overfull.
      H[i] = m.g * D * std::min(f, 1.0) * std::max(.2, std::fabs(tx[i])) + EARTH * 60 * std::clamp(f - 1, 0.0, 6.0);
    }
    for (int i = 1; i <= n; i++) {
      int a = i - 1, b = std::min(i, n - 1);
      double Af = .5 * (A[a] + A[b]);
      if (Af < 1e-7) { U[i] = 0; continue; }
      double Tx = .5 * (tx[a] + tx[b]), Ty = .5 * (ty[a] + ty[b]), W = .5 * (w[a] + w[b]);
      double c = std::cos(phi * W - tip), sn = std::sin(phi * W - tip);
      double F = -m.g * (sn * Tx + c * Ty) + fx * Tx + fy * Ty;
      double rx = .5 * (x[a] + x[b]) - x[ip], ry = .5 * (y[a] + y[b]) - y[ip];
      F += W * (om * om * (rx * Tx + ry * Ty) - al * (-ry * Tx + rx * Ty));
      F -= ((i < n ? H[b] : 0) - H[a]) / ds;                // past the tip there is only air
      double u = U[i];
      double adv = u > 0 ? u * (u - U[i - 1]) / ds : (i < n ? u * (U[i + 1] - u) / ds : 0);
      double P = per[a], wet = P / Af;
      double hold = m.gamma * m.grip * wet / 40;             // contact lines resist starting
      u += dt * (F - adv);
      double stop = hold * dt;
      u = std::fabs(u) <= stop ? 0 : u - std::copysign(stop, u);
      u /= 1 + dt * 3 * m.nu * m.drag * wet * wet;           // viscous drag, implicit
      U[i] = std::clamp(u, -.45 * ds / dt, .45 * ds / dt);
    }
    U[0] = 0;
    // Upwind transport. A cell can never give more than it holds.
    static thread_local std::vector<double> Q; Q.assign(n + 1, 0);
    for (int i = 1; i <= n; i++) Q[i] = U[i] > 0 ? U[i] * A[i - 1] : (i < n ? U[i] * A[i] : 0);
    for (int i = 0; i < n; i++) {
      double o = std::max(0., Q[i + 1]) + std::max(0., -Q[i]), lim = A[i] * ds / dt;
      if (o > lim) { double k = lim / o; if (Q[i + 1] > 0) Q[i + 1] *= k; if (Q[i] < 0) Q[i] *= k; }
    }
    for (int i = 0; i < n; i++) A[i] += dt / ds * (Q[i] - Q[i + 1]);
    out += dt * Q[n];
    t += dt;
  }
};

}  // namespace drop
