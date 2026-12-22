[![The Last Drop: postmortem of a buffer that never got flushed](media/hero.png)](https://1kleos1.github.io/Last-Drop/)

<p align="center">
  <a href="https://1kleos1.github.io/Last-Drop/"><b>Play it</b></a> &nbsp;|&nbsp;
  <a href="https://x.com/1kleos1/status/2135042435210445136"><b>Watch the film</b></a> &nbsp;|&nbsp;
  <a href="docs/MODEL.md"><b>Read the model</b></a> &nbsp;|&nbsp;
  <a href="data"><b>Get the data</b></a>
</p>

[![boxers](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)

You finish. You shake. You zip up. Then the last drop arrives, in your boxers.

This repo treats that as a production bug. It has a fluid simulation, 1,000 virtual men, a root cause, a patch, and regression tests for underwear.

```diff
  stream.end()
- shake(8)
+ wait(seconds=3)
+ sweep(from="three fingers behind the scrotum", to="base of the penis", times=2)
+ shake(3)
  zip()
```

![The same man twice. Eight shakes leave 40 drops behind. Two sweeps leave 5.](media/shake-vs-sweep.gif)

*The same man, twice, straight from the solver. [As a video](media/shake-vs-sweep.mp4).*

## Incident summary

| Incident | LD-001 |
| --- | --- |
| **Symptom** | Output written to boxers after `zip()` |
| **Root cause** | The pipe has a U-bend. The last of the stream sits in it, and nothing calls `flush()` |
| **Failed fix** | `shake()`, retried up to 100 times. It moves the wrong end of the pipe |
| **Fix** | Press behind the bend and slide forward, twice |
| **Result** | 867 of 1,000 virtual men left wet by 8 shakes, 347 by 2 sweeps. Nobody got worse |
| **Status** | Duplicate. [Fixed upstream by the NHS](#this-was-already-fixed-upstream) years ago. Nobody read the release notes |

## The film

[![Four scenes from the film](media/film.jpg)](https://x.com/1kleos1/status/2135042435210445136)

The film went out on X on 21 December 2026 and passed 14 million views in a little over a day. It is an illustration, and says so on screen. Readers then [added a note](https://x.com/1kleos1/status/2135042435210445136) saying the post oversold it. Fair. So we built the simulation the film didn't have, and ran our own post through it.

| The post said | The simulation and the literature say |
| --- | --- |
| "every man has" it | **No.** Surveys range from 7% to 58% |
| "the drop hides in a bend" | **Yes.** After a 3 second wait, 95% of what is left in our reference man sits in the bend or on the climb out of it |
| "even 8 shakes can't reach it" | **Close.** 8 shakes rescued 6 men in 1,000 |
| "the 3-finger fix" | **It works, if you press properly.** It isn't ours, and it isn't new |

![Surveys: 58.1% in Finland, 22.4% in Taiwan, 6.8% in Poland](figures/1-every-man.png)

*The three surveys asked different men different questions, so read this as a range and not a ranking. [Sources](#sources).*

## Root cause

A man's pipe leaves the bladder heading down, turns forward under the pubic bone, climbs a little, then goes over the top and out. Plumbers build that shape on purpose. It is the trap under your sink.

When the stream stops, gravity empties everything past the top of the climb. Whatever is before it has to go uphill, and doesn't. A muscle around the bend is supposed to squeeze it dry. When that muscle is late or weak, you have a puddle and a false sense of security.

The puddle then waits for you to walk away.

## The failed fix

The part you shake is not the part that holds the puddle. The bend is anchored to the pelvis, and the tip is not.

![After 100 shakes the median man still has 21 of his 22 drops. After 2 sweeps he has 6.](figures/2-one-hundred-shakes.png)

What if the bend did move? We checked that too. There is a sweet spot near three shakes a second, where the puddle starts to slosh in time. But even if every bit of the shake reached the bend, 13 of the reference man's 40 drops would stay.

![Heat map of shake rate against how much of the shake reaches the bend](figures/4-what-shaking-would-need.png)

## The patch

1. **Wait** a few seconds.
2. **Press** your fingertips up behind the scrotum, about three finger-widths back.
3. **Slide** forward to the base of the penis, keeping the pressure on.
4. **Repeat** once. Some always slips back under your fingers.
5. **Shake**, gently. What you moved is now in the part that shaking can reach.

Where you start matters more than how fast you go. Begin right behind the scrotum and you are already ahead of the puddle.

![Starting three fingers back leaves 6 drops. Starting right behind the scrotum leaves 21.](figures/3-where-to-start.png)

The advice to start three fingers back has a good safety margin. In our model two is just enough and three costs nothing.

## The release test

Tuning happened on one crowd of 200 men. The release test used 1,000 new ones, with their own bends, muscles, grip and bad habits. Every man tried every fix.

![1,000 pairs of boxers under four fixes](figures/6-the-release-test.png)

| Fix | Left behind, median | Drops | Wet boxers |
| --- | ---: | ---: | ---: |
| Do nothing | 1.15 mL | 23 | 873 of 1,000 |
| Wait 30 seconds | 1.13 mL | 23 | 863 of 1,000 |
| 8 shakes | 1.14 mL | 23 | 867 of 1,000 |
| 20 shakes | 1.13 mL | 23 | 862 of 1,000 |
| 1 sweep, 3 shakes | 0.50 mL | 10 | 495 of 1,000 |
| **2 sweeps, 3 shakes** | 0.37 mL | 7 | **347 of 1,000** |
| 3 sweeps, 3 shakes | 0.32 mL | 6 | 269 of 1,000 |
| 30° bow, 3 shakes | 0.37 mL | 7 | 282 of 1,000 |

*"Wet" means more than 10 drops, 0.5 mL, still in the pipe at the end. We picked that line before the release test. It measures risk, not actual leaks.*

Against 8 shakes, two sweeps moved 520 men from wet to dry and none the other way. All 1,000 kept less.

## Unexpected workaround: the bow

We tried one more thing as a joke. If the puddle is stuck behind a hill, tip the hill.

![Tipping the pelvis 40 degrees leaves 5 drops and 1% of men wet](figures/5-the-bow.png)

It works better than the patch. At 40° only 2 of 200 men stay wet, with no hands involved. The catch is that the *pelvis* has to tip, and bending your back doesn't count. We found no trial of this in humans, and you would be bowing to a toilet.

## Known issues

- **It depends on a firm finger.** This is the weakest part of the result. If your fingers close less than about 80% of the pipe, the sweep does almost nothing. At 90% or more, 11 of 421 men stayed wet. We assumed 80 to 98%, and found no measurement to check it against.

  ![Wet boxers against how far the fingers close the tube](figures/7-how-firmly.png)

- **The crowd is unlucky by design.** Many of our men have weak muscles, so 87% wet is not an estimate of how common this is. The surveys above are.
- **The pipe is stiff and always open.** A real one is soft and closes when empty.
- **The anchor is an assumption.** We let at most 20% of a shake reach the bend.
- **One dimension.** Good for where a puddle goes, poor for splashes.
- **No real men were tested.** Real trials exist, and they are below.

Halving the grid moved the median result by about 2 microlitres at most. Equations, ranges and the reasons for them are in [docs/MODEL.md](docs/MODEL.md).

## This was already fixed upstream

The sweep is called **urethral milking**. The film adapted it from [RDaSH NHS Foundation Trust](https://www.rdash.nhs.uk/services/specialist-continence/pelvic-floor-dysfunction/post-micturition-dribble/), and England's health guidance body, NICE, [says men with this problem should be taught it](https://www.nice.org.uk/guidance/qs45/chapter/Quality-statement-5-Conservative-management-urethral-milking). One NHS leaflet even describes urine ["trapped in the U-bend"](https://www.wsh.nhs.uk/CMS-Documents/Patient-leaflets/UrologyDepartment/5403-1PostMicturitionDribble(AfterDribble).pdf). They had the root cause all along.

There is a better long-term fix too. In a [1997 trial](https://pesquisa.bvsalud.org/bvsdip/resource/pt/mdl-9202555) of 49 men, milking cut urine loss by 2.9 g after 13 weeks. **Pelvic floor exercises cut it by 4.7 g.** Counselling alone did nothing. The sweep empties the buffer. The exercises train the muscle that should have done it for you.

## When to page a human

A few drops are common and usually harmless. See a doctor if it is new or getting worse, if it burns, if there is blood, if you struggle to start or to empty, or if you leak at other times. This repo is a physics joke with real physics in it. It is not medical advice.

## Run it

You need a C++17 compiler. On Windows, use WSL.

```sh
git clone https://github.com/1kleos1/Last-Drop.git
cd Last-Drop
make

./lastdrop --shake 8               # watch it fail, in your terminal
./lastdrop --sweep 2 --shake 3     # watch it work
./lastdrop --man 42 --bow 30       # any of the 1,000 men, bowing
```

Check our work:

```sh
python3 -m unittest discover tests -v   # boxers, and the study numbers on this page
node tests/parity.mjs                   # the game and the study give the same answer
mkdir -p out && ./study out            # all 20,754 simulations, about 10 minutes
```

Redraw the pictures with `pip install matplotlib numpy` and `python3 figures/make.py`. Open `docs/index.html` to play offline.

| Folder | What is in it |
| --- | --- |
| [`sim/`](sim) | The solver, the virtual men, the experiments, the terminal viewer |
| [`docs/`](docs) | The game, and the model written down |
| [`data/`](data) | Every simulated trip to the bathroom |
| [`figures/`](figures) | The pictures, and the scripts that draw them |
| [`tests/`](tests) | Regression tests for boxers |

Found a leak? [Open an issue](../../issues/new/choose).

## Sources

- **Finland, 58.1%.** Pöyhönen et al., *Scand J Urol Nephrol* 2012. [doi:10.3109/00365599.2012.702786](https://doi.org/10.3109/00365599.2012.702786)
- **Taiwan, 22.4%.** Liu, Ko and Ho, *Urological Science* 2023. [doi:10.4103/UROS.UROS_110_22](https://doi.org/10.4103/UROS.UROS_110_22)
- **Poland, 6.8%.** Population survey of people aged 40 and over. [PMC7666180](https://pmc.ncbi.nlm.nih.gov/articles/PMC7666180), Table 2
- **The trial.** Paterson, Pinnock and Marshall, *Br J Urol* 1997;79(6):892–897. [Abstract](https://pesquisa.bvsalud.org/bvsdip/resource/pt/mdl-9202555)
- **The muscle.** Dorey, *Physiotherapy* 2002;88(4):225–234. [Abstract](https://uwe-repository.worktribe.com/output/1080490)

## Credits

[@1kleos1](https://x.com/1kleos1) asked the question and made the film with GPT-6.3 Astra. The simulation, the game and the pictures here were built with Claude. The NHS did the actual medicine. The idea of giving a bathroom problem a proper repo comes from [Poseidon's Kiss](https://github.com/noclipepe/poseidons-kiss), which has the other end covered.

Code is [MIT](LICENSE). Fonts are Overpass, under the [Open Font License](figures/fonts/OFL.txt).
