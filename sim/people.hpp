// Virtual men and their habits. Ranges are listed and justified in docs/MODEL.md.
#pragma once
#include <cstdint>
#include "drop.hpp"

namespace drop {

struct Rng {                                 // splitmix64, identical on every compiler
  uint64_t s;
  double next() {
    uint64_t z = (s += 0x9e3779b97f4a7c15ull);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
    return double((z ^ (z >> 31)) >> 11) * 0x1.0p-53;
  }
  double in(double a, double b) { return a + (b - a) * next(); }
};

struct Person { Man man; Routine habit; };

inline Person person(uint64_t crowd, int id) {
  Rng q{crowd * 1000003ull + uint64_t(id) * 7919ull};
  for (int i = 0; i < 4; i++) q.next();
  Person p;
  p.man.rise = q.in(12, 32);    p.man.climb = q.in(20, 34);
  p.man.hang = q.in(40, 75);    p.man.free_len = q.in(45, 85);
  p.man.r_bulb = q.in(3.5, 5.5); p.man.r_pen = q.in(2.0, 3.0);
  p.man.drag = q.in(1, 4);      p.man.grip = q.in(.1, .5);
  p.man.couple = q.in(0, .2);   p.man.reflex = q.in(0, .95);
  p.habit.start = q.in(2, 4);   p.habit.speed = q.in(25, 70);
  p.habit.seal = q.in(.80, .98);
  p.habit.freq = q.in(2.5, 5);  p.habit.amp = q.in(10, 30);
  return p;
}

// Below zero means he does it his own way.
struct Fix { const char *name; double wait; int sweeps, shakes; double lean, start = -1, freq = -1, amp = -1; };
constexpr Fix FIXES[] = {
    {"nothing", 3, 0, 0, 0},   {"wait_30s", 30, 0, 0, 0}, {"shake_3", 3, 0, 3, 0},
    {"shake_8", 3, 0, 8, 0},   {"shake_20", 3, 0, 20, 0}, {"bow_30", 3, 0, 3, 30},
    {"sweep_1", 3, 1, 3, 0},   {"sweep_2", 3, 2, 3, 0},   {"sweep_3", 3, 3, 3, 0}};

constexpr Fix TYPES[] = {                    // eight kinds of men
    {"rusher", 0, 0, 0, 0},                  // already walking
    {"shaker", 3, 0, 8, 0},                  // most of us
    {"helicopter", 3, 0, 100, 0, -1, 5, 30}, // as fast and as wide as anyone in the crowd
    {"scroller", 60, 0, 0, 0},               // one more video
    {"skimmer", 3, 2, 3, 0, 0},              // sweeps, but starts on top of the puddle
    {"plumber", 3, 2, 3, 0},                 // the patch
    {"perfectionist", 3, 5, 3, 0},           // the patch, five times
    {"gentleman", 3, 0, 3, 40}};             // a deep bow

inline Routine apply(Routine h, const Fix &f) {
  h.wait = f.wait; h.sweeps = f.sweeps; h.shakes = f.shakes; h.lean = f.lean;
  if (f.start >= 0) h.start = f.start;
  if (f.freq >= 0) h.freq = f.freq, h.amp = f.amp;
  return h;
}
inline double run(const Man &m, const Routine &r, double ds = 1, double dt = 5e-4) {
  Sim s(m, r, ds, dt); while (!s.done()) s.step(); return s.left();
}

}  // namespace drop
