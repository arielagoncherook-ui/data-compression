"""dc.py: step-by-step calculator for the Data Compression course (Prof. Dana Shapira).

The purpose is to CHECK a hand calculation, not to replace it. Every command prints the
intermediate steps in the same form as the lecture slides, so you can find the exact step
where your calculation went wrong.

Run from the repo root (Windows: set PYTHONIOENCODING=utf-8 if Hebrew/symbols print badly):
    python -P tools/dc.py <command> [args]      python -P tools/dc.py -h

Commands (lecture in brackets):
  entropy   probs/text -> H(P), I(s), E(C,P), K(C)                       [1-2]
  ud        Sardinas-Patterson / dangling-suffix UD test                  [1]
  kraft     K(C) for a list of codeword lengths, prefix code if K<=1      [1-2]
  int       unary, binary, minimal binary, Elias gamma/delta,
            Golomb, Rice, Fibonacci (Fib1, Fib2) for integers             [3]
  shannon   Shannon code lengths ceil(log2 1/p)                           [4]
  sf        Shannon-Fano                                                  [4]
  huffman   Huffman merges, lengths, E(C,P); --canonical tables           [5]
  canonical canonical Huffman (num, firstcode, codewords) from lengths    [5]
  dhuff     dynamic Huffman (FGK, the slide algorithm): tree per step     [6]
  fwd       forward-looking Huffman                                       [6]
  arith     static arithmetic encode/decode (exact fractions)             [7]
  aarith    adaptive arithmetic coding (counts start at 1)                [7]
  lz77      LZ77 triples (offset, length, char), with self reference     [8]
  lzss      LZSS literals / (offset, length) pairs                        [8]
  lz78      LZ78 pairs (index, char) and bit counts                       [9]
  lzw       LZW encode / decode                                           [9]
  rle       binary run-length with k bits and escape 2^k-1                [10]
  bwt       BWT forward (matrix, L, index) and inverse                    [10]
  mtf       move-to-front encode / decode                                 [10]
  ppm       PPMC trace (escapes, probabilities, optional exclusion)       [11]

Conventions are those of the slides. Where the slides themselves are ambiguous (ties in
Huffman, 0/1 labels, dynamic-Huffman orientation) the tool says so: an exam answer that
differs only in a tie-break or a 0/1 swap is usually still correct.
"""
from __future__ import annotations

import argparse
import heapq
import itertools
import math
import sys
from fractions import Fraction

# ---------------------------------------------------------------- helpers

def frac(s: str) -> Fraction:
    """Exact fraction from '0.4', '2/5' or '3'."""
    return Fraction(s)


def parse_dist(spec: str) -> list[tuple[str, Fraction]]:
    """'a:0.4,b:0.1' -> [(a, 0.4), ...]   or a plain text -> counts/len in order of appearance.
    A comma inside a plain text is not supported; use the a:p form."""
    if ":" in spec:
        out = []
        for part in spec.split(","):
            sym, p = part.rsplit(":", 1)
            out.append((sym, frac(p)))
        return out
    counts: dict[str, int] = {}
    for ch in spec:
        counts[ch] = counts.get(ch, 0) + 1
    n = len(spec)
    return [(c, Fraction(k, n)) for c, k in counts.items()]


def show(x: Fraction | float, digits: int = 6) -> str:
    """Exact decimal when it is short; otherwise a rounded decimal, plus the fraction if it is small."""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        d = x.denominator
        while d % 2 == 0:
            d //= 2
        while d % 5 == 0:
            d //= 5
        if d == 1:                                   # terminating decimal
            s = f"{float(x):.15f}".rstrip("0").rstrip(".")
            if Fraction(s) == x and len(s) <= digits + 8:
                return s
        s = f"{float(x):.{digits}f}"
        return f"~{s} (={x})" if x.denominator < 10000 else f"~{s}"
    return f"{x:.{digits}f}".rstrip("0").rstrip(".")


def log2(x) -> float:
    return math.log2(float(x))


def table(rows: list[list], header: list[str]) -> str:
    rows = [[str(c) for c in r] for r in rows]
    w = [max(len(header[i]), *(len(r[i]) for r in rows)) if rows else len(header[i])
         for i in range(len(header))]
    line = lambda r: "  ".join(c.ljust(w[i]) for i, c in enumerate(r))
    return "\n".join([line(header), line(["-" * x for x in w])] + [line(r) for r in rows])


def bits_for(n: int) -> int:
    """ceil(log2 n), with 0 for n <= 1."""
    return 0 if n <= 1 else math.ceil(math.log2(n))


def to_bin(v: int, width: int) -> str:
    return format(v, "b").zfill(width) if width > 0 else ""

# ---------------------------------------------------------------- lecture 1-2

def cmd_entropy(a):
    dist = parse_dist(a.dist)
    total = sum(p for _, p in dist)
    if total != 1:
        print(f"! sum of probabilities = {show(total)} (not 1)")
    rows, H = [], 0.0
    codes = a.codes.split(",") if a.codes else None
    E = Fraction(0)
    for i, (s, p) in enumerate(dist):
        I = -log2(p) if p > 0 else float("inf")
        H += float(p) * I if p > 0 else 0
        r = [s, show(p), f"{I:.4f}"]
        if codes:
            r += [codes[i], len(codes[i])]
            E += p * len(codes[i])
        rows.append(r)
    hdr = ["s", "p", "I(s)=-log2 p"] + (["code", "|c|"] if codes else [])
    print(table(rows, hdr))
    print(f"\nH(P) = -sum p log2 p = {H:.4f} bits/symbol")
    if codes:
        K = sum(Fraction(1, 2 ** len(c)) for c in codes)
        print(f"E(C,P) = sum p|c| = {show(E)}   (redundancy E-H = {float(E) - H:.4f})")
        print(f"K(C) = sum 2^-|c| = {show(K)}  ->  " +
              ("complete (K=1)" if K == 1 else "K<1: not complete" if K < 1 else "K>1: NOT UD"))


def cmd_kraft(a):
    ls = [int(x) for x in a.lengths.split(",")]
    K = sum(Fraction(1, 2 ** l) for l in ls)
    terms = " + ".join(f"2^-{l}" for l in ls)
    print(f"K = {terms} = {show(K)}")
    if K > 1:
        print("K > 1: no UD code (and so no prefix code) has these lengths (McMillan).")
    else:
        print("K <= 1: a prefix code with these lengths exists (Kraft)." +
              (" K = 1: it is complete." if K == 1 else ""))
        print("example (canonical) prefix code:", ", ".join(canonical_from_lengths(ls)[0]))


def cmd_ud(a):
    C = a.codes.split(",")
    if len(set(C)) < len(C):
        print("Two codewords are identical, so the code is NOT UD.")
        return
    print("codewords:", C)
    # dangling-suffix closure, as on the slides (and Sardinas-Patterson)
    seen = list(C)
    queue = list(C)
    pairs_done = set()
    step = 0
    while True:
        new = []
        for x in seen:
            for y in seen:
                if x == y or (x, y) in pairs_done:
                    continue
                pairs_done.add((x, y))
                if y.startswith(x):
                    d = y[len(x):]
                    tag_x = "cw" if x in C else "suffix"
                    tag_y = "cw" if y in C else "suffix"
                    if x in C and y in C or (x in C) != (y in C):
                        step += 1
                        print(f"{step:>2}. {x} ({tag_x}) is a prefix of {y} ({tag_y}) -> dangling suffix {d}")
                        if d in C:
                            print(f"    {d} is a codeword, so the code is NOT UD.")
                            return
                        if d not in seen and d not in new:
                            new.append(d)
        if not new:
            print("No new dangling suffixes, so the code IS UD.")
            return
        seen += new
        print("    list now:", seen)

# ---------------------------------------------------------------- lecture 3

def unary(x):
    return "1" * (x - 1) + "0"


def minimal_binary(r, b):
    """Code r in 1..b (the slide's Golomb convention 0 < r <= b): the first 2^ceil(log b)-b get
    floor(log b) bits, the rest ceil(log b) bits."""
    if b == 1:
        return ""
    L = math.ceil(math.log2(b))
    short = 2 ** L - b
    v = r - 1
    if v < short:
        return to_bin(v, L - 1)
    return to_bin(v + short, L)


def elias_gamma(x):
    n = x.bit_length()
    return unary(n) + format(x, "b")[1:]


def elias_delta(x):
    n = x.bit_length()
    return elias_gamma(n) + format(x, "b")[1:]


def golomb(x, b):
    q = (x - 1) // b
    r = x - q * b
    return unary(q + 1) + " " + minimal_binary(r, b), q, r


def rice(x, k):
    return unary(((x - 1) >> k) + 1) + " " + (to_bin((x - 1) & ((1 << k) - 1), k) if k else "")


def fib_numbers(limit):
    F = [1, 2]
    while F[-1] <= limit:
        F.append(F[-1] + F[-2])
    return F


def fib_repr(n):
    """Zeckendorf digits low-to-high over the basis 1,2,3,5,8,..."""
    F = fib_numbers(n)
    digits = [0] * len(F)
    m = n
    for i in range(len(F) - 1, -1, -1):
        if F[i] <= m:
            digits[i] = 1
            m -= F[i]
    while digits and digits[-1] == 0:
        digits.pop()
    return digits, F


def fib1(n):
    d, _ = fib_repr(n)
    return "".join(map(str, d)) + "1"


def fib2(n):
    if n == 1:
        return "1"
    return "10" + fib1(n - 1)[:-1]


def cmd_int(a):
    xs = [int(t) for t in a.values.split(",")]
    rows = []
    for x in xs:
        r = [x, unary(x), elias_gamma(x), elias_delta(x)]
        if a.b:
            r.append(golomb(x, a.b)[0])
        if a.k is not None:
            r.append(rice(x, a.k))
        r += [fib1(x), fib2(x)]
        rows.append(r)
    hdr = ["x", "unary", "Elias gamma", "Elias delta"] + ([f"Golomb b={a.b}"] if a.b else []) + \
          ([f"Rice k={a.k}"] if a.k is not None else []) + ["Fib1", "Fib2"]
    print(table(rows, hdr))
    if a.b:
        b = a.b
        L = math.ceil(math.log2(b)) if b > 1 else 0
        print(f"\nGolomb b={b}: q=(x-1) div b, r=x-q*b in 1..b, unary(q+1) + minimal_binary(r,b).")
        print(f"  minimal binary for b={b}: {2**L - b} short words of {L-1} bits, the rest {L} bits:",
              ", ".join(f"r={r}:{minimal_binary(r, b)}" for r in range(1, b + 1)))
    if a.n:
        n = a.n
        L = math.ceil(math.log2(n)) if n > 1 else 0
        print(f"\nminimal binary code for n={n}: {2**L - n} words of {L-1} bits, {2*n - 2**L} of {L} bits:")
        print("  ", ", ".join(f"{i}:{minimal_binary(i, n)}" for i in range(1, n + 1)))
    x = xs[0]
    d, F = fib_repr(x)
    used = [f"{F[i]}" for i in range(len(d)) if d[i]]
    print(f"\nFibonacci: {x} = " + " + ".join(reversed(used)) +
          f"; digits low->high over 1,2,3,5,8..: {''.join(map(str, d))}; Fib1 = digits + '1' = {fib1(x)}")

# ---------------------------------------------------------------- lecture 4

def cmd_shannon(a):
    dist = parse_dist(a.dist)
    rows, L, H = [], Fraction(0), 0.0
    for s, p in dist:
        l = math.ceil(-log2(p) - 1e-12)
        rows.append([s, show(p), f"{-log2(p):.4f}", l])
        L += p * l
        H -= float(p) * log2(p)
    print(table(rows, ["s", "p", "log2 1/p", "|c|=ceil"]))
    K = sum(Fraction(1, 2 ** r[3]) for r in rows)
    print(f"\nH = {H:.4f},  L = {show(L)},  H <= L < H+1.  K(C) = {show(K)} <= 1")


def cmd_sf(a):
    dist = sorted(parse_dist(a.dist), key=lambda t: -t[1])
    codes = {s: "" for s, _ in dist}
    first, second = ("0", "1") if a.first == "0" else ("1", "0")

    def split(group, depth):
        if len(group) <= 1:
            return
        total = sum(p for _, p in group)
        best, best_i = None, 1
        acc = Fraction(0)
        for i in range(1, len(group)):
            acc += group[i - 1][1]
            diff = abs(total - 2 * acc)
            if best is None or diff < best:
                best, best_i = diff, i
        A, B = group[:best_i], group[best_i:]
        print("  " * depth + f"{[s for s,_ in A]} ({show(sum(p for _,p in A))}) <-{first} | "
              f"{second}-> {[s for s,_ in B]} ({show(sum(p for _,p in B))})")
        for s, _ in A:
            codes[s] += first
        for s, _ in B:
            codes[s] += second
        split(A, depth + 1)
        split(B, depth + 1)

    split(dist, 0)
    E = sum(p * len(codes[s]) for s, p in dist)
    print()
    print(table([[s, show(p), codes[s]] for s, p in dist], ["s", "p", "code"]))
    print(f"\nE(C,P) = {show(E)}   (the first, higher group gets '{first}'; --first 1 swaps)")

# ---------------------------------------------------------------- lecture 5

def huffman_lengths(dist, verbose=True):
    cnt = itertools.count()
    heap = [(p, next(cnt), [s]) for s, p in dist]
    heapq.heapify(heap)
    depth = {s: 0 for s, _ in dist}
    children = {}
    step = 0
    while len(heap) > 1:
        p1, _, g1 = heapq.heappop(heap)
        p2, _, g2 = heapq.heappop(heap)
        for s in g1 + g2:
            depth[s] += 1
        step += 1
        if verbose:
            print(f"{step:>2}. merge {''.join(g1)}({show(p1)}) + {''.join(g2)}({show(p2)}) = {show(p1 + p2)}"
                  f"    remaining: {[show(v) for v in sorted([x[0] for x in heap] + [p1 + p2], reverse=True)]}")
        heapq.heappush(heap, (p1 + p2, next(cnt), g1 + g2))
    return depth


def canonical_from_lengths(ls, symbols=None):
    """The lecture algorithm (DC05 slide 18). Returns (codewords in input order, num, firstcode)."""
    n = len(ls)
    maxl = max(ls)
    num = [0] * (maxl + 2)
    for l in ls:
        num[l] += 1
    first = [0] * (maxl + 2)
    first[maxl] = 0
    for l in range(maxl - 1, 0, -1):
        # lecture: /2 (assignment 3: even for Huffman lengths). If K<1 the sum can be odd;
        # rounding up keeps the code prefix-free.
        first[l] = (first[l + 1] + num[l + 1] + 1) // 2
    nxt = first[:]
    codes = []
    for l in ls:
        codes.append(to_bin(nxt[l], l))
        nxt[l] += 1
    return codes, num, first


def print_canonical(ls, syms):
    codes, num, first = canonical_from_lengths(ls)
    maxl = max(ls)
    print("l          :", "  ".join(f"{l:>2}" for l in range(1, maxl + 1)))
    print("num[l]     :", "  ".join(f"{num[l]:>2}" for l in range(1, maxl + 1)))
    print("firstcode[l]:", " ".join(f"{first[l]:>2}" for l in range(1, maxl + 1)),
          "  (firstcode[maxlen]=0, firstcode[l]=(firstcode[l+1]+num[l+1])/2)")
    odd = [l for l in range(1, maxl) if (first[l + 1] + num[l + 1]) % 2]
    if odd:
        print(f"note: firstcode[l+1]+num[l+1] is odd for l={odd} (K<1, not Huffman lengths); rounded up so the code stays prefix-free")
    print()
    print(table([[s, l, c, int(c, 2)] for s, l, c in zip(syms, ls, codes)], ["s", "l", "codeword", "value"]))
    print("\nsymbol[l, j] table (j = codeword - firstcode[l]):")
    by = {}
    for s, l, c in zip(syms, ls, codes):
        by.setdefault(l, []).append((int(c, 2) - first[l], s))
    for l in sorted(by):
        print(f"  l={l}: " + ", ".join(f"[{j}]={s}" for j, s in sorted(by[l])))


def cmd_huffman(a):
    dist = parse_dist(a.dist)
    tot = sum(p for _, p in dist)
    if tot != 1:  # integer counts -> probabilities
        dist = [(s, p / tot) for s, p in dist]
    depth = huffman_lengths(dist)
    syms = [s for s, _ in dist]
    ls = [depth[s] for s in syms]
    E = sum(p * depth[s] for s, p in dist)
    H = -sum(float(p) * log2(p) for _, p in dist if p > 0)
    print()
    print(table([[s, show(p), depth[s]] for s, p in dist], ["s", "p", "|c|"]))
    print(f"\nE(C,P) = {show(E)},  H(P) = {H:.4f}")
    print("Ties may be broken differently; the lengths multiset and E(C,P) are what must match.")
    if a.canonical:
        print("\n--- canonical Huffman (lecture algorithm, symbols in the given order) ---")
        print_canonical(ls, syms)


def cmd_canonical(a):
    ls = [int(x) for x in a.lengths.split(",")]
    syms = a.symbols.split(",") if a.symbols else [str(i + 1) for i in range(len(ls))]
    print_canonical(ls, syms)

# ---------------------------------------------------------------- lecture 6: dynamic Huffman

class Node:
    __slots__ = ("w", "sym", "left", "right", "parent")

    def __init__(self, w=0, sym=None, parent=None):
        self.w, self.sym, self.parent = w, sym, parent
        self.left = self.right = None

    def leaf(self):
        return self.left is None


class FGK:
    """Dynamic Huffman with the update procedure of DC06 slide 9.

    Internally the standard orientation is used: in a split the 0-node (NYT) is the left child,
    and numbers grow left-to-right and bottom-up. The slides of DC06 (pp. 7-9) and the 2026 exam
    draw the mirror image: the new symbol is the LEFT child, NYT the right one, and numbers grow
    right-to-left. Mirroring changes nothing in the algorithm except 0<->1 in every codeword.
    """

    def __init__(self):
        self.root = Node()
        self.nyt = self.root
        self.order = [self.root]   # order[i] has number i+1 (NYT is always number 1)
        self.leaves = {}

    def code(self, node):
        bits = []
        while node.parent:
            bits.append("0" if node.parent.left is node else "1")
            node = node.parent
        return "".join(reversed(bits))

    def is_ancestor(self, a, b):
        while b:
            if b is a:
                return True
            b = b.parent
        return False

    def swap(self, a, b):
        if a is b:
            return
        pa, pb = a.parent, b.parent
        a_left = pa.left is a
        b_left = pb.left is b
        if a_left:
            pa.left = b
        else:
            pa.right = b
        if b_left:
            pb.left = a
        else:
            pb.right = a
        a.parent, b.parent = pb, pa
        i, j = self.order.index(a), self.order.index(b)
        self.order[i], self.order[j] = b, a

    def highest(self, q, leaves_only):
        best = q
        for n in self.order:
            if n.w == q.w and self.order.index(n) > self.order.index(best) and \
                    (n.leaf() or not leaves_only) and not self.is_ancestor(n, q) and n is not q.parent:
                best = n
        return best

    def update(self, sym, log):
        q = self.leaves.get(sym)
        if q is None:
            old = self.nyt
            old.left = Node(0, None, old)
            old.right = Node(0, sym, old)
            self.nyt = old.left
            self.leaves[sym] = old.right
            self.order = [old.left, old.right] + self.order
            q = old.right
            log.append(f"split NYT: new NYT and leaf {sym!r} (weight 0)")
        sib = q.parent.left if q.parent and q.parent.right is q else (q.parent.right if q.parent else None)
        if q.parent and sib is self.nyt:
            h = self.highest(q, leaves_only=True)
            if h is not q:
                log.append(f"q={self.name(q)} is a sibling of NYT: swap with highest leaf of weight {q.w}: {self.name(h)}")
                self.swap(q, h)
            q.w += 1
            q = q.parent
        while q is not self.root:
            h = self.highest(q, leaves_only=False)
            if h is not q:
                log.append(f"swap {self.name(q)} with highest-numbered node of weight {q.w}: {self.name(h)}")
                self.swap(q, h)
            q.w += 1
            q = q.parent
        q.w += 1

    # ---- Vitter's algorithm Lambda (the BANANAS example of DC06 pp. 15-28)
    def slots(self, nodes):
        return [(n.parent, n.parent.left is n) for n in nodes]

    def place(self, n, slot):
        par, is_left = slot
        if is_left:
            par.left = n
        else:
            par.right = n
        n.parent = par

    def slide_and_increment(self, p, log):
        wt = p.w
        i = self.order.index(p)
        j = i
        if p.leaf():      # slide past the internal nodes of the same weight
            while j + 1 < len(self.order) and self.order[j + 1].w == wt and not self.order[j + 1].leaf():
                j += 1
        else:             # slide past the leaves of weight wt+1
            while j + 1 < len(self.order) and self.order[j + 1].w == wt + 1 and self.order[j + 1].leaf():
                j += 1
        old_parent = p.parent
        if j > i and p is not self.root:
            moved = self.order[i:j + 1]
            before = f"slide {self.name(p)} ahead of " + ", ".join(self.name(x) for x in moved[1:])
            sl = self.slots(moved)
            new_order = moved[1:] + [p]
            for n, s in zip(new_order, sl):
                self.place(n, s)
            self.order[i:j + 1] = new_order
            log.append(before)
        p.w += 1
        return p.parent if p.leaf() else old_parent

    def update_vitter(self, sym, log):
        leaf_inc = None
        q = self.leaves.get(sym)
        if q is None:
            old = self.nyt
            old.left = Node(0, None, old)
            old.right = Node(0, sym, old)
            self.nyt = old.left
            self.leaves[sym] = old.right
            self.order = [old.left, old.right] + self.order
            log.append(f"split NYT: new NYT and leaf {sym!r}")
            q = old
            leaf_inc = old.right
        else:
            # swap q with the leader (highest number) of its block: same weight, leaves
            lead = q
            for n in self.order[self.order.index(q) + 1:]:
                if n.w == q.w and n.leaf():
                    lead = n
            if lead is not q and not self.is_ancestor(lead, q):
                log.append(f"swap {self.name(q)} with the leader of its block {self.name(lead)}")
                self.swap(q, lead)
            if q.parent and (q.parent.left is self.nyt or q.parent.right is self.nyt):
                leaf_inc = q
                q = q.parent
        while q is not None:
            q = self.slide_and_increment(q, log)
        if leaf_inc is not None:
            self.slide_and_increment(leaf_inc, log)

    def name(self, n):
        num = self.order.index(n) + 1
        if n is self.nyt:
            return f"#{num}(NYT,0)"
        if n.leaf():
            return f"#{num}({n.sym},{n.w})"
        return f"#{num}(int,{n.w})"

    def check(self):
        ws = [n.w for n in self.order]
        ok = all(ws[i] <= ws[i + 1] for i in range(len(ws) - 1))
        for i in range(0, len(self.order) - 1, 2):
            a, b = self.order[i], self.order[i + 1]
            ok = ok and a.parent is b.parent
        return ok

    def draw(self, mirror):
        lines = []

        def rec(n, prefix, label):
            kids = [n.left, n.right] if n.left else []
            if mirror:
                kids = kids[::-1]
            lines.append(f"{prefix}{label}{self.name(n)}")
            for i, k in enumerate(kids):
                bit = "0" if i == 0 else "1"
                rec(k, prefix + "    ", f"{bit}-")

        rec(self.root, "", "")
        return "\n".join(lines)


def flip(bits, mirror):
    return bits.translate(str.maketrans("01", "10")) if mirror else bits


def raw_code(sym, alphabet):
    if alphabet:
        if sym not in alphabet:
            sys.exit(f"symbol {sym!r} not in --alphabet")
        w = bits_for(len(alphabet))
        return to_bin(alphabet.index(sym), w)
    return format(ord(sym), "08b")


def cmd_dhuff(a):
    t = FGK()
    if a.orient is None:
        a.orient = "slides" if a.algo == "fgk" else "standard"
    mirror = a.orient == "slides"
    out = []
    for i, ch in enumerate(a.text):
        log = []
        if ch in t.leaves:
            c = flip(t.code(t.leaves[ch]), mirror)
            emitted = c
            desc = f"code of {ch!r} = {c}"
        else:
            nyt = flip(t.code(t.nyt), mirror)
            r = raw_code(ch, a.alphabet)
            emitted = nyt + " " + r if nyt else r
            desc = f"new symbol: NYT code '{nyt}' + raw code of {ch!r} '{r}'"
        if a.algo == "vitter":
            t.update_vitter(ch, log)
        else:
            t.update(ch, log)
        out.append(emitted)
        print(f"=== step {i} ({i+1}): symbol {ch!r}: {desc}")
        for l in log:
            print("   ", l)
        print(t.draw(mirror))
        if a.algo == "fgk" and not t.check():
            print("   ! sibling property check FAILED (bug?)")
        print()
    print("encoded:", " | ".join(out))
    print("bits   :", sum(len(x.replace(" ", "")) for x in out))
    print(f"(algorithm: {a.algo}; orientation: {a.orient}. 'slides' = new symbol left, NYT right, numbers grow "
          "right-to-left (DC06 pp.7-10, exam 2026). 'standard' = the mirror image (BANANAS, pp.15-28). "
          "Mirroring only swaps 0<->1 in the codewords.)")


def cmd_fwd(a):
    counts = {}
    for ch in a.text:
        counts[ch] = counts.get(ch, 0) + 1
    out = []
    for i, ch in enumerate(a.text):
        live = {s: c for s, c in counts.items() if c > 0}
        if len(live) == 1:
            print(f"step {i}: only {ch!r} remains, nothing needs to be sent")
            break
        depth = huffman_lengths([(s, Fraction(c)) for s, c in live.items()], verbose=False)
        syms = sorted(live, key=lambda s: (depth[s], s))
        codes, _, _ = canonical_from_lengths([depth[s] for s in syms])
        cmap = dict(zip(syms, codes))
        print(f"step {i}: counts {live} -> lengths {{{', '.join(f'{s}:{depth[s]}' for s in syms)}}}; "
              f"{ch!r} has length {depth[ch]} (e.g. {cmap[ch]})")
        out.append(depth[ch])
        counts[ch] -= 1
    print(f"\ntotal bits (without prelude) = {sum(out)}. The prelude is the exact frequencies.")
    print("The codewords shown are canonical; the slides may label 0/1 differently.")

# ---------------------------------------------------------------- lecture 7: arithmetic coding

def intervals(dist):
    lo = Fraction(0)
    out = {}
    for s, p in dist:
        out[s] = (lo, lo + p)
        lo += p
    return out


def shortest_binary_in(low, high):
    """Shortest binary fraction r with low <= r < high."""
    k = 0
    while True:
        k += 1
        v = math.ceil(low * 2 ** k)
        if Fraction(v, 2 ** k) < high:
            return to_bin(v, k), k


def cmd_arith(a):
    dist = parse_dist(a.dist)
    iv = intervals(dist)
    print(table([[s, show(p), show(iv[s][0]), show(iv[s][1])] for s, p in dist],
                ["s", "p", "low_bound", "high_bound"]))
    print()
    if a.encode is not None:
        low, high = Fraction(0), Fraction(1)
        rows = [["-", show(low), show(high), show(high - low)]]
        for ch in a.encode:
            rng = high - low
            high = low + iv[ch][1] * rng
            low = low + iv[ch][0] * rng
            rows.append([ch, show(low, 10), show(high, 10), show(high - low, 10)])
        print(table(rows, ["symbol", "low", "high", "range"]))
        r = high - low
        print(f"\nfinal interval [{show(low,10)}, {show(high,10)}), size = product of p = {show(r,10)}")
        print(f"-log2(size) = {-log2(r):.3f} -> lower bound about {math.ceil(-log2(r))} bits")
        b, k = shortest_binary_in(low, high)
        print(f"shortest binary fraction in the interval: 0.{b}  ({k} bits)")
    if a.decode is not None:
        v = frac(a.decode)
        n = a.length
        rows, outs = [], []
        while True:
            hit = next((s for s, (l, h) in iv.items() if l <= v < h), None)
            if hit is None:
                print("value outside [0,1)")
                return
            l, h = iv[hit]
            rows.append([show(v, 10), hit, f"[{show(l)}, {show(h)})", show((v - l) / (h - l), 10)])
            outs.append(hit)
            v = (v - l) / (h - l)
            if a.eof and hit == a.eof:
                break
            if n and len(outs) >= n:
                break
            if not a.eof and not n and len(outs) >= 50:
                print("(stopped after 50: give --eof SYMBOL or --length N)")
                break
        print(table(rows, ["value", "symbol", "interval", "next=(value-low)/p"]))
        print("\ndecoded:", "".join(outs))


def cmd_aarith(a):
    sigma = list(a.alphabet)
    N = {s: 0 for s in sigma}
    low, high = Fraction(0), Fraction(1)
    rows = []
    for ch in a.text:
        tot = len(sigma) + sum(N.values())
        probs = [(s, Fraction(N[s] + 1, tot)) for s in sigma]
        iv = intervals(probs)
        rng = high - low
        high = low + iv[ch][1] * rng
        low = low + iv[ch][0] * rng
        rows.append([ch, ", ".join(f"p({s})={show(p)}" for s, p in probs), show(low, 8), show(high, 8),
                     show(high - low, 8)])
        N[ch] += 1
    print(table(rows, ["symbol", "probabilities used (N(x)+1)/(|S|+sum N)", "low", "high", "range"]))
    r = high - low
    print(f"\nfinal interval size = {show(r, 10)};  -log2 = {-log2(r):.3f} bits (lower bound)")

# ---------------------------------------------------------------- lecture 8: LZ77 / LZSS

def longest_match(s, p, window, maxlen, allow_self=True):
    best_len, best_off = 0, 0
    start = max(0, p - window) if window else 0
    for m in range(p - 1, start - 1, -1):          # nearest first: ties -> smallest offset
        l = 0
        while p + l < len(s) and (maxlen is None or l < maxlen) and s[m + l] == s[p + l] and \
                (allow_self or m + l < p):
            l += 1
        if l > best_len:
            best_len, best_off = l, p - m
    return best_off, best_len


def cmd_lz77(a):
    s = a.text
    p, toks = 0, []
    while p < len(s):
        off, l = longest_match(s, p, a.window, None if a.lookahead is None else a.lookahead - 1)
        if p + l >= len(s):            # need a next char: shorten the match by one
            l = len(s) - p - 1
            if l <= 0:
                off, l = 0, 0
        c = s[p + l]
        toks.append((off if l else 0, l, c))
        note = "  (self reference)" if l > off and l else ""
        print(f"p={p:<3} match {s[p:p+l]!r:<14} -> ({off if l else 0},{l},{c!r}){note}")
        p += l + 1
    print("\n" + "".join(f"({o},{l},{c!r})" for o, l, c in toks))
    if a.window and a.lookahead:
        bits = bits_for(a.window) + bits_for(a.lookahead) + 8
        print(f"token size = log2 window + log2 lookahead + 8 = {bits} bits; total {bits*len(toks)} bits")


def cmd_lzss(a):
    s = a.text
    p, out = 0, []
    while p < len(s):
        off, l = longest_match(s, p, a.window, a.lookahead)
        if l >= a.min:
            out.append(f"({off},{l})")
            print(f"p={p:<3} match {s[p:p+l]!r} -> flag 1 + ({off},{l})")
            p += l
        else:
            out.append(s[p])
            print(f"p={p:<3} literal {s[p]!r} -> flag 0 + char")
            p += 1
    print("\n" + "".join(out))
    if a.window and a.lookahead:
        print(f"matched token = 1 + {bits_for(a.window)} + {bits_for(a.lookahead)} bits, "
              f"literal = 1 + 8 bits")

# ---------------------------------------------------------------- lecture 9: LZ78 / LZW

def cmd_lz78(a):
    s = a.text
    D = {"": 0}
    rows, i, total = [], 0, 0
    sym_bits = bits_for(len(set(a.alphabet))) if a.alphabet else 8
    while i < len(s):
        j = i
        while j < len(s) and s[i:j + 1] in D:
            j += 1
        phrase = s[i:j + 1]
        k = D[s[i:j]]
        idx = len(D)
        ib = bits_for(idx)                 # indices 0..idx-1 are possible
        last_incomplete = j >= len(s)
        if last_incomplete:                # text ended inside a known phrase
            phrase = s[i:j]
            k = D[phrase]
            rows.append([idx, phrase, f"({k}, -)", f"{to_bin(k, ib)}", ib])
            total += ib
            break
        D[phrase] = idx
        c = s[j]
        cb = to_bin(a.alphabet.index(c), sym_bits) if a.alphabet else format(ord(c), "08b")
        rows.append([idx, phrase, f"({k},{c})", f"{to_bin(k, ib)} {cb}", f"{ib}+{sym_bits}"])
        total += ib + sym_bits
        i = j + 1
    print(table(rows, ["i", "phrase", "(index,symbol)", "bits", "#bits"]))
    print(f"\ntotal = {total} bits. The index of phrase i takes ceil(log2 i) bits (i choices: 0..i-1).")


def cmd_lzw(a):
    sigma = list(a.alphabet)
    D = {c: i for i, c in enumerate(sigma)}
    if a.decode is None:
        s = a.text
        w, out, rows = s[0], [], []
        for k in s[1:]:
            if w + k in D:
                w += k
            else:
                out.append(D[w])
                D[w + k] = len(D)
                rows.append([w, D[w], w + k, D[w + k]])
                w = k
        out.append(D[w])
        rows.append([w, D[w], "(EOF)", ""])
        print(table(rows, ["w", "output", "new phrase", "code"]))
        print("\noutput:", ",".join(map(str, out)))
    else:
        codes = [int(x) for x in a.decode.split(",")]
        inv = {i: c for c, i in D.items()}
        old = codes[0]
        out = [inv[old]]
        rows = [[old, inv[old], "", ""]]
        for new in codes[1:]:
            if new not in inv:
                S = inv[old] + inv[old][0]
                note = "(not in table yet: OLD + first char of OLD)"
            else:
                S = inv[new]
                note = ""
            out.append(S)
            inv[len(inv)] = inv[old] + S[0]
            rows.append([new, S + " " + note, inv[len(inv) - 1], len(inv) - 1])
            old = new
        print(table(rows, ["code", "output", "added", "index"]))
        print("\ndecoded:", "".join(out))
    n = len(D) if a.decode is None else len(inv)
    print(f"dictionary size at the end: {n}. With fixed-width codes: ceil(log2 size) bits per code; "
          "a growing width (bits_for(current size)) is the more efficient representation.")

# ---------------------------------------------------------------- lecture 10: RLE, BWT, MTF

def cmd_rle(a):
    bits = a.bits.replace(" ", "")
    k = a.k
    M = 2 ** k - 1
    out, count, prev = [], 0, "0"
    for cur in bits:
        if cur == prev and count < M:
            count += 1
        else:
            out.append(count)
            if count == M and prev != cur:     # a run of exactly 2^k-1 that ends: add a 0 count
                out.append(0)
            count = 1
            prev = cur
    out.append(count)
    print("counts:", " ".join(map(str, out)))
    print("bits  :", " ".join(to_bin(c, k) for c in out))
    print(f"(k={k}: escape value {M} means 'run continues'; a run of exactly {M} is followed by 0)")


def cmd_bwt(a):
    if a.inverse is None:
        T = a.text
        rot = sorted(T[i:] + T[:i] for i in range(len(T)))
        for i, r in enumerate(rot):
            print(f"{i:>3}  {r[0]} {r[1:-1]} {r[-1]}" + ("   <- original" if r == T else ""))
        L = "".join(r[-1] for r in rot)
        print(f"\nBWT = ({L}, {rot.index(T)})  (index counted from 0; from 1 it is {rot.index(T)+1})")
    else:
        L = a.inverse
        idx = a.index
        F = sorted(L)
        # stable mapping F[i] -> position in L of the same occurrence
        occ = {}
        posL = {}
        for j, c in enumerate(L):
            posL.setdefault(c, []).append(j)
        S = []
        for i, c in enumerate(F):
            k = occ.get(c, 0)
            S.append(posL[c][k])
            occ[c] = k + 1
        print(table([[i, F[i], L[i], S[i]] for i in range(len(L))], ["i", "F", "L", "S[i]"]))
        T, I = [], idx
        for _ in range(len(L)):
            T.append(F[I])
            I = S[I]
        print(f"\nT[i] = F[I]; I = S[I], starting from I = {idx}:  T = {''.join(T)}")


def cmd_mtf(a):
    lst = list(a.alphabet)
    if a.decode is None:
        out = []
        for ch in a.text:
            i = lst.index(ch)
            print(f"{ch!r}: list {''.join(lst)} -> {i}")
            out.append(i)
            lst.insert(0, lst.pop(i))
        print("\nMTF =", ",".join(map(str, out)))
    else:
        out = []
        for i in [int(x) for x in a.decode.split(",")]:
            ch = lst[i]
            print(f"{i}: list {''.join(lst)} -> {ch!r}")
            out.append(ch)
            lst.insert(0, lst.pop(i))
        print("\ndecoded =", "".join(out))

# ---------------------------------------------------------------- lecture 11: PPM

def cmd_ppm(a):
    s = a.text
    K = a.k
    sigma = list(a.alphabet) if a.alphabet else sorted(set(s))
    eof_in = a.eof
    counts: dict[str, dict[str, int]] = {}      # context -> {symbol: count}
    total_bits = 0.0
    for i, ch in enumerate(s):
        steps = []
        excluded = set()
        coded = False
        for k in range(K, -1, -1):
            ctx = s[i - k:i] if k <= i else None
            tab = counts.get(ctx) if ctx is not None else None
            if ctx is None:
                steps.append((f"$ (order {k}, no context yet)", Fraction(1)))
                continue
            if not tab:
                steps.append((f"$ (order {k}, context {ctx!r} unseen)", Fraction(1)))
                continue
            cand = {x: c for x, c in tab.items() if not (a.exclusion and x in excluded)}
            esc = len(tab)                     # PPMC: number of distinct symbols seen
            tot = sum(cand.values()) + esc
            if ch in cand:
                steps.append((f"{ch!r} (order {k}, ctx {ctx!r})", Fraction(cand[ch], tot)))
                coded = True
                break
            steps.append((f"$ (order {k}, ctx {ctx!r})", Fraction(esc, tot)))
            excluded |= set(tab)
        if not coded:
            pool = [x for x in sigma if not (a.exclusion and x in excluded)]
            n = len(pool) + (1 if eof_in else 0)
            steps.append((f"{ch!r} (order -1, uniform over {n})", Fraction(1, n)))
        bits = sum(-log2(p) for _, p in steps)
        total_bits += bits
        print(f"{i:>2} {ch!r}: " + ", ".join(f"{d} p={show(p)}" for d, p in steps) + f"   [{bits:.3f} bits]")
        for k in range(0, min(K, i) + 1):
            ctx = s[i - k:i]
            counts.setdefault(ctx, {})
            counts[ctx][ch] = counts[ctx].get(ch, 0) + 1
    print(f"\ntotal = {total_bits:.3f} bits (ideal arithmetic coding)")
    print("\nfinal tables (PPMC: $ count = number of distinct symbols in the context):")
    for k in range(K + 1):
        print(f"  order {k}:")
        for ctx in sorted(c for c in counts if len(c) == k):
            tab = counts[ctx]
            print(f"    {ctx!r:>6}: " + ", ".join(f"{x}={c}" for x, c in tab.items()) + f", $={len(tab)}")

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    p = sp.add_parser("entropy", help="H(P), I(s); with --codes also E(C,P) and K(C)")
    p.add_argument("dist", help="'a:0.67,b:0.11,...' or a text (self-probabilities)")
    p.add_argument("--codes", help="codewords in the same order, e.g. 0,100,101")
    p.set_defaults(f=cmd_entropy)

    p = sp.add_parser("kraft", help="K(C) for lengths, e.g. 2,2,2,3,3")
    p.add_argument("lengths")
    p.set_defaults(f=cmd_kraft)

    p = sp.add_parser("ud", help="UD test, e.g. 0,01,11")
    p.add_argument("codes")
    p.set_defaults(f=cmd_ud)

    p = sp.add_parser("int", help="integer codes for x, e.g. 1,2,9,17")
    p.add_argument("values")
    p.add_argument("--b", type=int, help="Golomb bucket size")
    p.add_argument("--k", type=int, help="Rice parameter (b=2^k)")
    p.add_argument("--n", type=int, help="also print the minimal binary code for n symbols")
    p.set_defaults(f=cmd_int)

    p = sp.add_parser("shannon", help="Shannon code lengths")
    p.add_argument("dist")
    p.set_defaults(f=cmd_shannon)

    p = sp.add_parser("sf", help="Shannon-Fano")
    p.add_argument("dist")
    p.add_argument("--first", default="0", choices=["0", "1"], help="bit of the first (higher) group")
    p.set_defaults(f=cmd_sf)

    p = sp.add_parser("huffman", help="Huffman")
    p.add_argument("dist")
    p.add_argument("--canonical", action="store_true")
    p.set_defaults(f=cmd_huffman)

    p = sp.add_parser("canonical", help="canonical Huffman from lengths")
    p.add_argument("lengths", help="e.g. 2,5,5,3,2,5,5,2")
    p.add_argument("--symbols", help="e.g. a,b,c,d,e,f,g,h")
    p.set_defaults(f=cmd_canonical)

    p = sp.add_parser("dhuff", help="dynamic Huffman (FGK)")
    p.add_argument("text")
    p.add_argument("--alphabet", help="fixed-length raw codes over this ordered alphabet (default ASCII)")
    p.add_argument("--orient", choices=["slides", "standard"],
                   help="default: slides for fgk, standard for vitter (as drawn in the lecture)")
    p.add_argument("--algo", default="fgk", choices=["fgk", "vitter"],
                   help="fgk = update of DC06 p.9 (pp.7-10, exam 2026); vitter = algorithm Lambda (BANANAS, pp.15-28)")
    p.set_defaults(f=cmd_dhuff)

    p = sp.add_parser("fwd", help="forward-looking Huffman")
    p.add_argument("text")
    p.set_defaults(f=cmd_fwd)

    p = sp.add_parser("arith", help="static arithmetic coding")
    p.add_argument("dist", help="ordered: '$:0.2,a:0.4,b:0.1,c:0.3'")
    p.add_argument("--encode", metavar="TEXT")
    p.add_argument("--decode", metavar="VALUE")
    p.add_argument("--eof", help="stop decoding at this symbol")
    p.add_argument("--length", type=int, help="stop decoding after N symbols")
    p.set_defaults(f=cmd_arith)

    p = sp.add_parser("aarith", help="adaptive arithmetic coding")
    p.add_argument("alphabet", help="ordered alphabet, e.g. abc or '$abc'")
    p.add_argument("text")
    p.set_defaults(f=cmd_aarith)

    p = sp.add_parser("lz77", help="LZ77")
    p.add_argument("text")
    p.add_argument("--window", type=int)
    p.add_argument("--lookahead", type=int)
    p.set_defaults(f=cmd_lz77)

    p = sp.add_parser("lzss", help="LZSS")
    p.add_argument("text")
    p.add_argument("--window", type=int)
    p.add_argument("--lookahead", type=int)
    p.add_argument("--min", type=int, default=3, help="shortest match worth a pointer (slides: 3)")
    p.set_defaults(f=cmd_lzss)

    p = sp.add_parser("lz78", help="LZ78")
    p.add_argument("text")
    p.add_argument("--alphabet", help="ordered alphabet: symbol i coded in ceil(log2 |S|) bits")
    p.set_defaults(f=cmd_lz78)

    p = sp.add_parser("lzw", help="LZW encode (TEXT) or decode (--decode 0,1,3)")
    p.add_argument("alphabet", help="initial dictionary in order, e.g. ab or _abow")
    p.add_argument("text", nargs="?")
    p.add_argument("--decode")
    p.set_defaults(f=cmd_lzw)

    p = sp.add_parser("rle", help="binary run-length")
    p.add_argument("bits")
    p.add_argument("--k", type=int, default=3)
    p.set_defaults(f=cmd_rle)

    p = sp.add_parser("bwt", help="BWT (TEXT) or inverse (--inverse L --index i)")
    p.add_argument("text", nargs="?")
    p.add_argument("--inverse")
    p.add_argument("--index", type=int, default=0, help="row of the original, counted from 0")
    p.set_defaults(f=cmd_bwt)

    p = sp.add_parser("mtf", help="move-to-front")
    p.add_argument("alphabet", help="initial list in order")
    p.add_argument("text", nargs="?")
    p.add_argument("--decode")
    p.set_defaults(f=cmd_mtf)

    p = sp.add_parser("ppm", help="PPMC trace")
    p.add_argument("text")
    p.add_argument("--k", type=int, default=2, help="kmax")
    p.add_argument("--alphabet", help="alphabet for order -1 (default: symbols of the text)")
    p.add_argument("--eof", action="store_true", help="order -1 also reserves a slot for EOF")
    p.add_argument("--exclusion", action="store_true")
    p.set_defaults(f=cmd_ppm)

    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
