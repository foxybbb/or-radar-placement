"""Introductory schematic diagrams for the slides (TSI colours, Arial).

Run:  python3 diagrams.py   -> module.png, aperture.png, geometry.png next to this file.
Sizes are in slide pixels; images are rendered at 2x.
All drawings are schematic: not to scale, not photographs.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge, Circle, FancyArrowPatch, FancyBboxPatch, Polygon

plt.rcParams.update({"font.family": "Arial", "mathtext.fontset": "stix"})
NAVY, INK, BODY, GREY = "#144774", "#1E2A36", "#3F4A55", "#8A949E"
BAND, LINE, ORANGE = "#E7EEF5", "#D9E2EB", "#B4520F"
LIGHTBLUE = "#C9DAEA"
S = 2


def canvas(w, h, xlim, ylim):
    fig = plt.figure(figsize=(w / 72, h / 72), dpi=72 * S)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(f"{name}.png", dpi=72 * S, transparent=True)
    plt.close(fig)
    print(name)


def arrow(ax, a, b, color=INK, lw=1.6, style="-|>", ms=14, **kw):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0, **kw))


def dim(ax, a, b, text, off=(0, 0), color=INK, fs=20, **kw):
    arrow(ax, a, b, color=color, style="<|-|>", ms=10, lw=1.4)
    m = ((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1])
    ax.text(*m, text, ha="center", va="center", fontsize=fs, color=color, **kw)


# ------------------------------------------------------------------ module
def module():
    """BGT60TR13C schematic: package with 1 Tx and 3 Rx (L-shaped), and its field of view."""
    fig, ax = canvas(700, 560, (0, 700), (0, 560))
    # board
    ax.add_patch(FancyBboxPatch((60, 150), 300, 300, boxstyle="round,pad=0,rounding_size=14",
                                fc=BAND, ec=NAVY, lw=2))
    ax.text(210, 470, "BGT60TR13C (schematic)", ha="center", fontsize=29, color=NAVY, weight="bold")
    # chip
    ax.add_patch(Rectangle((90, 180), 110, 110, fc="#FFFFFF", ec=GREY, lw=1.5))
    ax.text(145, 235, "60 GHz\nFMCW\nMMIC", ha="center", va="center", fontsize=20, color=BODY)
    # antennas (patches)
    def patch(x, y, lab, c):
        ax.add_patch(Rectangle((x - 17, y - 17), 34, 34, fc=c, ec=INK, lw=1))
        ax.text(x, y - 34, lab, ha="center", va="top", fontsize=22, color=INK)
    patch(250, 380, "Tx", ORANGE)
    patch(250, 270, "Rx", NAVY)
    patch(320, 270, "Rx", NAVY)
    patch(320, 380, "Rx", NAVY)
    # lambda/2 dimension between Rx3 and Rx2 (azimuth pair)
    dim(ax, (250, 200), (320, 200), r"$\lambda/2$", off=(0, -24), fs=31)
    # field of view fan to the right
    cx, cy = 360, 300
    ax.add_patch(Wedge((cx, cy), 310, -45, 45, fc=LIGHTBLUE, ec=NAVY, lw=1.5, alpha=0.55))
    ax.plot([cx, cx + 320], [cy, cy], color=NAVY, lw=1, ls="--")
    ax.text(cx + 250, cy + 22, "±45°", fontsize=29, color=NAVY, ha="center")
    ax.text(cx + 180, cy - 150, "0.2 to 15 m", fontsize=26, color=BODY, ha="center", rotation=-30)
    # spec lines
    ax.text(60, 95, "1 Tx, 3 Rx; 58 to 63.5 GHz", fontsize=27, color=INK)
    ax.text(60, 60, "azimuth aperture: two Rx, λ/2 = 2.5 mm", fontsize=27, color=INK)
    ax.text(60, 25, "→ angular resolution ≈ 57°", fontsize=27, color=ORANGE, weight="bold")
    save(fig, "module")


# ------------------------------------------------------------------ aperture
def aperture():
    """Single module (wide beam) vs two modules with baseline B (narrow beam).
    Black-and-white technical-drawing style: outlines, hatching, centre lines, dimension lines."""
    K = "black"
    fig, ax = canvas(900, 520, (0, 900), (0, 520))
    plt.rcParams["hatch.linewidth"] = 0.6

    def cline(p, q):  # centre line, dash-dot
        ax.plot([p[0], q[0]], [p[1], q[1]], color=K, lw=0.8, ls=(0, (12, 3, 2, 3)))

    def module_box(cx, y, w=60, h=28):  # section-hatched module body
        ax.add_patch(Rectangle((cx - w / 2, y), w, h, fc="white", ec=K, lw=1.6, hatch="////"))

    def angle_dim(c, r, a0, a1, text, ty):
        ax.add_patch(matplotlib.patches.Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, color=K, lw=1.0))
        for a in (a0, a1):
            t = np.radians(a)
            ax.plot([c[0] + (r - 10) * np.cos(t), c[0] + (r + 10) * np.cos(t)],
                    [c[1] + (r - 10) * np.sin(t), c[1] + (r + 10) * np.sin(t)], color=K, lw=1.0)
        ax.text(c[0], ty, text, ha="center", va="center", fontsize=26, color=K,
                bbox=dict(fc="white", ec="none", pad=2))

    def lin_dim(x0, x1, y, yref, text):
        for x in (x0, x1):  # extension lines
            ax.plot([x, x], [yref - 4, y - 8], color=K, lw=0.8)
        arrow(ax, (x0, y), (x1, y), color=K, style="<|-|>", ms=9, lw=1.0)
        ax.text((x0 + x1) / 2, y - 22, text, ha="center", va="center", fontsize=23, color=K)

    # frame and view separator
    ax.add_patch(Rectangle((4, 4), 892, 512, fc="none", ec=K, lw=1.4))
    ax.plot([450, 450], [4, 516], color=K, lw=0.8)

    # (a) one module
    ax.text(20, 490, "a   ONE MODULE", fontsize=24, color=K, va="center")
    c = (225, 95)
    module_box(c[0], c[1] - 28)
    cline((c[0], c[1] - 40), (c[0], 470))
    half, R = 28.5, 330
    for s_ in (-1, 1):
        t = np.radians(90 + s_ * half)
        ax.plot([c[0], c[0] + R * np.cos(t)], [c[1], c[1] + R * np.sin(t)], color=K, lw=1.4)
    angle_dim(c, 250, 90 - half, 90 + half, "Δθ ≈ 57°", 345)
    for x in (195, 255):
        ax.add_patch(Circle((x, 400), 8, fc=K, ec=K))
    ax.text(225, 432, "2 targets → 1 response", ha="center", fontsize=19, color=K)
    lin_dim(c[0] - 30, c[0] + 30, 40, c[1] - 28, "")
    ax.text(c[0], 22, "aperture λ/2", ha="center", va="center", fontsize=21, color=K)

    # (b) two modules
    ax.text(470, 490, "b   TWO MODULES", fontsize=24, color=K, va="center")
    xl, xr, y0 = 530, 830, 95
    xm = (xl + xr) / 2
    for x in (xl, xr):
        module_box(x, y0 - 28)
        cline((x, y0 - 40), (x, y0 + 40))
    cline((xm, y0 - 10), (xm, 470))
    tg = [(xm - 22, 400), (xm + 22, 400)]
    for t in tg:
        for x in (xl, xr):
            ax.plot([x, t[0]], [y0, t[1]], color=K, lw=0.7, ls=(0, (4, 3)))
    # narrow resolution cells, hatched
    for t in tg:
        a = 90 - np.degrees(np.arctan2(t[0] - xm, t[1] - y0))
        ax.add_patch(Wedge((xm, y0), 330, a - 1.6, a + 1.6, fc="white", ec=K, lw=0.9, hatch="||||"))
    for t in tg:
        ax.add_patch(Circle(t, 8, fc=K, ec=K, zorder=5))
    ax.text(xm, 432, "2 targets resolved", ha="center", fontsize=19, color=K)
    ax.text(xm, 265, "Δθ ≈ κ / B", ha="center", va="center", fontsize=26, color=K,
            bbox=dict(fc="white", ec=K, lw=1.0, pad=6))
    ax.text(xm, 205, "0.94° (κ = λ) … 5.2° (κ = ΔR)", ha="center", va="center", fontsize=19, color=K,
            bbox=dict(fc="white", ec="none", pad=2))
    lin_dim(xl, xr, 40, y0 - 28, "")
    ax.text(xm, 22, "B = 300 mm", ha="center", va="center", fontsize=21, color=K)
    save(fig, "aperture")


# ------------------------------------------------------------------ geometry
def geometry():
    """Top view of the robot: candidate mounting points, an incomplete layout of five modules,
    evaluation ring D (uncovered points computed, body occludes), critical sector C, one pair (p, q)."""
    fig, ax = canvas(1100, 760, (-2.95, 2.18), (-1.80, 1.74))
    L, W, R = 0.8, 0.6, 1.5
    mods = [(0.4, 0.15, 20), (0.4, -0.15, -20), (0.1, 0.3, 90), (-0.1, -0.3, -90), (-0.4, -0.1, 200)]
    # critical sector boundaries (travel direction = +x)
    for a_ in (-45, 45):
        ax.plot([0, 1.95 * np.cos(np.radians(a_))], [0, 1.95 * np.sin(np.radians(a_))],
                color=NAVY, lw=1.6, ls="--", zorder=2)
    arrow(ax, (0.0, 0.0), (0.33, 0.0), color=NAVY, lw=2.5, ms=18)
    # fields of view
    for (x, y, yaw) in mods:
        ax.add_patch(Wedge((x, y), 1.45, yaw - 45, yaw + 45, fc=LIGHTBLUE, ec=NAVY, lw=0.6, alpha=0.5, zorder=1))
    # coverage of ring points (FoV +-45 deg, body occludes the line of sight)
    th = np.radians(np.arange(0, 360, 7.5))
    pts = R * np.c_[np.cos(th), np.sin(th)]

    def sees(m, t):
        x, y, yaw = m
        v = t - np.array([x, y])
        ang = (np.degrees(np.arctan2(v[1], v[0])) - yaw + 180) % 360 - 180
        if abs(ang) > 45:
            return False
        q = np.array([x, y]) + np.linspace(0.03, 1, 80)[:, None] * v
        return not np.any((np.abs(q[:, 0]) < L / 2 - 1e-6) & (np.abs(q[:, 1]) < W / 2 - 1e-6))

    cov = np.array([any(sees(m, t) for m in mods) for t in pts])
    ax.add_patch(Circle((0, 0), R, fill=False, ec=GREY, lw=1, ls=(0, (4, 4)), zorder=2))
    ax.scatter(pts[cov, 0], pts[cov, 1], s=12, color=GREY, zorder=3)
    ax.scatter(pts[~cov, 0], pts[~cov, 1], s=70, color=ORANGE, zorder=3)
    ax.text(0, -1.7, r"evaluation ring $D$, radius $r^*$", fontsize=22, color=BODY, ha="center")
    # body and candidate mounting points
    ax.add_patch(Rectangle((-L / 2, -W / 2), L, W, fc="white", ec=INK, lw=2.2, zorder=4))
    ax.text(-0.08, -0.02, "robot\n0.8 × 0.6 m", fontsize=20, color=BODY, ha="center", va="center", zorder=6)
    xs = np.arange(-0.4, 0.41, 0.1); ys = np.arange(-0.2, 0.21, 0.1)
    cand = [(x, s * W / 2) for x in xs for s in (1, -1)] + [(s * L / 2, y) for y in ys for s in (1, -1)]
    ax.scatter(*zip(*cand), s=16, color=GREY, zorder=5)
    for (x, y, yaw) in mods:
        ax.add_patch(Rectangle((x - 0.035, y - 0.035), 0.07, 0.07, fc=NAVY, ec=NAVY, zorder=6))
    # a pair (p, q), its baseline and the line of sight to a critical point s_d
    p, q = np.array([0.4, 0.15]), np.array([0.1, 0.3])
    sd = R * np.array([np.cos(np.radians(30)), np.sin(np.radians(30))])
    ax.plot(*zip(p, q), color=ORANGE, lw=3, zorder=7)
    ax.plot(*zip((p + q) / 2, sd), color=ORANGE, lw=1.3, ls="--", zorder=7)
    ax.add_patch(Circle(sd, 0.035, fc=ORANGE, ec=ORANGE, zorder=8))
    ax.text(sd[0] + 0.08, sd[1] + 0.06, r"$s_d$", fontsize=24, color=ORANGE)
    ax.text(0.22, 0.42, r"$B_{pqd}$", fontsize=22, color=ORANGE, ha="center")
    ax.text(p[0] + 0.06, p[1] - 0.03, r"$p$", fontsize=22, color=INK, zorder=8)
    ax.text(q[0] - 0.02, q[1] - 0.12, r"$q$", fontsize=22, color=INK, zorder=8)
    # legend (left margin, outside the ring)
    lx, ly = -2.9, 1.55
    items = [("s", GREY, 16, "candidate mounting point"),
             ("s", NAVY, 60, "installed module, FoV ±45°"),
             ("o", GREY, 14, r"evaluation point $s_d \in D$"),
             ("o", ORANGE, 60, "point not covered: blind")]
    for i, (m, c, sz, lab) in enumerate(items):
        ax.scatter([lx + 0.05], [ly - i * 0.22], marker=m, s=sz, color=c, zorder=9)
        ax.text(lx + 0.15, ly - i * 0.22, lab, fontsize=22, color=BODY, va="center", zorder=9)
    yy = ly - len(items) * 0.22
    ax.plot([lx - 0.02, lx + 0.12], [yy, yy], color=NAVY, lw=1.6, ls="--")
    ax.text(lx + 0.17, yy, "critical sector C (travel ±45°)", fontsize=22, color=NAVY, va="center")
    save(fig, "geometry")



def geometry_bw():
    """Black-and-white technical-drawing version. Top view of the robot: candidate mounting points, an incomplete layout of five modules,
    evaluation ring D (uncovered points computed, body occludes), critical sector C, one pair (p, q)."""
    fig, ax = canvas(1100, 760, (-2.95, 2.18), (-1.80, 1.74))
    L, W, R = 0.8, 0.6, 1.5
    mods = [(0.4, 0.15, 20), (0.4, -0.15, -20), (0.1, 0.3, 90), (-0.1, -0.3, -90), (-0.4, -0.1, 200)]
    # critical sector boundaries (travel direction = +x)
    for a_ in (-45, 45):
        ax.plot([0, 1.95 * np.cos(np.radians(a_))], [0, 1.95 * np.sin(np.radians(a_))],
                color="black", lw=1.0, ls=(0, (12, 3, 2, 3)), zorder=2)
    arrow(ax, (0.0, 0.0), (0.33, 0.0), color="black", lw=2.0, ms=18)
    # fields of view
    for (x, y, yaw) in mods:
        ax.add_patch(Wedge((x, y), 1.45, yaw - 45, yaw + 45, fc="#EDEDED", ec="black", lw=0.7, alpha=0.6, zorder=1))
    # coverage of ring points (FoV +-45 deg, body occludes the line of sight)
    th = np.radians(np.arange(0, 360, 7.5))
    pts = R * np.c_[np.cos(th), np.sin(th)]

    def sees(m, t):
        x, y, yaw = m
        v = t - np.array([x, y])
        ang = (np.degrees(np.arctan2(v[1], v[0])) - yaw + 180) % 360 - 180
        if abs(ang) > 45:
            return False
        q = np.array([x, y]) + np.linspace(0.03, 1, 80)[:, None] * v
        return not np.any((np.abs(q[:, 0]) < L / 2 - 1e-6) & (np.abs(q[:, 1]) < W / 2 - 1e-6))

    cov = np.array([any(sees(m, t) for m in mods) for t in pts])
    ax.add_patch(Circle((0, 0), R, fill=False, ec="black", lw=0.8, ls=(0, (4, 4)), zorder=2))
    ax.scatter(pts[cov, 0], pts[cov, 1], s=12, color="black", zorder=3)
    ax.scatter(pts[~cov, 0], pts[~cov, 1], s=90, facecolors="white", edgecolors="black", linewidths=1.6, zorder=3)
    ax.scatter(pts[~cov, 0], pts[~cov, 1], s=40, marker="x", color="black", linewidths=1.2, zorder=4)
    ax.text(0, -1.7, r"evaluation ring $D$, radius $r^*$", fontsize=22, color="black", ha="center", bbox=dict(fc="white", ec="none", pad=2))
    # body and candidate mounting points
    ax.add_patch(Rectangle((-L / 2, -W / 2), L, W, fc="white", ec="black", lw=2.0, hatch="///", zorder=4))
    ax.text(-0.08, -0.02, "robot\n0.8 × 0.6 m", fontsize=20, color="black", ha="center", va="center", zorder=6, bbox=dict(fc="white", ec="none", pad=2))
    xs = np.arange(-0.4, 0.41, 0.1); ys = np.arange(-0.2, 0.21, 0.1)
    cand = [(x, s * W / 2) for x in xs for s in (1, -1)] + [(s * L / 2, y) for y in ys for s in (1, -1)]
    ax.scatter(*zip(*cand), s=16, facecolors="white", edgecolors="black", linewidths=0.8, zorder=5)
    for (x, y, yaw) in mods:
        ax.add_patch(Rectangle((x - 0.035, y - 0.035), 0.07, 0.07, fc="black", ec="black", zorder=6))
    # a pair (p, q), its baseline and the line of sight to a critical point s_d
    p, q = np.array([0.4, 0.15]), np.array([0.1, 0.3])
    sd = R * np.array([np.cos(np.radians(30)), np.sin(np.radians(30))])
    ax.plot(*zip(p, q), color="black", lw=1.6, zorder=7)
    m = (p + q) / 2
    ax.plot(*zip(m, sd), color="black", lw=1.1, ls=(0, (6, 3)), zorder=7)
    # effective baseline: the part of q-p perpendicular to the line of sight m -> s_d
    u = (sd - m) / np.linalg.norm(sd - m); nrm = np.array([-u[1], u[0]])
    c = m + 0.38 * u
    pp, qq = c + np.dot(p - m, nrm) * nrm, c + np.dot(q - m, nrm) * nrm
    for a_, b_ in ((p, pp), (q, qq)):
        ax.plot(*zip(a_, b_), color="black", lw=0.9, ls=(0, (2, 2)), zorder=7)
    ax.plot(*zip(pp, qq), color="black", lw=4, zorder=8, solid_capstyle="butt")
    ax.add_patch(Circle(sd, 0.035, fc="black", ec="black", zorder=8))
    ax.text(sd[0] + 0.08, sd[1] + 0.06, r"$s_d$", fontsize=24, color="black")
    lab = c + 0.2 * nrm + 0.06 * u
    ax.text(lab[0], lab[1], r"$B_{pqd}$", fontsize=22, color="black", ha="center", va="center", zorder=9, bbox=dict(fc="white", ec="none", pad=1))
    ax.text(p[0] + 0.06, p[1] - 0.03, r"$p$", fontsize=22, color="black", zorder=8)
    ax.text(q[0] - 0.03, q[1] - 0.13, r"$q$", fontsize=22, color="black", zorder=8, bbox=dict(fc="white", ec="none", pad=1))
    # legend (left margin, outside the ring)
    lx, ly = -2.9, 1.55
    items = [(dict(marker="o", s=16, facecolors="white", edgecolors="black"), "candidate mounting point"),
             (dict(marker="s", s=60, color="black"), "installed module, FoV ±45°"),
             (dict(marker="o", s=14, color="black"), r"evaluation point $s_d \in D$"),
             (dict(marker="o", s=90, facecolors="white", edgecolors="black", linewidths=1.6), "point not covered: blind")]
    for i, (kw, lab) in enumerate(items):
        ax.scatter([lx + 0.05], [ly - i * 0.22], zorder=9, **kw)
        if i == 3:
            ax.scatter([lx + 0.05], [ly - i * 0.22], s=40, marker="x", color="black", linewidths=1.2, zorder=10)
        ax.text(lx + 0.15, ly - i * 0.22, lab, fontsize=22, color="black", va="center", zorder=9)
    yy = ly - len(items) * 0.22
    ax.plot([lx - 0.02, lx + 0.12], [yy, yy], color="black", lw=1.0, ls=(0, (12, 3, 2, 3)))
    ax.text(lx + 0.17, yy, "critical sector C (travel ±45°)", fontsize=22, color="black", va="center")
    yy -= 0.22
    ax.plot([lx - 0.02, lx + 0.12], [yy, yy], color="black", lw=4, solid_capstyle="butt")
    ax.text(lx + 0.17, yy, r"$B_{pqd}$: part of $qp$ $\perp$ ray to $s_d$", fontsize=22, color="black", va="center")
    save(fig, "geometry_bw")


if __name__ == "__main__":
    module(); aperture(); geometry()


def sets():
    """Schematic of the index sets: J, Psi_j, P, D, C, Q, K (not to scale)."""
    fig, ax = canvas(760, 700, (-1.62, 1.62), (-1.52, 1.46))
    L, W, R = 0.8, 0.6, 1.12
    # ring D and critical sector C
    th = np.radians(np.arange(0, 360, 12))
    ax.add_patch(Circle((0, 0), R, fill=False, ec=GREY, lw=1, ls=(0, (4, 4))))
    crit = np.abs((np.degrees(th) + 180) % 360 - 180) <= 45
    ax.scatter(R * np.cos(th[~crit]), R * np.sin(th[~crit]), s=22, color=GREY, zorder=3)
    ax.scatter(R * np.cos(th[crit]), R * np.sin(th[crit]), s=60, color=NAVY, zorder=3)
    for a_ in (-45, 45):
        ax.plot([0.45 * np.cos(np.radians(a_)), 1.3 * np.cos(np.radians(a_))],
                [0.45 * np.sin(np.radians(a_)), 1.3 * np.sin(np.radians(a_))], color=NAVY, lw=1.3, ls="--")
    ax.text(1.12, 1.12, r"$C \subseteq D$", fontsize=26, color=NAVY, ha="center")
    ax.text(1.12, 1.0, "critical sector", fontsize=17, color=NAVY, ha="center", va="top")
    ax.text(-0.95, -1.12, r"$D$: points $s_d$" + "\n" + r"on a ring of radius $r^*$", fontsize=19, color=BODY, ha="center")
    # body and mounting points J
    ax.add_patch(Rectangle((-L / 2, -W / 2), L, W, fc="white", ec=INK, lw=2, zorder=4))
    xs = np.arange(-0.4, 0.41, 0.2); ys = np.arange(-0.1, 0.11, 0.2)
    J = [(x, s * W / 2) for x in xs for s in (1, -1)] + [(s * L / 2, y) for y in ys for s in (1, -1)]
    ax.scatter(*zip(*J), s=26, color=GREY, zorder=5)
    ax.text(0, 0.02, "robot body", fontsize=17, color=BODY, ha="center", va="center", zorder=6)
    ax.annotate(r"$j \in J$: mounting points", xy=(-0.4, -0.3), xytext=(-1.55, -0.62), fontsize=20, color=INK,
                arrowprops=dict(arrowstyle="-", color=GREY, lw=1), zorder=7)
    # yaw angles at one point: Psi_j, and one pose p = (j, psi)
    j0 = np.array([-0.2, 0.3])
    for a_ in (60, 90, 120):
        arrow(ax, j0, j0 + 0.32 * np.array([np.cos(np.radians(a_)), np.sin(np.radians(a_))]),
              color=GREY if a_ != 90 else NAVY, lw=1.6 if a_ != 90 else 3, ms=12)
    ax.text(-0.2, 0.72, r"$\Psi_j$: yaw angles at $j$", fontsize=20, color=INK, ha="center")
    ax.annotate(r"pose $p = (j, \psi) \in P$", xy=(-0.21, 0.5), xytext=(-1.58, 0.42), fontsize=20, color=NAVY,
                arrowprops=dict(arrowstyle="-", color=NAVY, lw=1), zorder=7)
    # a pair (p, q) in Q
    p, q = np.array([0.4, 0.1]), np.array([0.2, 0.3])
    for m in (p, q):
        ax.add_patch(Rectangle(m - 0.04, 0.08, 0.08, fc=NAVY, zorder=6))
    ax.plot(*zip(p, q), color=ORANGE, lw=3, zorder=7)
    ax.text(0.72, 0.42, r"$(p, q) \in Q$", fontsize=21, color=ORANGE, ha="center")
    # conflicting pair in K
    k1, k2 = np.array([0.4, -0.3]), np.array([0.4, -0.1])
    for m in (k1, k2):
        ax.add_patch(Rectangle(m - 0.04, 0.08, 0.08, fc="white", ec=ORANGE, lw=2, zorder=6))
    ax.text(0.47, -0.2, "×", fontsize=26, color=ORANGE, ha="left", va="center", zorder=7)
    ax.annotate(r"$(p', q') \in K$: conflict" + "\n(overlap, mutual illumination)", xy=(0.45, -0.3),
                xytext=(0.05, -0.85), fontsize=18, color=ORANGE, ha="left",
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1), zorder=7)
    save(fig, "sets_diagram")


def eps_plane():
    """Schematic objective plane (cost, eta): the level eta >= eps cuts the plane; the cheapest layout
    above the line is one Pareto point; sweeping eps traces the staircase front. Black and white."""
    K = "black"
    fig = plt.figure(figsize=(560 / 72, 430 / 72), dpi=72 * S)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.13, 0.15, 0.82, 0.80])
    rng = np.random.default_rng(3)
    n = rng.integers(5, 13, 160)
    eta = np.clip(0.05 + 0.055 * (n - 5) ** 0.9 * rng.uniform(0.25, 1.0, n.size), 0, 0.62)
    front_n = np.arange(5, 13)
    front_e = np.array([max(eta[n == k].max(), 0) for k in front_n])
    front_e = np.maximum.accumulate(front_e)
    ax.scatter(n + rng.uniform(-0.18, 0.18, n.size), eta, s=10, color="#9A9A9A", zorder=2)
    # staircase Pareto front
    xs, ys = [front_n[0]], [front_e[0]]
    for k, e in zip(front_n[1:], front_e[1:]):
        xs += [k, k]; ys += [ys[-1], e]
    ax.plot(xs, ys, color=K, lw=1.6, zorder=3)
    keep = np.r_[True, np.diff(front_e) > 1e-9]
    ax.scatter(front_n[keep], front_e[keep], s=46, facecolors="white", edgecolors=K, linewidths=1.6, zorder=4)
    # one level eps
    eps = 0.20
    ax.axhspan(0, eps, color="#E6E6E6", zorder=0)
    ax.axhline(eps, color=K, lw=1.2, ls=(0, (12, 3, 2, 3)), zorder=3)
    ax.text(4.55, eps + 0.012, r"level $\eta = \varepsilon$", fontsize=16, ha="left", va="bottom", color=K)
    ax.text(12.4, 0.035, r"excluded: $\eta < \varepsilon$", fontsize=15, ha="right", color=K)
    k0 = front_n[np.argmax(front_e >= eps)]; e0 = front_e[np.argmax(front_e >= eps)]
    ax.scatter([k0], [e0], s=90, color=K, zorder=5)
    ax.annotate("cheapest layout\nwith η ≥ ε", (k0, e0), (k0 - 2.3, e0 + 0.22), fontsize=15, color=K,
                arrowprops=dict(arrowstyle="-|>", color=K, lw=1.0), ha="center")
    ax.text(10.6, 0.40, "Pareto front", fontsize=16, color=K, ha="center")
    ax.text(6.0, 0.30, "grey dots: layouts", fontsize=14, color="#7A7A7A", ha="center")
    ax.text(12.6, 0.66, "illustrative data, not computed", fontsize=13, color="#7A7A7A", ha="right", style="italic")
    ax.set_xlim(4.4, 12.6); ax.set_ylim(0, 0.68)
    ax.set_xlabel(r"cost $f_1$ (number of modules)", fontsize=16)
    ax.set_ylabel(r"guaranteed baseline $\eta$, m", fontsize=16)
    ax.tick_params(labelsize=13)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.savefig("eps_plane.png", dpi=72 * S, transparent=True)
    plt.close(fig)
    print("eps_plane")
