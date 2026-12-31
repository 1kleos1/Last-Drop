# The model

One liquid, one curved tube, one dimension. The state is the wetted area *A(s, t)* and the speed *u(s, t)*, where *s* runs along the tube from the closed sphincter (*s* = 0) to the way out. The code is [`sim/drop.hpp`](../sim/drop.hpp), under 200 lines. The game runs the same equations from [`drop.js`](drop.js).

## Equations

Volume is conserved:

$$\frac{\partial A}{\partial t} + \frac{\partial (uA)}{\partial s} = 0$$

Momentum, per unit mass:

$$\frac{\partial u}{\partial t} + u\frac{\partial u}{\partial s} = \mathbf{f}\cdot\hat{\mathbf{t}} - g\frac{\partial h}{\partial s} - 3k\nu\frac{P^2}{A^2}u - a_c \mathrm{sign}(u)$$

| Term | Meaning |
| --- | --- |
| $\mathbf{f}\cdot\hat{\mathbf{t}}$ | Gravity and shaking, along the tube |
| $h$ | Liquid depth. Past a full tube it becomes a stiff elastic back-pressure |
| $3k\nu P^2/A^2$ | Viscous drag of a layer of thickness *A/P*, times a roughness factor *k* |
| $a_c = \gamma \Delta(\cos\theta) P/(\rho A \ell)$ | Contact lines stick, so thin films stay put. $\ell$ = 40 mm |

**Shaking.** The free part swings about its root by $\varphi(t) = \Phi\sin 2\pi f t$. Liquid in it feels the centrifugal and Euler terms of a rotating frame. The bend feels only a share *c* of the acceleration at the tip.

**Fingers.** A moving pinch, 16 mm wide, that reduces the tube's area by the *seal*. Liquid can still leak back through the gap. Nothing tells the liquid to move forward. It moves because it is squeezed.

**The bow.** Gravity is rotated by the tilt of the pelvis.

## Shape

The centreline starts 80° downwards, turns over 22 mm, climbs, turns over another 24 mm, then hangs. The radius shrinks smoothly from the bend to the free part. Pictures draw the tube 1.35 times wider than it is, so you can see the liquid.

The simulated part is 111 to 165 mm long. Add about 45 mm for the part above the sphincter, which we leave out, and the total is 156 to 210 mm. A study of 422 men [measured a mean of 175.5 mm, range 140 to 225](https://pmc.ncbi.nlm.nih.gov/articles/PMC3507399).

## Virtual men

Each value is drawn uniformly and independently. **Measured** means a source supports it. **Assumed** means we chose something plausible, and you should be suspicious.

| Quantity | Range | Basis |
| --- | --- | --- |
| Climb out of the bend | 12 to 32° over 20 to 34 mm | Assumed |
| Hang of the free part | 40 to 75° below horizontal | Assumed |
| Length of the free part | 45 to 85 mm | Assumed, checked against total length |
| Radius, bend / free part | 3.5 to 5.5 / 2 to 3 mm | Assumed, with the bend wider than the free part |
| Drag factor *k* | 1 to 4 | Assumed |
| Contact angle hysteresis | 0.1 to 0.5 | Assumed |
| Share of the shake reaching the bend | 0 to 20% | Assumed |
| Emptied by his own muscle | 0 to 95% | Assumed |
| Start of the sweep | 2 to 4 finger-widths of 17 mm | Assumed, aimed at the NHS advice of 3 |
| Speed / seal of the sweep | 25 to 70 mm/s / 80 to 98% | Assumed |
| Shake rate / size | 2.5 to 5 per second / 10 to 30° each way | Assumed |
| Viscosity | 0.8 mm²/s | [0.83 measured in urine at 37 °C](https://scholars.duke.edu/individual/pub932732) |
| Surface tension / density | 5.4 × 10⁴ mm³/s² | Close to [54 mN/m in healthy urine](https://www.innov-research.com/blogs/product-references/pooled-normal-human-urine-reference-6-22-15) |

The tube starts 70% full, as if the stream had just stopped.

## Experiments

| File | Men | What varies | Runs |
| --- | --- | --- | ---: |
| `shakes.csv` | 200, tuning crowd | 0 to 100 shakes | 2,200 |
| `start.csv` | same 200 | Start of the sweep, 0 to 4 fingers | 3,400 |
| `resonance.csv` | 1 reference man | Shake rate and share reaching the bend | 754 |
| `bow.csv` | same 200 | Pelvis tipped 0 to 60° | 2,600 |
| `seal.csv` | same 200 | How far the fingers close the tube | 2,200 |
| `release.csv` | 1,000, fresh crowd | Nine fixes, every man tries all | 9,000 |
| `grid.csv` | first 100 of those | Grid and time step | 600 |
| | | **Total for the study** | **20,754** |
| `types.csv` | the same 1,000 | Eight kinds of men | 8,000 |

All volumes are in microlitres. One drop is 50 µL.

## Every fix, all 1,000 men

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

Against 8 shakes, two sweeps moved 520 men from wet to dry and none the other way.

## Eight kinds of men

The 1,000 men of the release test, each living every type once. Their bodies stay their own. Only the habit changes.

| Type | What he does | Left behind, median | Drops | Wet boxers |
| --- | --- | ---: | ---: | ---: |
| The Rusher | Leaves at once | 1.19 mL | 24 | 895 of 1,000 |
| The Shaker | 8 shakes | 1.14 mL | 23 | 867 of 1,000 |
| The Helicopter | 100 shakes | 1.11 mL | 22 | 844 of 1,000 |
| The Scroller | Waits 60 seconds | 1.13 mL | 23 | 861 of 1,000 |
| The Skimmer | 2 sweeps from the wrong place | 1.12 mL | 22 | 864 of 1,000 |
| The Plumber | 2 sweeps | 0.37 mL | 7 | 347 of 1,000 |
| The Perfectionist | 5 sweeps | 0.28 mL | 6 | 192 of 1,000 |
| **The Gentleman** | 40° bow | 0.26 mL | 5 | **11** of 1,000 |

Everyone but the Rusher and the Scroller waits 3 seconds first. The Skimmer, the Plumber and the Perfectionist add 3 shakes, and so does the Gentleman. The Helicopter shakes 5 times a second, 30° each way, which is the most anyone in the crowd does. The Skimmer sweeps from the back edge of the scrotum instead of 2 to 4 fingers behind it.

**The bug it came with.** The end of the tube ignored pressure, so liquid could only fall out, never be pushed out. With gravity on it always falls, and nobody noticed. With gravity off, the last few centimetres inflated like a balloon. With the end open we ran all 20,754 simulations of the study again. The largest change was 0.7 µL, and no verdict changed.

## Does the grid matter?

| Grid | 8 shakes, median | wet | 2 sweeps, median | wet |
| --- | ---: | ---: | ---: | ---: |
| 2 mm | 1,355 µL | 95 / 100 | 424 µL | 41 / 100 |
| **1 mm, used here** | 1,357 µL | 95 / 100 | 417 µL | 39 / 100 |
| 0.5 mm | 1,358 µL | 95 / 100 | 415 µL | 39 / 100 |

From 1 mm to 0.5 mm the typical man changes by 1 µL, and the worst by 28 µL.

## Does the 10-drop line matter?

| Wet means more than | 8 shakes | 2 sweeps |
| --- | ---: | ---: |
| 5 drops | 996 of 1,000 | 718 of 1,000 |
| **10 drops** | 867 of 1,000 | 347 of 1,000 |
| 20 drops | 573 of 1,000 | 98 of 1,000 |

The sweep wins at every line. How big the win looks depends on where you draw it.

## What decides whether the sweep works

Rank correlation with what is left after two sweeps: seal −0.84, radius of the bend +0.21, own muscle −0.21. Everything else is weaker than 0.15. Start position hardly matters within 2 to 4 fingers, and matters enormously below 2.

## What would prove us wrong

An ultrasound or MRI of a real bend, before and after. If you have a scanner and a volunteer with a sense of humour, open an issue.
