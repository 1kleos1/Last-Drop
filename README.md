<p align="center">
  <a href="https://1kleos1.github.io/Last-Drop/"><img src="media/hero.png" alt="The Last Drop: postmortem of a buffer that never got flushed" width="100%"></a>
</p>

<p align="center">
  <a href="https://1kleos1.github.io/Last-Drop/"><img src="media/button-play.png" alt="Play the game" height="44"></a>
  <a href="https://x.com/1kleos1/status/2135042435210445136"><img src="media/button-film.png" alt="Watch the film" height="44"></a>
  <a href="docs/MODEL.md"><img src="media/button-model.png" alt="Read the model" height="44"></a>
  <a href="data"><img src="media/button-data.png" alt="Get the data" height="44"></a>
</p>

You finish. You shake. You zip up. Then the last drop arrives, in your boxers.

We treated it as a production bug: a fluid simulation, 1,000 virtual men, a root cause and a patch.

```diff
  stream.end()
- shake(8)
+ wait(seconds=3)
+ sweep(start="three fingers behind the scrotum", times=2)
+ shake(3)
  zip()
```

<p align="center">
  <img src="media/shake-vs-sweep.gif" alt="The same man twice. Eight shakes leave 40 drops behind. Two sweeps leave 5." width="88%">
</p>

> [!IMPORTANT]
> **8 shakes left 867 of 1,000 men wet. 2 sweeps left 347.** Nobody got worse.

## See it, then try it

<!-- VIDEO: put the cursor on the empty line below and drop the mp4 here -->

<table>
  <tr>
    <td width="50%"><a href="https://x.com/1kleos1/status/2135042435210445136"><img src="media/film.png" alt="A scene from the film: shaking alone against sweep, then shake"></a></td>
    <td width="50%"><a href="https://1kleos1.github.io/Last-Drop/"><img src="media/game.gif" alt="One round of the game"></a></td>
  </tr>
  <tr>
    <td><b>The film.</b> 14 million views on X in a little over a day.</td>
    <td><b>The game.</b> Real physics, a new man every round.</td>
  </tr>
</table>

The film is an illustration, and says so on screen. Readers added a note that the post oversold it. Fair. So we built the simulation it didn't have, and checked our own post.

| The post said | We found |
| --- | --- |
| "every man has" it | ❌ Surveys range from 7% to 58% |
| "the drop hides in a bend" | ✅ 95% of what is left sits in the bend or on the climb out of it |
| "even 8 shakes can't reach it" | ✅ Nearly. 8 shakes rescued 6 men in 1,000 |
| "the 3-finger fix" | ✅ It works, if you press properly. [It isn't ours](#already-fixed-upstream) |

## Root cause

The pipe has a U-bend, like the trap under a sink. Gravity empties everything past the top of the climb. The rest would have to run uphill, so it stays. A muscle is meant to squeeze it out. When that muscle is late or weak, you have a puddle, and it waits for you to walk away.

Shaking moves the wrong end. The bend is anchored to the pelvis. The tip is not.

![After 100 shakes the median man still has 21 of his 22 drops. After 2 sweeps he has 6.](figures/2-one-hundred-shakes.png)

## The patch

![Wait three seconds. Press three fingers back. Slide forward, then repeat. Shake gently, then zip.](media/how-to.png)

Start behind the puddle, not on top of it. Three fingers back leaves 6 drops. Right behind the scrotum leaves 21.

## The release test

Each pair of boxers is one man. All 1,000 were new to us, with their own bends, muscles and bad habits, and every man tried every fix.

![1,000 pairs of boxers under four fixes](figures/6-the-release-test.png)

| Fix | Drops left | Wet boxers |
| --- | ---: | ---: |
| 8 shakes | 23 | 867 |
| 1 sweep | 10 | 495 |
| **2 sweeps** | **7** | **347** |
| 30° bow | 7 | 282 |

*Drops left is the median. "Wet" means more than 10 drops still in the pipe, a line we picked before the test. [Every fix we tried](docs/MODEL.md#every-fix-all-1000-men).*

### Wait, a bow?

We tried it as a joke. If the puddle is stuck behind a hill, tip the hill. It beats the patch: at 40° only 2 of 200 men stay wet. The *pelvis* has to tip, not just your back, and we found no human trial. You would also be bowing to a toilet.

<details>
<summary><b>Show me the bow</b></summary>
<br>

![Tipping the pelvis 40 degrees leaves 5 drops and 1% of men wet](figures/5-the-bow.png)

</details>

## Known issues

> [!WARNING]
> **It all depends on a firm finger.** Close less than about 80% of the pipe and the sweep does almost nothing. At 90% or more, 11 of 421 men stayed wet. We assumed 80 to 98%, and found no measurement to check it against.

- **Our crowd is unlucky.** Many have weak muscles, so 87% wet is not how common this is.
- **The pipe is stiff and always open.** A real one is soft and closes when empty.
- **The anchor is assumed.** We let at most 20% of a shake reach the bend.
- **No real men were tested.** Real trials exist, and they are just below.

<details>
<summary><b>More pictures: who has it, where to start, how hard to press, what shaking would need</b></summary>
<br>

![Surveys: 58.1% in Finland, 22.4% in Taiwan, 6.8% in Poland](figures/1-every-man.png)

*Three surveys, three sets of questions. Read it as a range, not a ranking.*

![Starting three fingers back leaves 6 drops. Starting right behind the scrotum leaves 21.](figures/3-where-to-start.png)

![Wet boxers against how far the fingers close the tube](figures/7-how-firmly.png)

![Heat map of shake rate against how much of the shake reaches the bend](figures/4-what-shaking-would-need.png)

*Even if the whole shake reached the bend, 13 of the reference man's 40 drops would stay.*

</details>

## Already fixed upstream

The sweep is called **urethral milking**, and it is not new. The film adapted it from [RDaSH NHS Foundation Trust](https://www.rdash.nhs.uk/services/specialist-continence/pelvic-floor-dysfunction/post-micturition-dribble/). NICE, which writes England's health guidance, [says men with this problem should be taught it](https://www.nice.org.uk/guidance/qs45/chapter/Quality-statement-5-Conservative-management-urethral-milking).

There is a better long-term fix. In a [1997 trial](https://pesquisa.bvsalud.org/bvsdip/resource/pt/mdl-9202555) of 49 men, over about three months:

| Treatment | Urine loss reduced by |
| --- | ---: |
| Counselling alone | no improvement |
| Urethral milking | 2.9 g |
| **Pelvic floor exercises** | **4.7 g** |

The sweep empties the buffer. The exercises train the muscle that should have done it for you.

> [!NOTE]
> A few drops are common and usually harmless. See a doctor if it is new or getting worse, if it burns, if there is blood, if you struggle to start or to empty, or if you leak at other times. This is a physics joke with real physics in it, not medical advice.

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

<details>
<summary><b>Check our work</b></summary>
<br>

```sh
python3 -m unittest discover tests -v   # boxers, and the study numbers on this page
node tests/parity.mjs                   # the game and the study give the same answer
mkdir -p out && ./study out             # all 20,754 simulations, about 10 minutes
pip install matplotlib numpy && python3 figures/make.py   # redraw the pictures
```

| Folder | What is in it |
| --- | --- |
| [`sim/`](sim) | The solver, the virtual men, the experiments, the terminal viewer |
| [`docs/`](docs) | The game, and the model written down |
| [`data/`](data) | Every simulated trip to the bathroom |
| [`figures/`](figures) | The pictures, and the scripts that draw them |
| [`tests/`](tests) | Regression tests for boxers |

</details>

<details>
<summary><b>Sources</b></summary>
<br>

- **Finland, 58.1%.** Pöyhönen et al., *Scand J Urol Nephrol* 2012. [doi:10.3109/00365599.2012.702786](https://doi.org/10.3109/00365599.2012.702786)
- **Taiwan, 22.4%.** Liu, Ko and Ho, *Urological Science* 2023. [doi:10.4103/UROS.UROS_110_22](https://doi.org/10.4103/UROS.UROS_110_22)
- **Poland, 6.8%.** Population survey of people aged 40 and over. [PMC7666180](https://pmc.ncbi.nlm.nih.gov/articles/PMC7666180), Table 2
- **The trial.** Paterson, Pinnock and Marshall, *Br J Urol* 1997;79(6):892–897. [Abstract](https://pesquisa.bvsalud.org/bvsdip/resource/pt/mdl-9202555)
- **The muscle.** Dorey, *Physiotherapy* 2002;88(4):225–234. [Abstract](https://uwe-repository.worktribe.com/output/1080490)

</details>

## Credits

[@1kleos1](https://x.com/1kleos1) asked the question and made the film with GPT-6.3 Astra. The NHS did the actual medicine.

Code is [MIT](LICENSE). Fonts are Overpass, under the [Open Font License](figures/fonts/OFL.txt).
