"""Draws the LZ78 trie, T = badadadabaab (DC09 slide 7). Run: python -P lz78_trie.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

EDGES = [(0,1,"b"),(0,2,"a"),(0,3,"d"),(1,6,"a"),(2,4,"d"),(2,7,"b"),(4,5,"a")]
LABELS = {0:"0\nε",1:"1\nb",2:"2\na",3:"3\nd",4:"4\nad",5:"5\nada",6:"6\nba",7:"7\nab"}
TITLE = "LZ78 trie, T = badadadabaab (DC09 slide 7)"

children = {}
for p, c, s in EDGES:
    children.setdefault(p, []).append((c, s))
root = EDGES[0][0]
pos, depth = {}, {}
counter = [0]

def place(n, d):
    depth[n] = d
    kids = children.get(n, [])
    if not kids:
        pos[n] = counter[0]; counter[0] += 1
    else:
        for c, _ in kids:
            place(c, d + 1)
        pos[n] = sum(pos[c] for c, _ in kids) / len(kids)

place(root, 0)
fig, ax = plt.subplots(figsize=(7, 4.5))
for p, c, s in EDGES:
    x0, y0, x1, y1 = pos[p], -depth[p], pos[c], -depth[c]
    ax.plot([x0, x1], [y0, y1], "k-", zorder=1)
    ax.text((x0 + x1) / 2 - 0.12, (y0 + y1) / 2, s, fontsize=13, color="crimson", ha="right", va="center")
for n in pos:
    ax.scatter(pos[n], -depth[n], s=2000, c="white", edgecolors="navy", zorder=2)
    ax.text(pos[n], -depth[n], LABELS[n], ha="center", va="center", fontsize=10, zorder=3)
ax.set_title(TITLE)
ax.axis("off")
ax.margins(0.15)
fig.tight_layout()
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lz78_trie.png"), dpi=110)
