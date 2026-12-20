"""Render a clean greyscale architectural floor plan of a map spec.

Usage:
    python tools/greybox/render_floorplan.py maps/01_foundry/spec.json
    python tools/greybox/render_floorplan.py --all
    python tools/greybox/render_floorplan.py maps/01_foundry/spec.json --background maps/01_foundry/renders/ue_topdown.png

Default output: <map>/renders/floorplan.png. With --background, the UE top-down capture is
used as the base image, with the same zones and labels drawn on top
(output: renders/ue_topdown_labeled.png).

Orientation: page right = +u = -Y, page down = +v = +X, the same as the UE Top viewport.
Strictly monochrome.
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

import specio as S  # noqa: E402

PAPER = "#ffffff"
INK = "#111111"
GREYS = {
    "floor0": "#f7f7f7", "plat1": "#ececec", "plat2": "#e0e0e0", "plat3": "#d3d3d3",
    "site": "#e6e6e6", "spawn": "#f1f1f1", "ramp": "#dcdcdc",
    "cover": "#9c9c9c", "wall": "#3a3a3a", "outline": "#000000",
}
FONT = "DejaVu Sans"


def uv_rect(rect):
    """spec rect [x1,y1,x2,y2] (cm) -> (u1, v1, u2, v2) in metres."""
    x1, y1, x2, y2 = rect
    return -y2 / 100, x1 / 100, -y1 / 100, x2 / 100


def uv_pt(p):
    return -p[1] / 100, p[0] / 100


def surface_color(b):
    t, s = b["type"], b.get("style", "")
    if t in ("floor", "platform"):
        if s in ("site", "spawn"):
            return GREYS[s]
        top = b["z"][1]
        return GREYS["floor0"] if top <= 0 else GREYS["plat1"] if top <= 150 else \
            GREYS["plat2"] if top <= 300 else GREYS["plat3"]
    return GREYS.get(t, "#bbbbbb")


def halo(lw=3):
    return [pe.withStroke(linewidth=lw, foreground=PAPER)]


def render(spec_path, background=None, out=None, dpi=220):
    spec = S.load_spec(spec_path)
    blocks = spec["blocks"]
    bu, bv = spec["bounds_m"]["u"], spec["bounds_m"]["v"]
    w_m, h_m = bu[1] - bu[0], bv[1] - bv[0]
    pad = 6
    fig_w = 15.0
    fig_h = fig_w * (h_m + 2 * pad + 9) / (w_m + 2 * pad)
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi, facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, (h_m + 2 * pad) / (h_m + 2 * pad + 9)])
    ax.set_facecolor(PAPER)

    if background:
        img = plt.imread(background)
        cam = spec["camera"]
        cu, cv = uv_pt(cam["center"])
        ow, oh = cam["ortho_width"] / 100, cam["ortho_height"] / 100
        ax.imshow(img, extent=(cu - ow / 2, cu + ow / 2, cv + oh / 2, cv - oh / 2), zorder=0,
                  interpolation="lanczos")
    else:
        order = {"wall": 0, "floor": 1, "platform": 2, "ramp": 3, "cover": 4, "outline": 9}
        for b in sorted(blocks, key=lambda b: order.get(b["type"], 5)):
            if b["type"] in ("ceiling", "mechanic"):
                continue
            u1, v1, u2, v2 = uv_rect(b["rect"])
            ax.add_patch(Rectangle((u1, v1), u2 - u1, v2 - v1, facecolor=surface_color(b),
                                   edgecolor="none", lw=0, zorder=order.get(b["type"], 5)))
            if b["type"] == "ramp":
                # fine stair hatching across the slope direction
                axis_u = b.get("rise", "+x") in ("+y", "-y")
                step = 0.6
                if axis_u:
                    k = u1 + step
                    while k < u2 - 1e-6:
                        ax.plot([k, k], [v1, v2], color="#8a8a8a", lw=0.5, zorder=3.5)
                        k += step
                else:
                    k = v1 + step
                    while k < v2 - 1e-6:
                        ax.plot([u1, u2], [k, k], color="#8a8a8a", lw=0.5, zorder=3.5)
                        k += step
                # arrow pointing uphill
                cu_, cv_ = (u1 + u2) / 2, (v1 + v2) / 2
                du, dv = {"+x": (0, 1), "-x": (0, -1), "+y": (-1, 0), "-y": (1, 0)}[b.get("rise", "+x")]
                span = (abs(u2 - u1) if du else abs(v2 - v1)) * 0.3
                ax.annotate("", xy=(cu_ + du * span, cv_ + dv * span), xytext=(cu_ - du * span, cv_ - dv * span),
                            arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.9), zorder=3.6)

    # zones
    for z in spec.get("zones", []):
        u1, v1, u2, v2 = uv_rect(z["rect"])
        if z["kind"] == "site":
            ax.add_patch(Rectangle((u1, v1), u2 - u1, v2 - v1, fill=False, edgecolor=INK,
                                   lw=1.3, ls=(0, (6, 4)), zorder=10))
            ax.text((u1 + u2) / 2, (v1 + v2) / 2, z.get("letter", z["label"][0]), ha="center",
                    va="center", fontsize=64, fontweight="bold", color=INK, alpha=0.22,
                    family=FONT, zorder=10.5)
            ax.text(u1 + 0.8, v1 + 0.8, z["label"].upper(), ha="left", va="top", fontsize=7.5,
                    fontweight="bold", color=INK, family=FONT, zorder=11, path_effects=halo())
        elif z["kind"] == "plant":
            ax.add_patch(Rectangle((u1, v1), u2 - u1, v2 - v1, facecolor="#ffffff", edgecolor=INK, lw=1.0, zorder=10.6))
            ax.plot([u1 + 0.3, u2 - 0.3], [v1 + 0.3, v2 - 0.3], color=INK, lw=1.2, zorder=10.7)
            ax.plot([u1 + 0.3, u2 - 0.3], [v2 - 0.3, v1 + 0.3], color=INK, lw=1.2, zorder=10.7)
        elif z["kind"] == "post":
            from matplotlib.patches import Circle
            ax.add_patch(Circle(((u1 + u2) / 2, (v1 + v2) / 2), 0.75, facecolor="#ffffff", edgecolor=INK,
                                lw=1.0, zorder=10.6))
            ax.add_patch(Circle(((u1 + u2) / 2, (v1 + v2) / 2), 0.25, facecolor=INK, lw=0, zorder=10.7))
        elif z["kind"] in ("spawn_atk", "spawn_def"):
            ax.add_patch(Rectangle((u1, v1), u2 - u1, v2 - v1, fill=False, edgecolor="#777777",
                                   lw=0, hatch="////", zorder=10))
            ax.text((u1 + u2) / 2, (v1 + v2) / 2, z["label"].upper(), ha="center", va="center",
                    fontsize=9, fontweight="bold", color=INK, family=FONT, zorder=11,
                    path_effects=halo(4))

    for lab in spec.get("labels", []):
        u, v = uv_pt(lab["at"])
        ax.text(u, v, lab["text"].upper(), ha="center", va="center", fontsize=6.3, color=INK,
                family=FONT, zorder=12, path_effects=halo())

    ax.set_xlim(bu[0] - pad, bu[1] + pad)
    ax.set_ylim(bv[1] + pad, bv[0] - pad)
    ax.set_aspect("equal")
    ax.axis("off")

    # scale bar (bottom-left)
    sx, sy = bu[0], bv[1] + pad * 0.55
    for i in range(5):
        ax.add_patch(Rectangle((sx + i * 5, sy), 5, 0.8, facecolor=INK if i % 2 == 0 else PAPER,
                               edgecolor=INK, lw=0.8, zorder=20))
    ax.text(sx, sy - 0.6, "0", fontsize=6.5, ha="center", va="bottom", family=FONT)
    ax.text(sx + 25, sy - 0.6, "25 m", fontsize=6.5, ha="center", va="bottom", family=FONT)

    # title block
    tax = fig.add_axes([0, (h_m + 2 * pad) / (h_m + 2 * pad + 9), 1, 9 / (h_m + 2 * pad + 9)])
    tax.axis("off")
    tax.set_xlim(0, 1)
    tax.set_ylim(0, 1)
    tax.text(0.035, 0.62, spec["name"].upper(), fontsize=26, fontweight="bold", family=FONT,
             color=INK, va="center")
    tax.text(0.035, 0.22, spec.get("theme", ""), fontsize=10, family=FONT, color="#444444", va="center")
    sites = sum(1 for z in spec.get("zones", []) if z["kind"] == "site")
    tax.text(0.965, 0.62, f"{sites}-SITE  ·  {w_m:.0f} × {h_m:.0f} M  ·  v{spec.get('version', 1)}",
             fontsize=10, family=FONT, color=INK, ha="right", va="center")
    legend = [Patch(facecolor=GREYS["floor0"], edgecolor=INK, lw=0.6, label="Floor"),
              Patch(facecolor=GREYS["plat2"], edgecolor=INK, lw=0.6, label="Raised"),
              Patch(facecolor=GREYS["ramp"], edgecolor=INK, lw=0.6, label="Ramp / stairs"),
              Patch(facecolor=GREYS["cover"], edgecolor=INK, lw=0.6, label="Cover"),
              Patch(facecolor=GREYS["wall"], edgecolor=INK, lw=0.6, label="Wall / structure"),
              Patch(facecolor=PAPER, edgecolor=INK, lw=0.9, ls="--", label="Objective site")]
    if any(z["kind"] == "plant" for z in spec.get("zones", [])):
        from matplotlib.lines import Line2D
        legend += [Line2D([], [], marker="X", ls="", color=INK, markerfacecolor=INK, markersize=6, label="Plant spot"),
                   Line2D([], [], marker="o", ls="", color=INK, markerfacecolor="#ffffff", markersize=6, label="Post-plant")]
    tax.legend(handles=legend, loc="center right", bbox_to_anchor=(0.97, 0.2), ncol=len(legend),
               frameon=False, fontsize=7.5, handlelength=1.6, prop={"family": FONT, "size": 7.5})
    tax.plot([0.035, 0.965], [0.02, 0.02], color=INK, lw=1.2, scalex=False, scaley=False)

    spec_path = Path(spec_path)
    default = "ue_topdown_labeled.png" if background else "floorplan.png"
    out = Path(out) if out else spec_path.parent / "renders" / default
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=PAPER)
    plt.close(fig)
    print(f"wrote {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--all", action="store_true", help="every maps/NN_*/spec.json except 00")
    ap.add_argument("--background", help="UE top-down capture to use as the base image")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.all:
        for p in sorted(S.REPO_ROOT.glob("maps/[0-9][0-9]_*/spec.json")):
            if p.parent.name.startswith("00_"):
                continue
            bg = p.parent / "renders" / "ue_topdown.png"
            render(p, background=str(bg) if args.background == "auto" and bg.exists() else None)
    else:
        render(S.resolve_spec_path(args.spec), background=args.background, out=args.out)


if __name__ == "__main__":
    main()
