"""BWT matrix of T = mississippi (DC10, slides 11-12): cyclic shifts -> sorted, F and L columns, S vector."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T = "mississippi"
n = len(T)
rots = [T[i:] + T[:i] for i in range(n)]
srt = sorted(rots)
orig = srt.index(T)
L = "".join(r[-1] for r in srt)
F = "".join(r[0] for r in srt)
# S[i] = row j in L holding the same occurrence of F[i] (k-th c in F <-> k-th c in L)
S = []
for i, c in enumerate(F):
    k = F[:i].count(c)
    S.append([j for j, x in enumerate(L) if x == c][k])

fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
for ax, rows, title, mark in ((axes[0], rots, "Cyclic shifts of T", 0),
                              (axes[1], srt, f"Sorted   BWT(T)=({L},{orig})", orig)):
    ax.set_xlim(-2, n + 3)
    ax.set_ylim(n, -1.5)
    ax.axis("off")
    ax.set_title(title, fontsize=13)
    for r, row in enumerate(rows):
        ax.text(-1.5, r, str(r), ha="right", va="center", fontsize=10, color="gray")
        for c, ch in enumerate(row):
            color = "black"
            weight = "normal"
            if ax is axes[1] and c == 0:
                color, weight = "tab:blue", "bold"
            if ax is axes[1] and c == n - 1:
                color, weight = "tab:red", "bold"
            ax.text(c, r, ch, ha="center", va="center", family="monospace",
                    fontsize=13, color=color, fontweight=weight)
        if r == mark:
            ax.add_patch(plt.Rectangle((-0.5, r - 0.45), n, 0.9, fill=False,
                                       edgecolor="green", lw=1.8))
    if ax is axes[1]:
        ax.text(0, -1, "F", ha="center", color="tab:blue", fontsize=13, fontweight="bold")
        ax.text(n - 1, -1, "L", ha="center", color="tab:red", fontsize=13, fontweight="bold")
        ax.text(n + 1.5, -1, "S", ha="center", color="purple", fontsize=13, fontweight="bold")
        for r, s in enumerate(S):
            ax.text(n + 1.5, r, str(s), ha="center", va="center", fontsize=12, color="purple")

plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bwt_matrix.png")
plt.savefig(out, dpi=110)
print(out, "S =", S)
