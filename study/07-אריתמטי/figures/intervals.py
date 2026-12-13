"""Interval narrowing for DC07 slide 13: P(A,B,C,D)=(0.2,0.2,0.4,0.2), message CCABD, tag 0.572."""
import os
from fractions import Fraction as F
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

syms = [("A", F(2, 10)), ("B", F(2, 10)), ("C", F(4, 10)), ("D", F(2, 10))]
msg = "CCABD"
tag = 0.572
lo, hi = F(0), F(1)
fig, ax = plt.subplots(figsize=(11, 5))
for step in range(len(msg) + 1):
    x = step * 2.2
    ax.plot([x, x], [0, 1], color="black", lw=1.5)
    r = hi - lo
    c = lo
    for s, p in syms:
        y0 = float((c - lo) / r)
        ax.plot([x - 0.15, x + 0.15], [y0, y0], color="black", lw=1)
        ax.text(x + 0.2, y0, f"{float(c):.5g}", fontsize=8, va="center")
        ax.text(x - 0.35, float((c + p * r / 2 - lo) / r), s, fontsize=10, color="tab:olive", va="center")
        c += p * r
    ax.plot([x - 0.15, x + 0.15], [1, 1], color="black", lw=1)
    ax.text(x + 0.2, 1, f"{float(hi):.5g}", fontsize=8, va="center")
    ax.plot([x], [(tag - float(lo)) / float(r)], "r<", ms=6)
    if step < len(msg):
        s = msg[step]
        c = lo
        for t, p in syms:
            if t == s:
                nlo, nhi = c, c + p * r
                break
            c += p * r
        ax.plot([x, x + 2.2], [float((nlo - lo) / r), 0], color="tab:blue", lw=0.8)
        ax.plot([x, x + 2.2], [float((nhi - lo) / r), 1], color="tab:blue", lw=0.8)
        ax.text(x + 1.0, 1.06, f"step {step+1}: {s}", fontsize=9, ha="center")
        lo, hi = nlo, nhi
ax.set_xlim(-0.6, len(msg) * 2.2 + 1.2)
ax.set_ylim(-0.05, 1.12)
ax.axis("off")
ax.set_title("Arithmetic decoding of 0.572 (red marker = tag): C C A B D", fontsize=11)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "intervals.png")
fig.savefig(out, dpi=110, bbox_inches="tight")
print("saved intervals.png")
