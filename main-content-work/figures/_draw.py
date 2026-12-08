"""Drawing helpers shared by the diagram figures (boxes, arrows, cells)."""
from pathlib import Path

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from style import CLASSIC, CLASSIC_TINT, FILL, HERE, INK, LEARNED, LEARNED_TINT, MUTED, plt

TINT = {LEARNED: LEARNED_TINT, CLASSIC: CLASSIC_TINT, FILL: FILL}


def new_axes(width, height, y0=0.0):
    """Axes that fill a width x height inch figure; one data unit is one inch, so a font size in pt is its slide size."""
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(y0, y0 + height)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def text_size(ax, text, fontsize, weight="normal"):
    """Width and height of a text in inches (data units, because new_axes sets 1 unit = 1 inch)."""
    fig = ax.figure
    t = fig.text(0, 0, text, fontsize=fontsize, weight=weight)
    bb = t.get_window_extent(fig.canvas.get_renderer())
    t.remove()
    return bb.width / fig.dpi, bb.height / fig.dpi


def box(ax, cx, cy, w, h, text, edge=INK, fill=None, fontsize=12, weight="normal", color=INK, lw=1.4, ls="-",
        rounding=0.08, padx=0.12, pady=0.08):
    """Rounded box. A w or h of None is the size of the text plus padx left and right, pady above and below."""
    fill = fill or TINT.get(edge, FILL)
    if w is None or h is None:
        tw, th = text_size(ax, text, fontsize, weight)
        w = tw + 2 * padx if w is None else w
        h = th + 2 * pady if h is None else h
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={rounding}",
                                fc=fill, ec=edge, lw=lw, ls=ls, zorder=2))
    if text:
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color=color, weight=weight, zorder=3)
    return w, h


def arrow(ax, p0, p1, color=INK, lw=1.6, ls="-", rad=0.0, style="-|>", ms=12):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, zorder=4))


def label(ax, x, y, text, fontsize=12, color=INK, ha="center", va="center", **kw):
    ax.text(x, y, text, ha=ha, va=va, fontsize=fontsize, color=color, zorder=5, **kw)


def cell_strip(ax, x0, y, texts, w=0.5, h=0.5, fills=None, edge=INK, fontsize=12, colors=None):
    for i, t in enumerate(texts):
        f = fills[i] if fills else "white"
        ax.add_patch(Rectangle((x0 + i * w, y), w, h, fc=f, ec=edge, lw=1.2, zorder=2))
        if t != "":
            ax.text(x0 + (i + 0.5) * w, y + h / 2, str(t), ha="center", va="center", fontsize=fontsize,
                    color=(colors[i] if colors else INK), zorder=3)


def bracket(ax, x0, x1, y, down=True, color=INK, tick=0.12, lw=1.6):
    d = -tick if down else tick
    ax.plot([x0, x0, x1, x1], [y + d, y, y, y + d], color=color, lw=lw, zorder=4, solid_capstyle="butt")


def save_diagram(fig, stem, pad=0.04):
    """Write <stem>.png (400 dpi) and <stem>.svg next to this file, cropped to the drawing with a small pad."""
    for extension in ("png", "svg"):
        fig.savefig(Path(HERE) / f"{stem}.{extension}", dpi=400, bbox_inches="tight", pad_inches=pad)
    plt.close(fig)


def crop_fractions(fig, boxes, pad=0.04):
    """Fractions (x0, y0, x1, y1 from the top left) of data-unit boxes {name: (x0, y0, x1, y1)} in the cropped image."""
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    w, h = bb.width + 2 * pad, bb.height + 2 * pad
    out = {}
    for name, (x0, y0, x1, y1) in boxes.items():
        out[name] = tuple(round(v, 3) for v in ((x0 - bb.x0 + pad) / w, 1 - (y1 - bb.y0 + pad) / h,
                                                (x1 - bb.x0 + pad) / w, 1 - (y0 - bb.y0 + pad) / h))
    return out
