// Eight kinds of men: the 1,000 men of the release test, each living every type once. Writes data/types.csv.
#include <atomic>
#include <cstdio>
#include <string>
#include <thread>
#include "people.hpp"
using namespace drop;

int main(int argc, char **argv) {
  constexpr int N = 1000, F = sizeof TYPES / sizeof *TYPES;
  std::vector<double> v(N * F); std::atomic<int> k{0}; std::vector<std::thread> pool;
  for (unsigned i = 0; i < std::max(1u, std::thread::hardware_concurrency()); i++)
    pool.emplace_back([&] { for (int j; (j = k++) < N * F;) { auto p = person(2, j / F); v[j] = run(p.man, apply(p.habit, TYPES[j % F])); } });
  for (auto &t : pool) t.join();
  std::string path = std::string(argc > 1 ? argv[1] : "data") + "/types.csv";
  FILE *o = fopen(path.c_str(), "w"); if (!o) { perror(path.c_str()); return 1; }
  fprintf(o, "man"); for (auto &f : TYPES) fprintf(o, ",%s", f.name); fprintf(o, "\n");
  for (int i = 0; i < N; i++) { fprintf(o, "%d", i); for (int f = 0; f < F; f++) fprintf(o, ",%.1f", v[i * F + f]); fprintf(o, "\n"); }
  fclose(o); printf("%d simulated trips to the bathroom\n", N * F);
}
