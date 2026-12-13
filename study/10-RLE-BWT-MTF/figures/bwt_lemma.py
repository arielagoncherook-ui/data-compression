"""Matrices A and A' (DC10, slides 14-15): A' = A with the last column L moved to the front."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T = "mississippi"
n = len(T)
A = sorted(T[i:] + T[:i] for i in range(n))
A2 = [r[-1] + r[:-1] for r in A]  # rotate each row right by one

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, rows, title in ((axes[0], A, "A (sorted)"), (axes[1], A2, "A' = L moved to front")):
    ax.set_xlim(-1.5, n)
    ax.set_ylim(n, -1.5)
    ax.axis("off")
    ax.set_title(title, fontsize=13)
    for r, row in enumerate(rows):
        ax.text(-1.2, r, str(r), ha="right", va="center", fontsize=10, color="gray")
        for c, ch in enumerate(row):
            col = "black"
            if ax is axes[0] and c == n - 1:
                col = "tab:red"
            if ax is axes[1] and c == 0:
                col = "tab:red"
            if ax is axes[1] and c == 1:
                col = "tab:blue"
            ax.text(c, r, ch, ha="center", va="center", family="monospace", fontsize=13, color=col)
axes[1].text(0, -1, "L", ha="center", color="tab:red", fontsize=12, fontweight="bold")
axes[1].text(1, -1, "F", ha="center", color="tab:blue", fontsize=12, fontweight="bold")
axes[0].text(n - 1, -1, "L", ha="center", color="tab:red", fontsize=12, fontweight="bold")
axes[0].text(0, -1, "F", ha="center", color="tab:blue", fontsize=12, fontweight="bold")
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bwt_lemma.png")
plt.savefig(out, dpi=110)
print(out)
