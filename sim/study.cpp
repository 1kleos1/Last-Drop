// Runs every experiment in the postmortem and writes data/*.csv.
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <thread>
#include "people.hpp"
using namespace drop;

static long runs = 0;
static void parallel(int n, const std::function<void(int)> &f) {
  std::atomic<int> k{0}; std::vector<std::thread> t; runs += n;
  for (unsigned i = 0; i < std::max(1u, std::thread::hardware_concurrency()); i++)
    t.emplace_back([&] { for (int j; (j = k++) < n;) f(j); });
  for (auto &x : t) x.join();
}

int main(int argc, char **argv) {
  std::string dir = argc > 1 ? argv[1] : "data";
  auto open = [&](const char *f) { FILE *o = fopen((dir + "/" + f).c_str(), "w"); if (!o) { perror(f); exit(1); } return o; };
  constexpr int NF = sizeof FIXES / sizeof *FIXES, TUNE = 1, FRESH = 2;

  { // 1. How many shakes would it take? 200 men.
    const int S[] = {0, 1, 2, 3, 5, 8, 12, 20, 35, 60, 100}; const int N = 200, K = 11;
    std::vector<double> v(N * K);
    parallel(N * K, [&](int j) { auto p = person(TUNE, j / K); auto r = p.habit; r.shakes = S[j % K]; v[j] = run(p.man, r); });
    FILE *o = open("shakes.csv"); fprintf(o, "man,shakes,left_ul\n");
    for (int j = 0; j < N * K; j++) fprintf(o, "%d,%d,%.1f\n", j / K, S[j % K], v[j]); fclose(o); }

  { // 2. Where should the fingers start? 200 men, 17 places.
    const int N = 200, K = 17; std::vector<double> v(N * K);
    parallel(N * K, [&](int j) { auto p = person(TUNE, j / K); auto r = p.habit; r.start = .25 * (j % K); r.sweeps = 2; r.shakes = 3; v[j] = run(p.man, r); });
    FILE *o = open("start.csv"); fprintf(o, "man,fingers_behind,left_ul\n");
    for (int j = 0; j < N * K; j++) fprintf(o, "%d,%.2f,%.1f\n", j / K, .25 * (j % K), v[j]); fclose(o); }

  { // 3. What would shaking need? One reference man, 8 shakes.
    const int F = 29, C = 26; std::vector<double> v(F * C);
    parallel(F * C, [&](int j) { Man m; Routine r; m.couple = .04 * (j / F); r.freq = 1 + .25 * (j % F); r.shakes = 8; v[j] = run(m, r); });
    FILE *o = open("resonance.csv"); fprintf(o, "coupling,freq_hz,left_ul\n");
    for (int j = 0; j < F * C; j++) fprintf(o, "%.2f,%.2f,%.1f\n", .04 * (j / F), 1 + .25 * (j % F), v[j]); fclose(o); }

  { // 4. The bow. 200 men, pelvis tipped 0 to 60 degrees, no hands.
    const int N = 200, K = 13; std::vector<double> v(N * K);
    parallel(N * K, [&](int j) { auto p = person(TUNE, j / K); auto r = p.habit; r.lean = 5 * (j % K); r.shakes = 3; v[j] = run(p.man, r); });
    FILE *o = open("bow.csv"); fprintf(o, "man,lean_deg,left_ul\n");
    for (int j = 0; j < N * K; j++) fprintf(o, "%d,%d,%.1f\n", j / K, 5 * (j % K), v[j]); fclose(o); }

  { // 5. How firmly? 200 men, two sweeps.
    const double S[] = {.5, .6, .7, .75, .8, .85, .9, .925, .95, .975, .99}; const int N = 200, K = 11; std::vector<double> v(N * K);
    parallel(N * K, [&](int j) { auto p = person(TUNE, j / K); auto r = p.habit; r.seal = S[j % K]; r.sweeps = 2; r.shakes = 3; v[j] = run(p.man, r); });
    FILE *o = open("seal.csv"); fprintf(o, "man,seal,left_ul\n");
    for (int j = 0; j < N * K; j++) fprintf(o, "%d,%.3f,%.1f\n", j / K, S[j % K], v[j]); fclose(o); }

  { // 6. The release test. 1,000 men nobody has tuned anything on, every fix, same man each time.
    const int N = 1000; std::vector<double> v(N * NF);
    parallel(N * NF, [&](int j) { auto p = person(FRESH, j / NF); v[j] = run(p.man, apply(p.habit, FIXES[j % NF])); });
    FILE *o = open("release.csv"); fprintf(o, "man,rise,climb,hang,free_len,r_bulb,r_pen,drag,grip,coupling,reflex,start,speed,seal,freq,amp");
    for (auto &f : FIXES) fprintf(o, ",%s", f.name); fprintf(o, "\n");
    for (int i = 0; i < N; i++) { auto p = person(FRESH, i); auto &m = p.man; auto &h = p.habit;
      fprintf(o, "%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f,%.3f,%.3f,%.4f,%.3f,%.3f", i, m.rise, m.climb, m.hang, m.free_len, m.r_bulb, m.r_pen, m.drag, m.grip, m.couple, m.reflex, h.start, h.speed, h.seal, h.freq, h.amp);
      for (int k = 0; k < NF; k++) fprintf(o, ",%.1f", v[i * NF + k]); fprintf(o, "\n"); }
    fclose(o); }

  { // 7. Does the answer depend on the grid? First 100 of those men, three resolutions.
    const double D[][2] = {{2, 1e-3}, {1, 5e-4}, {.5, 2.5e-4}}; const int N = 100, P[] = {3, 7}; std::vector<double> v(N * 6);
    parallel(N * 6, [&](int j) { auto p = person(FRESH, j / 6); auto &d = D[j % 3]; v[j] = run(p.man, apply(p.habit, FIXES[P[j % 6 / 3]]), d[0], d[1]); });
    FILE *o = open("grid.csv"); fprintf(o, "man,fix,ds_mm,left_ul\n");
    for (int j = 0; j < N * 6; j++) fprintf(o, "%d,%s,%.1f,%.1f\n", j / 6, FIXES[P[j % 6 / 3]].name, D[j % 3][0], v[j]); fclose(o); }

  printf("%ld simulated trips to the bathroom\n", runs);
}
