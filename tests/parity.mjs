// The game and the study must agree about the same man.   node tests/parity.mjs
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
const { Sim } = createRequire(import.meta.url)("../docs/drop.js");

const cases = [["8 shakes", ["--shake", "8"], { shakes: 8 }], ["2 sweeps", ["--sweep", "2", "--shake", "3"], { sweeps: 2, shakes: 3 }],
               ["wrong start", ["--sweep", "2", "--shake", "3", "--start", "1"], { sweeps: 2, shakes: 3, start: 1 }], ["30° bow", ["--bow", "30", "--shake", "3"], { lean: 30, shakes: 3 }],
               ["skimmer", ["--type", "skimmer"], { sweeps: 2, shakes: 3, start: 0 }], ["gentleman", ["--type", "gentleman"], { lean: 40, shakes: 3 }]];
let bad = 0;
for (const [name, flags, routine] of cases) {
  const cpp = parseFloat(execFileSync("./lastdrop", ["--quiet", ...flags], { encoding: "utf8" })), js = new Sim().follow(routine) / 1000;
  const ok = Math.abs(cpp - js) <= 0.005; bad += !ok;
  console.log(`${ok ? "ok  " : "FAIL"}  ${name.padEnd(12)} C++ ${cpp.toFixed(3)} mL   JavaScript ${js.toFixed(3)} mL`);
}
process.exit(bad ? 1 : 0);
