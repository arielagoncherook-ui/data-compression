"""Code trees for lecture 3: minimal binary code (n=5) and truncated unary (n=4).

Run: python -P "study/03-קודים-סטטיים/figures/code_trees.py"  -> writes code_trees.png next to this file.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw_code_tree(ax, codes, title):
    """codes: dict label -> codeword. Draws the binary tree (0 = left, 1 = right)."""
    depth = max(len(c) for c in codes.values())
    nodes = {""}
    for c in codes.values():
        for i in range(len(c) + 1):
            nodes.add(c[:i])

    def pos(p):
        x = 0.0
        w = 0.5
        for b in p:
            x += -w if b == "0" else w
            w /= 2
        return x, -len(p)

    leaves = {c: s for s, c in codes.items()}
    for p in nodes:
        x, y = pos(p)
        for b in "01":
            q = p + b
            if q in nodes:
                x2, y2 = pos(q)
                ax.plot([x, x2], [y, y2], color="#555", lw=1.2, zorder=1)
                ax.text((x + x2) / 2 + (-0.04 if b == "0" else 0.04), (y + y2) / 2 + 0.08, b,
                        ha="center", va="center", fontsize=10, color="#b00")
    for p in nodes:
        x, y = pos(p)
        if p in leaves:
            ax.add_patch(plt.Rectangle((x - 0.07, y - 0.22), 0.14, 0.44, color="#cde", zorder=2))
            ax.text(x, y + 0.05, str(leaves[p]), ha="center", va="center", fontsize=11, zorder=3)
            ax.text(x, y - 0.42, p, ha="center", va="center", fontsize=9, family="monospace")
        else:
            ax.add_patch(plt.Circle((x, y), 0.05, color="#333", zorder=2))
    ax.set_title(title, fontsize=11)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-depth - 0.8, 0.4)
    ax.axis("off")


fig, axes = plt.subplots(1, 2, figsize=(10, 4))
draw_code_tree(axes[0], {1: "00", 2: "01", 3: "10", 4: "110", 5: "111"},
               "Minimal binary, n=5 (DC03 slide 5)")
draw_code_tree(axes[1], {1: "0", 2: "10", 3: "110", 4: "111"},
               "Unary truncated for known n=4")
fig.tight_layout()
out = Path(__file__).with_suffix(".png")
fig.savefig(out, dpi=110)
print(out)
