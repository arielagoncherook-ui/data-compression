"""Draws dynamic-Huffman (FGK, DC06 slide 9) trees step by step, in the orientation of the
slides: new symbol LEFT, NYT RIGHT, node numbers grow right-to-left and bottom-up.
The trees are computed by tools/dc.py (class FGK), so they are exactly what `dc.py dhuff` prints.

Writes next to this script:
  fgk_ABBCCC.png   - new worked example: dhuff ABBCCC --alphabet ABCD
  slide10_EEEE.png - the exercise of DC06 slide 10 (insert EEEE)
Run:  python -P "study/06-הופמן-דינמי/figures/fgk_trees.py"
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import dc  # noqa: E402


def kids(t, n):
    # internal orientation of dc.FGK is the mirror of the slides -> reverse
    return [n.right, n.left] if n.left else []


def layout(t):
    pos, x = {}, [0]

    def rec(n, d):
        ks = kids(t, n)
        if not ks:
            pos[n] = (x[0], -d)
            x[0] += 1
        else:
            for k in ks:
                rec(k, d + 1)
            pos[n] = ((pos[ks[0]][0] + pos[ks[1]][0]) / 2, -d)
    rec(t.root, 0)
    return pos


def draw(ax, t, title, code_note=""):
    pos = layout(t)
    for n, (x, y) in pos.items():
        for i, k in enumerate(kids(t, n)):
            kx, ky = pos[k]
            ax.plot([x, kx], [y, ky], color="#9a9a20", lw=1.5, zorder=1)
            ax.text((x + kx) / 2 + (-0.12 if i == 0 else 0.12), (y + ky) / 2, str(i),
                    fontsize=8, color="gray", ha="center", va="center")
    for n, (x, y) in pos.items():
        leaf_new = n.leaf() and n is not t.nyt
        ax.scatter([x], [y], s=520, facecolor="#fffbe0" if leaf_new else "white",
                   edgecolor="#b5b500", lw=2, zorder=2)
        ax.text(x, y, str(n.w), ha="center", va="center", fontsize=10, zorder=3)
        ax.text(x + 0.18, y + 0.28, f"#{t.order.index(n) + 1}", fontsize=8, color="dimgray")
        if n.leaf():
            lab = "NYT" if n is t.nyt else n.sym
            ax.text(x, y - 0.42, lab, ha="center", va="top", fontsize=9, color="teal",
                    fontweight="bold")
    ax.set_title(title, fontsize=10)
    if code_note:
        ax.text(0.5, -0.02, code_note, transform=ax.transAxes, ha="center", va="top", fontsize=9)
    ax.set_xlim(-0.7, max(p[0] for p in pos.values()) + 0.7)
    ax.set_ylim(min(p[1] for p in pos.values()) - 0.9, 0.6)
    ax.axis("off")


def emitted(t, ch, alphabet):
    if ch in t.leaves:
        return dc.flip(t.code(t.leaves[ch]), True)
    nyt = dc.flip(t.code(t.nyt), True)
    raw = dc.raw_code(ch, alphabet) if alphabet else f"raw({ch})"
    return (nyt + " " + raw).strip()


def run(t, text, alphabet, fname, first_title, cols):
    states = [(first_title, "")]
    snaps = [None]
    figs = []
    n = len(text) + 1
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(3.6 * cols, 3.4 * rows))
    axes = list(axes.flat)
    i = 0
    if t.root.leaf() and t.root is t.nyt:
        axes[0].scatter([0], [0], s=520, facecolor="white", edgecolor="#b5b500", lw=2)
        axes[0].text(0, 0, "0", ha="center", va="center")
        axes[0].text(0, -0.42, "NYT", ha="center", va="top", color="teal", fontweight="bold")
        axes[0].text(0.18, 0.28, "#1", fontsize=8, color="dimgray")
        axes[0].set_xlim(-1, 1); axes[0].set_ylim(-1, 0.6); axes[0].axis("off")
        axes[0].set_title(first_title, fontsize=10)
    else:
        draw(axes[0], t, first_title)
    for k, ch in enumerate(text, 1):
        out = emitted(t, ch, alphabet)
        t.update(ch, [])
        assert t.check()
        draw(axes[k], t, f"after symbol {k}: '{ch}'", f"sent: {out}")
    for ax in axes[n:]:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(HERE / fname, dpi=110)
    plt.close(fig)


def slide10_tree():
    t = dc.FGK()
    N = dc.Node
    root = t.root
    i7 = N(6, None, root); D = N(10, "D", root)
    root.left, root.right, root.w = i7, D, 16
    i5 = N(2, None, i7); i6 = N(4, None, i7); i7.left, i7.right = i5, i6
    nyt = N(0, None, i5); C = N(2, "C", i5); i5.left, i5.right = nyt, C
    B = N(2, "B", i6); A = N(2, "A", i6); i6.left, i6.right = B, A
    t.nyt = nyt
    t.leaves = {"A": A, "B": B, "C": C, "D": D}
    t.order = [nyt, C, B, A, i5, i6, i7, D, root]
    assert t.check()
    return t


if __name__ == "__main__":
    run(dc.FGK(), "ABBCCC", "ABCD", "fgk_ABBCCC.png", "start: only NYT", cols=4)
    run(slide10_tree(), "EEEE", None, "slide10_EEEE.png", "DC06 slide 10: start", cols=3)
    print("wrote", HERE / "fgk_ABBCCC.png", HERE / "slide10_EEEE.png")
