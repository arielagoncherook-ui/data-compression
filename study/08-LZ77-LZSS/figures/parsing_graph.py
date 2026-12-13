"""Optimal parsing graph for DC08 slide 3: T = aaabccbaaaa, shortest path highlighted."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

T = "aaabccbaaaa"
D = {"a": "10", "b": "1111110", "c": "111110", "aa": "0", "aaaa": "11111110",
     "ab": "11111111", "baa": "110", "bccb": "1110", "bccba": "11110"}
n = len(T)
edges = []  # (i, j, word, cost) with 1-based vertices
for i in range(n):
    for w, c in D.items():
        if T.startswith(w, i):
            edges.append((i + 1, i + 1 + len(w), w, len(c)))
# shortest path (DAG, left to right)
INF = 10 ** 9
dist = {v: INF for v in range(1, n + 2)}
prev = {}
dist[1] = 0
for v in range(1, n + 2):
    for (i, j, w, c) in edges:
        if i == v and dist[i] + c < dist[j]:
            dist[j] = dist[i] + c
            prev[j] = (i, w, c)
path = set()
v = n + 1
while v != 1:
    i, w, c = prev[v]
    path.add((i, v, w))
    v = i

fig, ax = plt.subplots(figsize=(15, 6))
for v in range(1, n + 2):
    ax.add_patch(plt.Circle((v, 0), 0.22, fc="white", ec="black", zorder=3))
    ax.text(v, 0, str(v), ha="center", va="center", zorder=4, fontsize=10)
    ax.text(v, -0.45, f"d={dist[v]}", ha="center", fontsize=8, color="darkgreen")
    if v <= n:
        ax.text(v + 0.5, 0.12, T[v - 1], ha="center", fontsize=11, color="gray")
k_up = 0
for (i, j, w, c) in edges:
    on = (i, j, w) in path
    span = j - i
    if span == 1:
        rad = 0.0
    else:
        k_up += 1
        rad = -0.35 if k_up % 2 else 0.35
    arr = FancyArrowPatch((i + 0.22, 0), (j - 0.22, 0), connectionstyle=f"arc3,rad={rad}",
                          arrowstyle="-|>", mutation_scale=10,
                          color="red" if on else "lightsteelblue", lw=2.5 if on else 1, zorder=2)
    ax.add_patch(arr)
    mx = (i + j) / 2
    my = -rad * span * 0.5 if span > 1 else 0.28
    ax.text(mx, my, f"{w}:{c}", ha="center", fontsize=8,
            color="red" if on else "steelblue",
            bbox=dict(fc="white", ec="none", alpha=0.8, pad=0.5))
ax.set_xlim(0.4, n + 1.6)
ax.set_ylim(-2.2, 2.2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(f"T = {T}: edge (i,j) = word x_i..x_(j-1) in D, label = |lambda(w)|; "
             f"shortest path 1 -> {n+1} (red) costs {dist[n+1]} bits", fontsize=11)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parsing_graph.png")
plt.savefig(out, dpi=120, bbox_inches="tight")
print("saved parsing_graph.png, cost", dist[n + 1])
