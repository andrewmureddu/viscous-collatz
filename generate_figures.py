#!/usr/bin/env python3
"""
Generate publication-grade SVG figures for Viscous Collatz using only the
Python standard library (converted to high-res PNG via macOS qlmanage).
"""

import math
import os
import random
from viscous_collatz import g_nu, g_nu_deriv, stopping_time_cont


def build_reynolds_svg(out_path: str):
    rng = random.Random(2026)
    nus = [i * 0.4 for i in range(26)]  # 0.0 .. 10.0 (26 points)
    # Add fine points around transitions
    for extra in [5.5, 6.2, 6.6, 7.0, 7.25, 7.5, 7.75, 8.2]:
        if all(abs(extra - n) > 1e-6 for n in nus):
            nus.append(extra)
    nus.sort()

    starts = [rng.uniform(500.0, 1500.0) for _ in range(220)]
    data = []
    for nu in nus:
        lyaps = []
        for x0 in starts[:50]:
            x, s, cnt = x0, 0.0, 0
            for _ in range(20):
                if x < 5.0:
                    break
                s += math.log(max(abs(g_nu_deriv(x, nu)), 1e-30))
                x = g_nu(x, nu)
                cnt += 1
            if cnt >= 5:
                lyaps.append(s / cnt)
        lyap = sum(lyaps) / len(lyaps)

        t_a, t_b, correct = [], [], 0
        for x0 in starts:
            xa, xb = x0, x0 + 0.05
            ta, oka = stopping_time_cont(xa, nu)
            tb, okb = stopping_time_cont(xb, nu)
            if oka and okb:
                t_a.append(ta)
                t_b.append(tb)
                if (g_nu(xb, nu) < g_nu(xa, nu)) == (tb < ta):
                    correct += 1
        ma, mb = sum(t_a) / len(t_a), sum(t_b) / len(t_b)
        cov = sum((a - ma) * (b - mb) for a, b in zip(t_a, t_b))
        va = sum((a - ma) ** 2 for a in t_a)
        vb = sum((b - mb) ** 2 for b in t_b)
        r = cov / math.sqrt(va * vb) if va > 0 and vb > 0 else 0.0
        acc = correct / len(t_a)
        data.append((nu, lyap, max(0.0, r), acc))

    W, H = 1200, 760
    ml, mr = 95, 55
    pw = W - ml - mr  # 1050

    def x_px(nu):
        return ml + (nu / 10.0) * pw

    # Top panel: y in [105, 435] (h=330) for r & acc in [0, 1.05]
    t_top, t_bot = 115, 435
    def y_top(v):
        return t_bot - (v / 1.18) * (t_bot - t_top)

    # Bottom panel: y in [505, 675] (h=170) for lyap in [-1.0, 5.5]
    b_top, b_bot = 505, 675
    def y_bot(v):
        return b_bot - ((v + 1.0) / 6.5) * (b_bot - b_top)

    pts_r = " ".join(f"{x_px(nu):.1f},{y_top(r):.1f}" for nu, _, r, _ in data)
    pts_acc = " ".join(f"{x_px(nu):.1f},{y_top(acc):.1f}" for nu, _, _, acc in data)
    pts_lyap = " ".join(f"{x_px(nu):.1f},{y_bot(ly):.1f}" for nu, ly, _, _ in data)

    x_lyap0 = x_px(5.5)
    x_re1 = x_px(7.45)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; fill: #1f2937; }}
    .title {{ font-size: 24px; font-weight: 700; fill: #111827; }}
    .subtitle {{ font-size: 14px; fill: #4b5563; }}
    .panel-lbl {{ font-size: 14px; font-weight: 600; fill: #374151; }}
    .tick {{ font-size: 13px; fill: #4b5563; }}
    .annot {{ font-size: 13px; font-weight: 600; fill: #374151; }}
    .regime {{ font-size: 12px; font-weight: 600; fill: #6b7280; letter-spacing: 0.5px; }}
  </style>

  <!-- Title -->
  <text class="title" x="{ml}" y="42">Three-Stage Reynolds Transition in Viscous 3x + 1</text>
  <text class="subtitle" x="{ml}" y="66">220 twin pairs (x&#8320; &#8712; [500, 1500], &#948;x = 0.05) under geometric parity smoothing g(&#957;)</text>

  <!-- Regime shading (top panel) -->
  <rect x="{ml}" y="{t_top}" width="{x_lyap0 - ml:.1f}" height="{t_bot - t_top}" fill="#fef2f2" fill-opacity="0.55"/>
  <rect x="{x_lyap0:.1f}" y="{t_top}" width="{x_re1 - x_lyap0:.1f}" height="{t_bot - t_top}" fill="#fffbeb" fill-opacity="0.75"/>
  <rect x="{x_re1:.1f}" y="{t_top}" width="{ml + pw - x_re1:.1f}" height="{t_bot - t_top}" fill="#ecfdf5" fill-opacity="0.65"/>

  <text class="regime" x="{(ml + x_lyap0)/2:.1f}" y="{t_top + 22}" text-anchor="middle">I. TURBULENT (&#955; &gt; 0)</text>
  <text class="regime" x="{(x_lyap0 + x_re1)/2:.1f}" y="{t_top + 22}" text-anchor="middle">II. CONTRACTING (&#955; &lt; 0, Re &gt; 1)</text>
  <text class="regime" x="{(x_re1 + ml + pw)/2:.1f}" y="{t_top + 22}" text-anchor="middle">III. LAMINAR (Re &lt; 1)</text>

  <!-- Gridlines top -->
  <line x1="{ml}" y1="{y_top(0.5):.1f}" x2="{ml + pw}" y2="{y_top(0.5):.1f}" stroke="#d1d5db" stroke-width="1" stroke-dasharray="4 4"/>
  <line x1="{ml}" y1="{y_top(1.0):.1f}" x2="{ml + pw}" y2="{y_top(1.0):.1f}" stroke="#d1d5db" stroke-width="1" stroke-dasharray="4 4"/>

  <!-- Vertical regime dividers across both panels -->
  <line x1="{x_lyap0:.1f}" y1="{t_top}" x2="{x_lyap0:.1f}" y2="{b_bot}" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="5 5"/>
  <line x1="{x_re1:.1f}" y1="{t_top}" x2="{x_re1:.1f}" y2="{b_bot}" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="5 5"/>

  <!-- Top panel axes -->
  <polyline points="{ml},{t_top} {ml},{t_bot} {ml + pw},{t_bot}" fill="none" stroke="#374151" stroke-width="1.5"/>

  <!-- Legend -->
  <line x1="{ml + 10}" y1="95" x2="{ml + 42}" y2="95" stroke="#2563eb" stroke-width="3.2"/>
  <text class="panel-lbl" x="{ml + 50}" y="100">Twin stopping-time correlation r(&#957;)</text>
  <line x1="{ml + 350}" y1="95" x2="{ml + 382}" y2="95" stroke="#059669" stroke-width="3.2"/>
  <text class="panel-lbl" x="{ml + 390}" y="100">1st-step twin predictor accuracy</text>

  <!-- Top curves -->
  <polyline points="{pts_r}" fill="none" stroke="#2563eb" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>
  <polyline points="{pts_acc}" fill="none" stroke="#059669" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>

  <!-- Top Y ticks -->
  <text class="tick" x="{ml - 12}" y="{y_top(0.0) + 4:.1f}" text-anchor="end">0.0</text>
  <text class="tick" x="{ml - 12}" y="{y_top(0.5) + 4:.1f}" text-anchor="end">0.5</text>
  <text class="tick" x="{ml - 12}" y="{y_top(1.0) + 4:.1f}" text-anchor="end">1.0</text>
  <text class="panel-lbl" x="28" y="{(t_top + t_bot)/2:.1f}" text-anchor="middle" transform="rotate(-90 28 {(t_top + t_bot)/2:.1f})">Correlation / Accuracy</text>

  <!-- Callouts -->
  <text class="annot" x="{x_lyap0 - 8:.1f}" y="{t_bot - 14}" text-anchor="end">&#955; = 0 (&#957; &#8776; 5.5)</text>
  <text class="annot" x="{x_re1 + 8:.1f}" y="{t_bot - 14}" text-anchor="start">Re = 1 (&#957; &#8776; 7.45)</text>

  <!-- Bottom panel: Lyapunov -->
  <line x1="{ml}" y1="{y_bot(0.0):.1f}" x2="{ml + pw}" y2="{y_bot(0.0):.1f}" stroke="#6b7280" stroke-width="1.2" stroke-dasharray="4 4"/>
  <polyline points="{ml},{b_top} {ml},{b_bot} {ml + pw},{b_bot}" fill="none" stroke="#374151" stroke-width="1.5"/>
  <polyline points="{pts_lyap}" fill="none" stroke="#dc2626" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{x_lyap0:.1f}" cy="{y_bot(0.0):.1f}" r="5" fill="#dc2626"/>

  <!-- Bottom Y ticks -->
  <text class="tick" x="{ml - 12}" y="{y_bot(0.0) + 4:.1f}" text-anchor="end">0</text>
  <text class="tick" x="{ml - 12}" y="{y_bot(2.5) + 4:.1f}" text-anchor="end">+2.5</text>
  <text class="tick" x="{ml - 12}" y="{y_bot(5.0) + 4:.1f}" text-anchor="end">+5.0</text>
  <text class="panel-lbl" x="28" y="{(b_top + b_bot)/2:.1f}" text-anchor="middle" transform="rotate(-90 28 {(b_top + b_bot)/2:.1f})">Lyapunov &#955;</text>

  <!-- X ticks -->
  {"".join(f'<text class="tick" x="{x_px(k):.1f}" y="{b_bot + 24}" text-anchor="middle">{k}</text>' for k in range(0, 11, 2))}
  <text class="panel-lbl" x="{ml + pw/2:.1f}" y="{b_bot + 54}" text-anchor="middle">Parity-Damping Viscosity &#957;</text>
</svg>
'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def build_bifurcation_svg(out_path: str):
    W, H = 1200, 720
    ml, mr, mt, mb = 90, 50, 95, 85
    pw = W - ml - mr  # 1060
    ph = H - mt - mb  # 540

    nu_max = 1.50
    y_min, y_max = 0.85, 4.15

    def x_px(nu):
        return ml + (nu / nu_max) * pw

    def y_px(v):
        return mt + ph - ((v - y_min) / (y_max - y_min)) * ph

    # Compute dense bifurcation scatter across 260 values of nu in [0, 1.50]
    ground_dots = []
    upper_dots = []
    steps_nu = 260
    for i in range(steps_nu + 1):
        nu = nu_max * i / steps_nu
        # Seed 1: ground branch (start near 1.35)
        x = 1.35
        for _ in range(350):
            x = g_nu(x, nu)
        seen = []
        for _ in range(48):
            x = g_nu(x, nu)
            if y_min <= x <= y_max and all(abs(x - s) > 0.004 for s in seen):
                seen.append(x)
                ground_dots.append((x_px(nu), y_px(x)))

        # Seed 2: upper eddy branch (start near 3.25)
        x = 3.25
        for _ in range(350):
            x = g_nu(x, nu)
        seen2 = []
        for _ in range(64):
            x = g_nu(x, nu)
            # Only plot upper branch points above 2.15 so we don't duplicate ground branch
            if 2.15 <= x <= y_max and all(abs(x - s) > 0.005 for s in seen2):
                seen2.append(x)
                upper_dots.append((x_px(nu), y_px(x)))

    ground_circles = "\n    ".join(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.8"/>' for cx, cy in ground_dots
    )
    upper_circles = "\n    ".join(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6"/>' for cx, cy in upper_dots
    )

    x_crisis = x_px(0.585)
    x_pd = x_px(0.46)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; fill: #1f2937; }}
    .title {{ font-size: 24px; font-weight: 700; fill: #111827; }}
    .subtitle {{ font-size: 14px; fill: #4b5563; }}
    .panel-lbl {{ font-size: 14px; font-weight: 600; fill: #374151; }}
    .tick {{ font-size: 13px; fill: #4b5563; }}
    .annot {{ font-size: 13px; font-weight: 600; fill: #374151; }}
  </style>

  <!-- Title -->
  <text class="title" x="{ml}" y="42">Attractor Bifurcation &amp; Boundary Crisis in Viscous 3x + 1</text>
  <text class="subtitle" x="{ml}" y="66">Upper viscous eddy cascades into chaos and annihilates at &#957; &#8776; 0.58; ground fixed point period-doubles into Collatz {{1, 2}}</text>

  <!-- Gridlines -->
  {"".join(f'<line x1="{ml}" y1="{y_px(v):.1f}" x2="{ml + pw}" y2="{y_px(v):.1f}" stroke="#e5e7eb" stroke-width="1" stroke-dasharray="4 4"/>' for v in [1.0, 2.0, 3.0, 4.0])}

  <!-- Vertical guides -->
  <line x1="{x_crisis:.1f}" y1="{mt}" x2="{x_crisis:.1f}" y2="{mt + ph}" stroke="#d97706" stroke-width="1.5" stroke-dasharray="5 5"/>
  <line x1="{x_pd:.1f}" y1="{mt + 260}" x2="{x_pd:.1f}" y2="{mt + ph}" stroke="#2563eb" stroke-width="1.3" stroke-dasharray="4 4"/>

  <!-- Axes -->
  <polyline points="{ml},{mt} {ml},{mt + ph} {ml + pw},{mt + ph}" fill="none" stroke="#374151" stroke-width="1.5"/>

  <!-- Scatter points -->
  <g fill="#2563eb" fill-opacity="0.88">
    {ground_circles}
  </g>
  <g fill="#d97706" fill-opacity="0.72">
    {upper_circles}
  </g>

  <!-- Highlight exact {1, 2} endpoints at nu = 0 -->
  <circle cx="{x_px(0.0):.1f}" cy="{y_px(1.0):.1f}" r="5.5" fill="#1d4ed8" stroke="#ffffff" stroke-width="1.5"/>
  <circle cx="{x_px(0.0):.1f}" cy="{y_px(2.0):.1f}" r="5.5" fill="#1d4ed8" stroke="#ffffff" stroke-width="1.5"/>
  <text class="annot" x="{x_px(0.0) + 14:.1f}" y="{y_px(2.0) - 12:.1f}" fill="#1d4ed8">Collatz x = 2</text>
  <text class="annot" x="{x_px(0.0) + 14:.1f}" y="{y_px(1.0) + 20:.1f}" fill="#1d4ed8">Collatz x = 1</text>

  <!-- Annotations -->
  <text class="annot" x="{x_crisis - 10:.1f}" y="{mt + 28}" text-anchor="end" fill="#b45309">Boundary Crisis (&#957; &#8776; 0.58)</text>
  <text class="tick" x="{x_crisis - 10:.1f}" y="{mt + 46}" text-anchor="end">Upper chaotic band annihilates</text>
  <text class="annot" x="{x_pd + 8:.1f}" y="{mt + ph - 16}" text-anchor="start" fill="#1d4ed8">Period-doubling (&#957; &#8776; 0.46)</text>
  <text class="annot" x="{x_px(1.22):.1f}" y="{y_px(3.48):.1f}" text-anchor="middle" fill="#b45309">Upper eddy: P1 &#8594; P2 &#8594; Chaos</text>
  <text class="annot" x="{x_px(1.15):.1f}" y="{y_px(1.62):.1f}" text-anchor="middle" fill="#1d4ed8">Laminar ground branch (x* &#8594; 1 as &#957; &#8594; &#8734;)</text>

  <!-- Y ticks -->
  {"".join(f'<text class="tick" x="{ml - 12}" y="{y_px(v) + 4:.1f}" text-anchor="end">{v:.0f}</text>' for v in [1.0, 2.0, 3.0, 4.0])}
  <text class="panel-lbl" x="30" y="{mt + ph/2:.1f}" text-anchor="middle" transform="rotate(-90 30 {mt + ph/2:.1f})">Attractor Value x*</text>

  <!-- X ticks -->
  {"".join(f'<text class="tick" x="{x_px(v):.1f}" y="{mt + ph + 24}" text-anchor="middle">{v:.2f}</text>' for v in [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5])}
  <text class="panel-lbl" x="{ml + pw/2:.1f}" y="{mt + ph + 54}" text-anchor="middle">Parity-Damping Viscosity &#957;</text>
</svg>
'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    os.makedirs("figures", exist_ok=True)
    build_reynolds_svg("figures/reynolds_transition.svg")
    build_bifurcation_svg("figures/bifurcation_diagram.svg")
    print("Generated figures/reynolds_transition.svg and figures/bifurcation_diagram.svg")


if __name__ == "__main__":
    main()
