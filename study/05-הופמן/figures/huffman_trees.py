"""Huffman trees of lecture 5 (DC05): slide 10 (a:45..f:5), slide 7 (C1..C6) and the canonical tree of slide 16.
Run: python -P "study/05-הופמן/figures/huffman_trees.py"  -> writes PNGs next to this script."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# a node is (label, left, right) for an internal node, or a string for a leaf
def leaves(t):
    return 1 if isinstance(t, str) else leaves(t[1]) + leaves(t[2])

def depth(t):
    return 0 if isinstance(t, str) else 1 + max(depth(t[1]), depth(t[2]))

def draw(ax, t, x0, x1, y, code=""):
    """Leaves get equal horizontal slots; returns the (x, y) of this node."""
    if isinstance(t, str):
        x = (x0 + x1) / 2
        ax.text(x, y, f"{t}\n{code}", ha="center", va="top", fontsize=10,
                bbox=dict(boxstyle="round", fc="#f3ec9a", ec="k"))
        return x, y
    nl, nr = leaves(t[1]), leaves(t[2])
    xm = x0 + (x1 - x0) * nl / (nl + nr)
    lx, ly = draw(ax, t[1], x0, xm, y - 1, code + "0")
    rx, ry = draw(ax, t[2], xm, x1, y - 1, code + "1")
    x = (lx + rx) / 2
    for cx, cy, b in ((lx, ly, "0"), (rx, ry, "1")):
        ax.plot([x, cx], [y, cy], "k-", lw=1, zorder=0)
        ax.text((x + cx) / 2 + (-0.12 if b == "0" else 0.12), (y + cy) / 2, b, color="blue",
                ha="center", va="center", fontsize=10)
    ax.text(x, y, t[0], ha="center", va="center", fontsize=10,
            bbox=dict(boxstyle="circle", fc="#c9e3c9", ec="k"))
    return x, y

def save(t, name, title):
    fig, ax = plt.subplots(figsize=(1.3 * leaves(t) + 1, 1.3 * depth(t) + 1.2))
    draw(ax, t, 0, leaves(t), 0)
    ax.set_xlim(-0.2, leaves(t) + 0.2)
    ax.set_ylim(-depth(t) - 0.9, 0.5)
    ax.set_title(title)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, name), dpi=110)
    plt.close(fig)

# slide 10: f:5 e:9 c:12 b:13 d:16 a:45
slide10 = ("100", "a:45", ("55", ("25", "c:12", "b:13"), ("30", ("14", "f:5", "e:9"), "d:16")))
save(slide10, "slide10_tree.png", "DC05 slide 10: Huffman tree, sum w*l = 224")

# slides 4-5, 7: p = 0.67, 0.11, 0.07, 0.06, 0.05, 0.04
slide7 = ("1.0", "C1 .67", (".33", (".2", "C2 .11", (".09", "C5 .05", "C6 .04")), (".13", "C3 .07", "C4 .06")))
save(slide7, "slide7_tree.png", "DC05 slides 4-5, 7: E(C,P) = 1.75")

# slide 16: canonical code c,d=0000,0001  a,b,e=001,010,011  f,g=10,11
canon = ("", ("", ("", ("", "c", "d"), "a"), ("", "b", "e")), ("", "f", "g"))
save(canon, "slide16_canonical.png", "DC05 slide 16: canonical tree (long codewords on the left)")
print("ok")
