// Watch one drop in your terminal.   ./lastdrop --shake 8     ./lastdrop --type gentleman
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include "people.hpp"
using namespace drop;

int main(int argc, char **argv) {
  Routine r; Man m; bool quiet = false; const char *trace = nullptr; const Fix *type = nullptr;
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i];
    auto val = [&] { if (i + 1 >= argc) { fprintf(stderr, "%s needs a value\n", a.c_str()); exit(2); } return atof(argv[++i]); };
    if (a == "--shake") r.shakes = int(val());
    else if (a == "--sweep") r.sweeps = int(val());
    else if (a == "--start") r.start = val();
    else if (a == "--seal") r.seal = val();
    else if (a == "--speed") r.speed = val();
    else if (a == "--wait") r.wait = val();
    else if (a == "--bow") r.lean = val();
    else if (a == "--man") { int id = int(val()); if (id < 0 || id > 999) { fprintf(stderr, "--man takes 0 to 999\n"); return 2; } auto p = person(2, id); m = p.man; r.start = p.habit.start; r.speed = p.habit.speed; r.seal = p.habit.seal; r.freq = p.habit.freq; r.amp = p.habit.amp; }
    else if (a == "--type") {
      std::string w = ++i < argc ? argv[i] : ""; type = nullptr;
      for (auto &x : TYPES) if (w == x.name) type = &x;
      if (!type) { fprintf(stderr, "--type takes one of:"); for (auto &x : TYPES) fprintf(stderr, " %s", x.name); fprintf(stderr, "\n"); return 2; }
    }
    else if (a == "--version") { puts("lastdrop 2.0.0, Which One Are You?"); return 0; }
    else if (a == "--quiet") quiet = true;
    else if (a == "--trace") { if (++i < argc) trace = argv[i]; }
    else { printf("usage: lastdrop [--wait s] [--sweep n] [--shake n] [--start fingers] [--seal 0-1]\n"
                  "                [--speed mm/s] [--bow deg] [--man 0-999] [--quiet] [--trace file.csv]\n"
                  "                [--type rusher|shaker|helicopter|scroller|skimmer|plumber|perfectionist|gentleman]\n"); return a != "--help"; }
  }
  r.seal = std::clamp(r.seal, 0., .99); r.speed = std::max(5., r.speed);
  if (type) r = apply(r, *type);
  r.shakes = std::max(0, r.shakes); r.sweeps = std::max(0, r.sweeps); r.wait = std::max(0., r.wait);
  Sim s(m, r); FILE *tr = trace ? fopen(trace, "w") : nullptr;
  if (tr) { fprintf(tr, "t,phi,finger,lean,left"); for (int i = 0; i < s.n; i++) fprintf(tr, ",a%d", i); fprintf(tr, "\n"); }
  const int W = 72, H = 24; const double fps = 30; double next = 0;
  if (!quiet) printf("\033[2J\033[?25l");
  while (!s.done()) {
    if (s.t >= next) {
      next += 1 / fps;
      double tip = rad(r.lean) * ramp((s.t - s.t_sweep) / 0.8) * (1 - ramp((s.t - s.t_end + 1) / 0.8));
      if (tr) { fprintf(tr, "%.4f,%.5f,%.2f,%.4f,%.1f", s.t, s.phi, s.finger, tip, s.left()); for (double a : s.A) fprintf(tr, ",%.3f", a); fprintf(tr, "\n"); }
      if (!quiet) {
        std::vector<std::string> g(H * W, " ");
        double px = 6, py = 26;
        for (int i = 0; i < s.n; i++) {
          double c = std::cos(s.phi * s.w[i] - tip), q = std::sin(s.phi * s.w[i] - tip);
          px += (c * s.tx[i] - q * s.ty[i]) * s.ds; py += (q * s.tx[i] + c * s.ty[i]) * s.ds;
          double R = std::sqrt(s.cap0[i] / PI), f = std::min(1., s.A[i] / s.cap0[i]);
          bool pinch = std::fabs((i + .5) * s.ds - s.finger) < 9;
          double nx = -(q * s.tx[i] + c * s.ty[i]), ny = c * s.tx[i] - q * s.ty[i];
          if (ny < 0) nx = -nx, ny = -ny;
          for (double k = -1.6; k <= 1.6; k += .1) {
            int X = int((px + nx * k * R) * .62), Y = int((34 - py - ny * k * R) * .31);
            if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
            auto &z = g[Y * W + X];
            if (std::fabs(k) > 1.2) { if (z == " ") z = pinch && k < 0 ? "\033[97m█\033[0m" : "\033[34m▒\033[0m"; }
            else if (f > .06 && k < -1 + 2 * f) z = "\033[93m█\033[0m";
          }
        }
        std::string o = "\033[H";
        const char *now = s.t < s.t_sweep ? "wait " : s.t < s.t_shake ? "sweep" : s.t < s.t_shake + r.shakes / r.freq ? "shake" : r.lean ? "bow  " : "zip  ";
        for (int y = 0; y < H; y++) { for (int x = 0; x < W; x++) o += g[y * W + x]; o += "\n"; }
        printf("%s  %5.1f s   %s   %4.1f drops still in there  \n", o.c_str(), s.t, now, s.left() / DROP_UL); fflush(stdout);
        std::this_thread::sleep_for(std::chrono::milliseconds(33));
      }
    }
    s.step();
  }
  if (tr) fclose(tr);
  if (!quiet) printf("\033[?25h");
  bool wet = s.left() > 500;
  printf("%.3f mL left behind (%.0f drops). Boxers: %s\n", s.left() / 1000, s.left() / DROP_UL, wet ? "WET" : "DRY");
  return 0;
}
