"""Encoding a full binary tree with 2n-1 bits (DC04 slides 11-12).

Run: python -P "study/04-שאנון-פאנו/figures/bfs_tree.py"  -> writes bfs_tree.png next to this file.
Each node shows its bit (1 = interior, 0 = leaf); the small number above it is its BFS order.
Left: the slide 12 tree (string 1 11 1001 0000). Right: the Shannon-Fano tree of slide 14.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TREES = [
    ("DC04 slide 12: n=6, 1 11 1001 0000 (11 bits)",
     {"000": "A", "001": "B", "01": "C", "10": "D", "110": "E", "111": "F"}),
    ("Shannon-Fano tree of slide 14: n=6, 1 01 11 0001 00 (11 bits)",
     {"0": "0.67", "100": "0.11", "101": "0.07", "110": "0.06", "1110": "0.05", "1111": "0.04"}),
]


def draw(ax, title, code):
    nodes = {w[:k] for w in code for k in range(len(w) + 1)}
    order = sorted(nodes, key=lambda s: (len(s), s))  # BFS = level by level, left to right

    leaves = sorted((w for w in nodes if w in code), key=lambda s: s.ljust(10, "0") + s)
    xs = {w: (i + 0.5) / len(leaves) for i, w in enumerate(leaves)}
    for node in sorted(nodes, key=len, reverse=True):
        if node not in xs:
            xs[node] = (xs[node + "0"] + xs[node + "1"]) / 2

    def pos(node):
        return xs[node], -len(node)

    for node in nodes:
        if node in code:
            continue
        x0, y0 = pos(node)
        for b in "01":
            x1, y1 = pos(node + b)
            ax.plot([x0, x1], [y0, y1], "k-", lw=1.2, zorder=1)
            ax.text((x0 + x1) / 2 + (-0.02 if b == "0" else 0.02), (y0 + y1) / 2, b,
                    ha="center", va="center", fontsize=8, color="teal")
    for i, node in enumerate(order, 1):
        x, y = pos(node)
        leaf = node in code
        ax.scatter([x], [y], s=520, c="#fff3b0" if leaf else "#c9e4ff", edgecolors="k", zorder=2)
        ax.text(x, y, "0" if leaf else "1", ha="center", va="center", fontsize=11, weight="bold", zorder=3)
        ax.text(x, y + 0.3, str(i), ha="center", va="center", fontsize=7, color="purple")
        if leaf:
            ax.text(x, y - 0.38, code[node], ha="center", va="center", fontsize=8)
    bits = "".join("0" if n in code else "1" for n in order)
    ax.set_title(title + "\nBFS bits: " + bits, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(-max(len(w) for w in code) - 0.7, 0.6)
    ax.axis("off")


fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
for ax, (title, code) in zip(axes, TREES):
    draw(ax, title, code)
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bfs_tree.png")
plt.savefig(out, dpi=130)
print("wrote", out)
