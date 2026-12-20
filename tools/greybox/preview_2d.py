"""Render a top-down preview PNG of a map spec.

Usage:
    python tools/greybox/preview_2d.py [path/to/spec.json] [--out file.png] [--no-routes]

Orientation matches the UE5 Top viewport: +X points down, +Y points left.
Default output: <map folder>/renders/preview.png
"""
import argparse
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import cm, colors  # noqa: E402
from matplotlib.patches import FancyArrow, Rectangle  # noqa: E402

import specio as S  # noqa: E402

DRAW_ORDER = ["floor", "platform", "ramp", "cover", "mechanic", "wall", "ceiling"]


def to_plot_rect(rect):
    """Spec rect [x1,y1,x2,y2] -> plot (left, bottom, width, height) with Y horizontal, X vertical."""
    x1, y1, x2, y2 = rect
    return y1, x1, y2 - y1, x2 - x1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--no-routes", action="store_true")
    args = ap.parse_args()

    path = S.resolve_spec_path(args.spec)
    spec = S.load_spec(path)
    blocks = spec.get("blocks", [])
    speed = S.run_speed(spec)

    rects = [b["rect"] for b in blocks] + [z["rect"] for z in spec.get("zones", [])]
    if not rects:
        raise SystemExit("spec has no geometry")
    xmin = min(r[0] for r in rects); xmax = max(r[2] for r in rects)
    ymin = min(r[1] for r in rects); ymax = max(r[3] for r in rects)
    pad = 300
    w_cm, h_cm = (ymax - ymin) + 2 * pad, (xmax - xmin) + 2 * pad
    scale = 14.0 / max(w_cm, h_cm)
    fig, ax = plt.subplots(figsize=(max(6.0, w_cm * scale) + 1.5, max(6.0, h_cm * scale) + 1.0), dpi=130)

    walk_tops = [b["z"][1] for b in blocks if b.get("type") in ("floor", "platform", "ramp")]
    zlo, zhi = (min(walk_tops), max(walk_tops)) if walk_tops else (0, 1)
    if zhi - zlo < 1:
        zhi = zlo + 1
    norm = colors.Normalize(vmin=zlo, vmax=zhi)
    cmap = matplotlib.colormaps["YlGnBu"]

    for t in DRAW_ORDER:
        for b in (b for b in blocks if b.get("type") == t):
            l, bo, w, h = to_plot_rect(b["rect"])
            z0, z1 = b["z"]
            if t in ("floor", "platform"):
                ax.add_patch(Rectangle((l, bo), w, h, facecolor=cmap(0.15 + 0.7 * norm(z1)),
                                       edgecolor="#868e96", lw=0.6, zorder=1))
                if z1 != 0:
                    ax.text(l + w / 2, bo + h / 2, f"{z1:+.0f}", ha="center", va="center",
                            fontsize=6, color="#212529", zorder=8)
            elif t == "ramp":
                ax.add_patch(Rectangle((l, bo), w, h, facecolor=cmap(0.15 + 0.7 * norm(z1)),
                                       edgecolor="#2b8a3e", lw=0.8, hatch="///", zorder=2))
                d = b.get("rise", "+x")
                cx, cy = l + w / 2, bo + h / 2
                dx, dy = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 0), "-y": (-1, 0)}[d]
                span = (h if d[1] == "x" else w) * 0.35
                ax.add_patch(FancyArrow(cx - dx * span, cy - dy * span, 2 * dx * span, 2 * dy * span,
                                        width=min(w, h) * 0.06, head_width=min(w, h) * 0.25,
                                        head_length=span * 0.5, length_includes_head=True,
                                        color="#2b8a3e", zorder=3))
                ax.text(cx, cy, f"{S.ramp_angle_deg(b):.0f}°", fontsize=6, ha="center", va="center",
                        color="#1b4332", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
            elif t == "ceiling":
                ax.add_patch(Rectangle((l, bo), w, h, fill=False, edgecolor=S.TYPE_COLORS[t],
                                       lw=1.0, ls=":", hatch="..", zorder=6))
            else:
                ax.add_patch(Rectangle((l, bo), w, h, facecolor=S.TYPE_COLORS[t],
                                       edgecolor="#212529", lw=0.5, zorder=4))
                if t in ("cover", "mechanic") and min(w, h) >= 120:
                    ax.text(l + w / 2, bo + h / 2, f"{z1 - z0:.0f}", ha="center", va="center",
                            fontsize=5.5, color="#212529", zorder=8)

    for z in spec.get("zones", []):
        l, bo, w, h = to_plot_rect(z["rect"])
        c = S.ZONE_COLORS.get(z.get("kind"), "#5c5f66")
        ax.add_patch(Rectangle((l, bo), w, h, fill=True, facecolor=colors.to_rgba(c, 0.07),
                               edgecolor=c, lw=1.4, ls="--", zorder=5))
        # Axes are inverted (UE Top view), so the visual top-left corner is (max Y, min X).
        ax.text(l + w - 40, bo + 40, z.get("label", z["id"]), color=c, fontsize=8, fontweight="bold",
                ha="left", va="top", zorder=9)

    if not args.no_routes:
        for r in spec.get("routes", []):
            pts = [S.point3(p) for p in r.get("points", [])]
            if len(pts) < 2:
                continue
            c = S.TEAM_COLORS.get(r.get("team", "neutral"), "#495057")
            ax.plot([p[1] for p in pts], [p[0] for p in pts], color=c, lw=1.6, alpha=0.85,
                    marker="o", ms=2.5, zorder=7)
            t = S.route_length(r["points"]) / speed
            tgt = r.get("target_s")
            flag = ""
            if tgt:
                flag = " OK" if tgt[0] <= t <= tgt[1] else (" UNDER" if t < tgt[0] else " OVER")
            ax.annotate(f"{r['id']}: {t:.1f}s{flag}", (pts[-1][1], pts[-1][0]), fontsize=6.5, color=c,
                        xytext=(4, 4), textcoords="offset points", zorder=10,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))

    for lab in spec.get("labels", []):
        p = S.point3(lab["at"])
        ax.text(p[1], p[0], lab["text"], fontsize=7, ha="center", va="center", color="#212529",
                style="italic", zorder=9,
                bbox=dict(boxstyle="round,pad=0.2", fc="#fff9db", ec="#e9c46a", lw=0.5, alpha=0.9))

    ps = spec.get("player_start")
    if ps:
        ax.plot(ps[1], ps[0], marker="*", ms=10, color="#d9480f", zorder=11)

    # UE5 Top viewport (verified in UE 5.6): +X points DOWN, +Y points LEFT.
    ax.set_xlim(ymax + pad, ymin - pad)
    ax.set_ylim(xmax + pad, xmin - pad)
    ax.set_aspect("equal")
    step = 1000 if max(w_cm, h_cm) < 15000 else 2000
    xt = range(int(math.floor((ymin - pad) / step) * step), int(ymax + pad) + 1, step)
    yt = range(int(math.floor((xmin - pad) / step) * step), int(xmax + pad) + 1, step)
    ax.set_xticks(list(xt)); ax.set_xticklabels([f"{v / 100:.0f}" for v in xt], fontsize=7)
    ax.set_yticks(list(yt)); ax.set_yticklabels([f"{v / 100:.0f}" for v in yt], fontsize=7)
    ax.grid(True, color="#dee2e6", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel("← +Y (m)", fontsize=8)
    ax.set_ylabel("+X (m) →  (down)", fontsize=8)
    ax.set_title(f"{spec.get('name')}  v{spec.get('version', '?')}   "
                 f"(top view, run {speed:.0f} cm/s)", fontsize=10)
    sm = cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("walkable top height (cm)", fontsize=7)
    cb.ax.tick_params(labelsize=6)

    out = args.out or str(path.parent / "renders" / "preview.png")
    from pathlib import Path
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
