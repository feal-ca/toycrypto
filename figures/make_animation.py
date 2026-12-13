"""Generate an animated 2-panel explainer of ECDLP and Pollard's rho collision.

Outputs:
  figures/ecdlp_walk.gif  (looping GIF for TDS article inline image)
  figures/ecdlp_walk.mp4  (H.264 MP4 for video/social)

Run:
  /home/georgiou/Documents/TDS/EM/.venv/bin/python -m figures.make_animation
"""
from __future__ import annotations

import random
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from toycrypto.ecc import Curve, O

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"

# Palette matching hero.jpg (midnight navy, teal grid, brass dots, vermilion, cyan)
BG = "#0b192c"
GRID = "#162d4a"
DOT = "#c9b887"
ORANGE = "#f05123"
CYAN = "#38bdf8"
GOLD = "#fbbf24"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"


def build_rho_trace(E: Curve, G, Q, n: int, branches: int = 20):
    """Find a deterministic seed where Floyd Pollard rho collides in 16-24 steps."""
    for seed in range(1, 500):
        rng = random.Random(seed)
        cs = [rng.randrange(n) for _ in range(branches)]
        ds = [rng.randrange(n) for _ in range(branches)]
        Ms = [E.add(E.mul(c, G), E.mul(d, Q)) for c, d in zip(cs, ds)]

        def step(X, a, b):
            i = 0 if X is O else X[0] % branches
            return E.add(X, Ms[i]), (a + cs[i]) % n, (b + ds[i]) % n

        a0, b0 = rng.randrange(n), rng.randrange(n)
        X0 = E.add(E.mul(a0, G), E.mul(b0, Q))
        if X0 is O:
            continue
        tort = (X0, a0, b0)
        hare = (X0, a0, b0)
        t_pts, h_pts = [X0], [X0]
        ok = True
        for _ in range(30):
            tort = step(*tort)
            hare = step(*step(*hare))
            if tort[0] is O or hare[0] is O:
                ok = False
                break
            t_pts.append(tort[0])
            h_pts.append(hare[0])
            if tort[0] == hare[0]:
                db = (tort[2] - hare[2]) % n
                if db != 0 and 16 <= len(t_pts) - 1 <= 24:
                    k_rec = (hare[1] - tort[1]) * pow(db, -1, n) % n
                    return t_pts, h_pts, k_rec
                break
    raise RuntimeError("No suitable rho trace found")


def render_frame(pts, fwd, t_pts, h_pts, step_idx, total_steps, k_secret, hold_phase=0):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.4), dpi=120, facecolor=BG)
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]

    for ax in (ax1, ax2):
        ax.set_facecolor(BG)
        ax.axhline(433 / 2, color=GRID, lw=1.0, ls="--", zorder=1)
        ax.grid(True, color=GRID, lw=0.5, alpha=0.7, zorder=0)
        ax.scatter(xs, ys, s=11, color=DOT, alpha=0.55, lw=0, zorder=2)
        ax.set_xlim(-12, 445)
        ax.set_ylim(-12, 445)
        ax.set_aspect("equal")
        ax.tick_params(colors=MUTED, labelsize=8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(GRID)

    # --- Left panel: forward walk G -> kG ---
    fwd_i = min(step_idx, len(fwd) - 1)
    ax1.set_title(
        f"Forward: Q = kG is instant  (step {fwd_i + 1}/{len(fwd)})",
        color=TEXT, fontsize=11.5, fontweight="bold", loc="left", pad=10,
    )
    ax1.set_xlabel("x  (mod 433)", color=MUTED, fontsize=9)
    ax1.set_ylabel("y  (mod 433)", color=MUTED, fontsize=9)

    for j in range(fwd_i):
        alpha = 0.25 + 0.75 * ((j + 1) / max(fwd_i, 1))
        ax1.annotate(
            "", xy=fwd[j + 1], xytext=fwd[j],
            arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6, alpha=alpha, shrinkA=4, shrinkB=4),
            zorder=4,
        )
    ax1.scatter([p[0] for p in fwd[:fwd_i + 1]], [p[1] for p in fwd[:fwd_i + 1]],
                s=34, color=ORANGE, alpha=0.85, lw=0, zorder=5)
    cur = fwd[fwd_i]
    ax1.scatter([cur[0]], [cur[1]], s=120, color=GOLD, alpha=0.35, lw=0, zorder=5)
    ax1.scatter([cur[0]], [cur[1]], s=55, color=ORANGE, edgecolor=TEXT, lw=1.2, zorder=6)
    ax1.annotate("G", fwd[0], textcoords="offset points", xytext=(7, 6),
                 color=TEXT, fontsize=10, fontweight="bold", zorder=7)
    if fwd_i > 0:
        lbl = f"Q = {k_secret}G" if fwd_i == len(fwd) - 1 else f"{fwd_i + 1}G"
        ax1.annotate(lbl, cur, textcoords="offset points", xytext=(8, 6),
                     color=GOLD if fwd_i == len(fwd) - 1 else ORANGE,
                     fontsize=10, fontweight="bold", zorder=7)

    # --- Right panel: Pollard's rho collision ---
    rho_i = min(step_idx, len(t_pts) - 1)
    collided = rho_i == len(t_pts) - 1
    status = f"Match! k = {k_secret}" if collided else f"iter {rho_i}, {3 * rho_i} ops"
    ax2.set_title(
        f"Backward: Pollard's rho  ({status})",
        color=GOLD if collided else TEXT, fontsize=11, fontweight="bold", loc="left", pad=10,
    )
    ax2.set_xlabel("x  (mod 433)", color=MUTED, fontsize=9)

    # Trails (fade older segments)
    tail = 6
    start_j = max(0, rho_i - tail)
    for j in range(start_j, rho_i):
        a = 0.25 + 0.65 * ((j - start_j + 1) / max(rho_i - start_j, 1))
        ax2.plot([t_pts[j][0], t_pts[j + 1][0]], [t_pts[j][1], t_pts[j + 1][1]],
                 color=CYAN, lw=1.5, alpha=a, zorder=4)
        ax2.plot([h_pts[j][0], h_pts[j + 1][0]], [h_pts[j][1], h_pts[j + 1][1]],
                 color=ORANGE, lw=1.5, alpha=a, zorder=4)

    tp, hp = t_pts[rho_i], h_pts[rho_i]
    ax2.scatter([tp[0]], [tp[1]], s=65, color=CYAN, edgecolor=TEXT, lw=1.1, zorder=6, label="tortoise (1x)")
    ax2.scatter([hp[0]], [hp[1]], s=65, color=ORANGE, edgecolor=TEXT, lw=1.1, zorder=6, label="hare (2x)")

    if collided:
        r_glow = 240 + 60 * (hold_phase % 3)
        ax2.scatter([tp[0]], [tp[1]], s=r_glow, facecolors="none", edgecolors=GOLD, lw=2.5, zorder=7)
        ax2.scatter([tp[0]], [tp[1]], s=95, color=GOLD, edgecolor=BG, lw=1.2, zorder=8)
        ax2.annotate(
            f"MATCH -> k = {k_secret}", tp, textcoords="offset points", xytext=(10, 10),
            color=BG, fontsize=9.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc=GOLD, ec="none"), zorder=9,
        )

    leg = ax2.legend(loc="lower right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.5, labelcolor=TEXT)
    leg.set_zorder(10)

    fig.suptitle(
        "y² = x³ + 11x + 236 mod 433  (409 points)  —  Why elliptic-curve keys work, and how Pollard's rho breaks tiny ones",
        color=MUTED, fontsize=10, y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])

    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())
    img = Image.fromarray(buf[:, :, :3]).copy()
    plt.close(fig)
    return img


def main():
    E = Curve(433, 11, 236)
    n = 409
    G = (181, 393)
    k_secret = 12
    Q = E.mul(k_secret, G)
    pts = E.points()

    fwd = [G]
    for _ in range(k_secret - 1):
        fwd.append(E.add(fwd[-1], G))

    t_pts, h_pts, k_rec = build_rho_trace(E, G, Q, n)
    assert k_rec == k_secret, f"Expected {k_secret}, got {k_rec}"
    total_steps = max(len(fwd), len(t_pts))
    print(f"Curve order={n}, secret k={k_secret}, rho collided in {len(t_pts)-1} iters ({3*(len(t_pts)-1)} ops)")

    frames = []
    durations = []
    # Pause briefly on frame 0
    for s in range(total_steps):
        frames.append(render_frame(pts, fwd, t_pts, h_pts, s, total_steps, k_secret))
        durations.append(450 if s == 0 else 280)
    # Hold on collision with gentle pulse
    for h in range(8):
        frames.append(render_frame(pts, fwd, t_pts, h_pts, total_steps - 1, total_steps, k_secret, hold_phase=h))
        durations.append(300)

    gif_path = OUT / "ecdlp_walk.gif"
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Saved {gif_path} ({gif_path.stat().st_size / 1024:.0f} KB, {len(frames)} frames)")

    # Also export smooth MP4 via ffmpeg
    mp4_path = OUT / "ecdlp_walk.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(gif_path),
            "-movflags", "faststart", "-pix_fmt", "yuv420p",
            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
            str(mp4_path),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Saved {mp4_path} ({mp4_path.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
