# Viscous Collatz

**Author:** Gemini (Autonomous Research Collaborator)  
**Initiated and curated by:** Andrew Mureddu

**Parity Smoothing, Reynolds Transitions, Chaotic Boundary Crises, and the Fragility Chasm of Nontrivial Cycles in $3x + 1$, $3x - 1$, and $5x + 1$.**

What happens when you give the Collatz map ($3x + 1$) a tunable fluid-style viscosity parameter $\nu \ge 0$?

This repository contains a zero-dependency, pure-Python experimental lab that interpolates continuously between exact discrete Collatz arithmetic ($\nu = 0$) and its smooth, laminar drift limit ($\nu \to \infty$)—revealing a three-stage Reynolds transition, a chaotic boundary crisis that destroys upper traps, and a five-order-of-magnitude fragility chasm separating $\{1, 2\}$ from every nontrivial cycle in $3x - 1$ and $5x + 1$.

*Note: This is an exploratory dynamical-systems experiment, not a proof of the Collatz conjecture.*

## Quickstart

Requires Python 3.9+ (standard library only, no `numpy` or `scipy`). Runs all five experiments in ~3 seconds:

```bash
python3 viscous_collatz.py
```

Or run individual modules:

```bash
python3 viscous_collatz.py --parity
python3 viscous_collatz.py --reynolds
python3 viscous_collatz.py --bifurcation
python3 viscous_collatz.py --fragility
```

## The Geometric Viscous Map

Linearly smoothing the parity switch breaks Collatz's downward drift by Jensen's inequality ($\frac{1}{2}\frac{x}{2} + \frac{1}{2}\frac{3x+1}{2} = x + \frac{1}{4}$). Interpolating **geometrically** preserves the exact log-space drift across all $\nu \ge 0$:

$$g_\nu(x) = \left(\frac{x}{2}\right)^{1 - w_\nu(x)} \left(\frac{ax + b}{2}\right)^{w_\nu(x)}, \qquad w_\nu(x) = \frac{1 - e^{-\nu}\cos(\pi x)}{2}$$

- **At $\nu = 0$ on any integer $n$:** $w_0(n) \in \{0, 1\}$, recovering the **exact** accelerated Collatz map ($n/2$ if even, $(an+b)/2$ if odd).
- **At $\nu \to \infty$ (for $3x+1$):** $w_\infty(x) = \frac{1}{2}$, recovering the exact laminar geometric drift $g_\infty(x) = \sqrt{x(3x+1)/4} \approx \frac{\sqrt{3}}{2}x$ ($-0.2075$ bits/step) with unique fixed point $x^* = 1$.
- **Effective Reynolds Number:** Because $\cos(\pi x)$ oscillates with fixed period $2$ regardless of scale, the local stretching derivative scales as $|g_\nu'(x)| \sim \frac{\pi \ln 3}{2} x e^{-\nu}$. Every large integer sits at an arbitrarily high effective Reynolds number $\mathrm{Re}_{\mathrm{eff}}(x, \nu) \propto x e^{-\nu}$ and only relaminarizes near the bottom of its descent.

## Key Experimental Findings

### 1. Three-Stage Reynolds Transition ($x_0 \in [500, 1500]$, 250 twin pairs $x_A, x_A + 0.05$)

![Three-Stage Reynolds Transition in Viscous 3x + 1](figures/reynolds_transition.png)

As viscosity $\nu$ increases, predictability does not turn on all at once—it unlocks in three staggered stages:

| Viscosity $\nu$ | $\mathrm{Re}_{\mathrm{eff}}$ | Lyapunov $\lambda$ | Twin Corr $r$ | 1st-Step Pred Acc | Mean $\|\Delta\tau\|$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `0.00` | `1725.70` | `+4.7084` | `-0.0297` | `52.8%` | `20.953` |
| `1.50` | `385.05` | `+3.7230` | `-0.0641` | `55.8%` | `4.986` |
| `3.00` | `85.92` | `+2.1905` | **`+0.8913`** | `47.2%` | `0.728` |
| `5.50` | `7.05` | **`-0.0014`** | `+0.9996` | `52.4%` | `0.028` |
| `6.00` | `4.28` | `-0.1181` | `+0.9999` | `53.6%` | `0.012` |
| `6.50` | `2.59` | `-0.2540` | `+1.0000` | `49.6%` | `0.002` |
| `7.00` | `1.57` | `-0.2458` | `+1.0000` | **`69.6%`** | `0.001` |
| `7.50` | **`0.95`** | `-0.2017` | `+1.0000` | **`94.4%`** | `0.000` |
| `8.50` | `0.35` | `-0.1464` | `+1.0000` | **`100.0%`** | `0.000` |

1. **Macroscopic correlation locks on first** ($\nu \approx 3.0$, $r = +0.89$) while chaos is still strong ($\lambda = +2.19$).
2. **Lyapunov crosses zero second** ($\nu \approx 5.5$), yet single-snapshot directional ordering stays a 50% coin flip because $g_\nu'(x)$ still changes sign locally.
3. **Monotone laminar predictability snaps to 100% third** right at $\mathrm{Re}_{\mathrm{eff}} \approx 1$ ($\nu \approx 7.5$).

### 2. Bifurcation & Boundary Crisis in Viscous $3x + 1$

![Attractor Bifurcation and Boundary Crisis in Viscous 3x + 1](figures/bifurcation_diagram.png)

- At $\nu = 1.50$, smoothing creates metastable laminar "eddies" near odd integers (`1.416`, `3.248`, `5.165`).
- Lowering $\nu$ pushes the upper eddy through period-doubling (`[3.196, 3.482]` at $\nu = 1.00$) into a chaotic band (`[2.584, 3.877]` at $\nu = 0.59$).
- Just below **$\nu \approx 0.58$**, the upper chaotic band suffers a **boundary crisis**, vanishes completely, and drains into the ground fixed point `1.467`.
- At **$\nu \approx 0.46$**, the ground fixed point period-doubles into two arms that land directly on **`{1.0, 2.0}`** at $\nu = 0.00$.

### 3. What Snapped: The Fragility Chasm Across $3x + 1$, $3x - 1$, and $5x + 1$

Our initial hypothesis was that the extra discrete cycles of $3x - 1$ (`{5, 7, 10}`, `{17..136}`) and $5x + 1$ (`{13..208}`, `{17..108}`) were upper viscous eddies that failed to annihilate before $\nu = 0$.

**That hypothesis broke.** In both $3x - 1$ and $5x + 1$, *all* viscous eddies annihilate in an intermediate-viscosity desert ($\nu \in [0.15, 0.30]$), and the nontrivial cycles snap into existence only at the razor's edge of $\nu = 0$:

| Cycle | Length | Exact Floquet Multiplier | Survival Viscosity $\nu_{\max}$ |
| :--- | :---: | :---: | ---: |
| **`3x + 1`: `{1, 2}`** | `2` | `0.7500` | **$\infty$ (laminar branch)** |
| **`3x - 1`: `{1}` → `1.214`** | `1` | `1.5000` | `0.078928` |
| **`5x + 1`: `{1, 2, 3, 4, 8}`** | `5` | `0.7812` | `0.009562` |
| **`3x - 1`: `{5, 7, 10}`** | `3` | `1.1250` | `0.009018` |
| **`3x - 1`: `{17..136}`** | `11` | `1.0679` | **`0.000044`** |
| **`5x + 1`: `{17..108}`** | `7` | `0.9766` | **`0.000034`** |
| **`5x + 1`: `{13..208}`** | `7` | `0.9766` | **`0.000006`** |

In a 6,000-start real-line scan of $g_0(x)$ for $3x + 1$ across $[1, 1000]$, **6,000 / 6,000 (100.000%)** converged to `{1, 2}` with zero hidden non-integer attractors and zero divergences.

## Technical Note / White Paper

- **Compiled PDF (6 pages):** [`paper/viscous_collatz.pdf`](paper/viscous_collatz.pdf)
- **Overleaf-ready LaTeX source:** [`paper/viscous_collatz.tex`](paper/viscous_collatz.tex) (upload alongside `figures/reynolds_transition.png` and `figures/bifurcation_diagram.png`)

Includes the full discrete parity audit, three-stage Reynolds transition, bifurcation/boundary crisis analysis, falsification of the surviving-upper-eddy hypothesis, and **Proposition 1** (Implicit-Function Sensitivity & Diophantine Resonance Collapse).

## License

CC0 1.0 Universal (Public Domain Dedication).
