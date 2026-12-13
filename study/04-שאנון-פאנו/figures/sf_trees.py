"""Shannon-Fano trees (DC04 slides 14-15).

Run: python -P "study/04-שאנון-פאנו/figures/sf_trees.py"  -> writes sf_trees.png next to this file.
Left: slide 14 (E=1.75). Middle: slide 15, Shannon-Fano (lengths 2,2,3,3,3,4,4, E=2.7).
Right: slide 15, the better code C' (lengths 2,3,3,3,3,3,3, E=2.6; this is what Huffman gives).
Every internal node shows the total probability of its class.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TREES = [
    ("slide 14: Shannon-Fano, E(C,P)=1.75",
     {"0": 0.67, "100": 0.11, "101": 0.07, "110": 0.06, "1110": 0.05, "1111": 0.04}),
    ("slide 15: Shannon-Fano C, E(C,P)=2.7",
     {"00": 0.4, "01": 0.1, "100": 0.1, "101": 0.1, "110": 0.1, "1110": 0.1, "1111": 0.1}),
    ("slide 15: better code C', E(C',P)=2.6",
     {"00": 0.4, "010": 0.1, "011": 0.1, "100": 0.1, "101": 0.1, "110": 0.1, "111": 0.1}),
]


def draw(ax, title, code):
    nodes = {w[:k] for w in code for k in range(len(w) + 1)}

    def weight(node):
        return sum(p for w, p in code.items() if w.startswith(node))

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
            if node + b not in nodes:
                continue
            x1, y1 = pos(node + b)
            ax.plot([x0, x1], [y0, y1], "k-", lw=1.2, zorder=1)
            ax.text((x0 + x1) / 2 + (-0.025 if b == "0" else 0.025), (y0 + y1) / 2, b,
                    ha="center", va="center", fontsize=8, color="teal")
    for node in nodes:
        x, y = pos(node)
        leaf = node in code
        ax.scatter([x], [y], s=650, c="#fff3b0" if leaf else "#c9e4ff", edgecolors="k", zorder=2)
        ax.text(x, y, f"{weight(node):.2f}".rstrip("0").rstrip("."), ha="center", va="center",
                fontsize=7, zorder=3)
        if leaf:
            ax.text(x, y - 0.42, node, ha="center", va="center", fontsize=8, weight="bold")
    ax.set_title(title, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(-max(len(w) for w in code) - 0.8, 0.5)
    ax.axis("off")


fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
for ax, (title, code) in zip(axes, TREES):
    draw(ax, title, code)
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sf_trees.png")
plt.savefig(out, dpi=130)
print("wrote", out)
