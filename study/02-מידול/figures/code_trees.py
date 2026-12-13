"""Code trees for DC02: slide 7 (prefix code tree), slide 10 (decompression tree, not complete)
and a completion of the slide 10 code (K=1).

Run: python -P "study/02-מידול/figures/code_trees.py"  -> writes code_trees.png next to this file.
Leaves that are codewords are filled; unused branches (incomplete code) are drawn dashed in red.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CODES = [
    ("Slide 7: prefix code A=11 B=011 C=0011 D=1011 E=00011, K=0.53125",
     {"11": "A", "011": "B", "0011": "C", "1011": "D", "00011": "E"}),
    ("Slide 10: {000,001,101,11}, prefix, NOT complete, K=0.625",
     {"000": "a", "001": "b", "101": "c", "11": "d"}),
    ("Completion: add 01 and 100 -> K=1 (complete)",
     {"000": "a", "001": "b", "101": "c", "11": "d", "01": "e", "100": "f"}),
]


def draw(ax, title, code):
    depth = max(len(w) for w in code)
    prefixes = {w[:k] for w in code for k in range(len(w) + 1)}

    def pos(node):
        x, width = 0.5, 0.5
        for b in node:
            width /= 2
            x += width if b == "1" else -width
        return x, -len(node)

    for node in sorted(prefixes, key=len):
        if node in code:
            continue
        x0, y0 = pos(node)
        for b in "01":
            child = node + b
            x1, y1 = pos(child)
            if child in prefixes:
                ax.plot([x0, x1], [y0, y1], "k-", lw=1.2)
            else:  # unused branch: code is not complete here
                ax.plot([x0, x1], [y0, y1], "r--", lw=1.0)
                ax.plot(x1, y1, "o", mfc="white", mec="red", ms=7)
                ax.text(x1, y1 - 0.35, child + "\n(unused)", ha="center", va="top", fontsize=7, color="red")
            ax.text((x0 + x1) / 2 + (-0.02 if b == "0" else 0.02), (y0 + y1) / 2, b,
                    ha="right" if b == "0" else "left", fontsize=8, color="blue")
        ax.plot(x0, y0, "o", color="black", ms=4)
    for w, s in code.items():
        x, y = pos(w)
        ax.plot(x, y, "o", color="#cccc00", mec="black", ms=12)
        ax.text(x, y, s, ha="center", va="center", fontsize=9, weight="bold")
        ax.text(x, y - 0.35, w, ha="center", va="top", fontsize=7)
    ax.set_title(title, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(-depth - 1.2, 0.5)
    ax.axis("off")


fig, axes = plt.subplots(1, 3, figsize=(16, 5))
for ax, (title, code) in zip(axes, CODES):
    draw(ax, title, code)
fig.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "code_trees.png")
fig.savefig(out, dpi=110)
print(out)
