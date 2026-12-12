"""Regression tests for dc.py: every expected value below comes from a lecture slide or an exam.

Run from the repo root:  python -P tools/test_dc.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DC = os.path.join(HERE, "dc.py")


def run(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-P", DC, *args], capture_output=True, text=True,
                       encoding="utf-8", env=env)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout


CASES = [
    # (source, args, substring expected in the output)
    ("DC01 p23: H = 1.65", ["entropy", "a:0.67,b:0.11,c:0.07,d:0.06,e:0.05,f:0.04"], "H(P) = -sum p log2 p = 1.6513"),
    ("DC01 p17: {0,01,11} is UD", ["ud", "0,01,11"], "IS UD"),
    ("DC01 p18: {0,01,10} is not UD", ["ud", "0,01,10"], "NOT UD"),
    ("DC01 p26: no prefix code with 5 words of length 2", ["kraft", "2,2,2,2,2"], "K > 1"),
    ("DC03 p8: Elias gamma(9) = 1110001", ["int", "9"], "1110001"),
    ("DC03 p10: Elias delta(9) = 11000001", ["int", "9"], "11000001"),
    ("DC03 p18: Golomb b=5, x=9 = 10 110", ["int", "9", "--b", "5"], "10 110"),
    ("DC03 p18: Rice k=2, x=9 = 110 00", ["int", "9", "--k", "2"], "110 00"),
    ("DC03 p5: minimal binary n=5", ["int", "1", "--n", "5"], "1:00, 2:01, 3:10, 4:110, 5:111"),
    ("DC03 p24: Fib1(19) = 1001011", ["int", "19"], "1001011"),
    ("DC03 p25: Fib1(17) = 1010011", ["int", "17"], "1010011"),
    ("DC03 p30: Fib2(9) = 1000001", ["int", "9"], "1000001"),
    ("DC04 p14: Shannon-Fano", ["sf", "a:0.67,b:0.11,c:0.07,d:0.06,e:0.05,f:0.04"], "f  0.04  1111"),
    ("DC05 p19: canonical firstcode", ["canonical", "2,5,5,3,2,5,5,2"], "firstcode[l]:  2  1  1  2  0"),
    ("DC05 p19: canonical code of b", ["canonical", "2,5,5,3,2,5,5,2", "--symbols", "a,b,c,d,e,f,g,h"], "b  5  00000"),
    ("DC06 p8: after ABC, D is sent with NYT = 011", ["dhuff", "ABCD"], "011 01000100"),
    ("DC06 p15-28: BANANAS backward (Vitter)", ["dhuff", "BANANAS", "--algo", "vitter"],
     "01000010 | 0 01000001 | 10 01001110 | 10 | 111 | 0 | 100 01010011"),
    ("DC07 p8: arithmetic encoding, final range", ["arith", "A:0.67,B:0.11,C:0.07,D:0.06,E:0.05,F:0.04",
                                                   "--encode", "ABAAAEAABA"], "-log2(size) = 14.735"),
    ("DC07 p15: decode BILL", ["arith", "B:0.25,I:0.25,L:0.5", "--decode", "0.109375", "--length", "4"], "decoded: BILL"),
    ("Exam 2021a Q2a / Assignment 4: decode 0.559326", ["arith", "$:0.2,a:0.4,b:0.1,c:0.3", "--decode", "0.559326",
                                                        "--eof", "$"], "decoded: acbb$"),
    ("DC07 p19: adaptive bccb, final [0.639, 0.65)", ["aarith", "abc", "bccb"], "(=1/90)"),
    ("DC08 p9: LZ77 walrus", ["lz77", "A_walrus_in_Spain_is_a_walrus_in_vain."],
     "(11,1,'i')(6,2,'i')(12,2,'a')(21,11,'v')(20,3,'.')"),
    ("DC08 p13: LZ77 self reference", ["lz77", "aaaaaaaaaa"], "(0,0,'a')(1,8,'a')"),
    ("DC08 p17: LZSS walrus", ["lzss", "A_walrus_in_Spain_is_a_walrus_in_vain"], "A_walrus_in_Spa(6,3)is_a(21,11)v(20,3)"),
    ("DC09 p7: LZ78 badadadabaab", ["lz78", "badadadabaab"], "(2,b)"),
    ("DC09 p11: LZW wabba", ["lzw", "_abow", "wabba_wabba_wabba_wabba_woo_woo"], "a_          9"),
    ("DC09 p13: LZW decode", ["lzw", "abc", "--decode", "0,1,3,2,4,7,0,9,10,0"], "decoded: ababcbababaaaaaaa"),
    ("DC10 p5: binary RLE k=3", ["rle", "011110011100000101011"], "counts: 1 4 2 3 5 1 1 1 1 2"),
    ("DC10 p4: a run of exactly 7 then a change", ["rle", "00000001"], "counts: 7 0 1"),
    ("DC10 p12: BWT mississippi", ["bwt", "mississippi"], "BWT = (pssmipissii, 4)"),
    ("DC10 p19: inverse BWT", ["bwt", "--inverse", "pssmipissii", "--index", "4"], "T = mississippi"),
    ("DC10 p23: MTF hello world", ["mtf", "dehlorw", "helloworld"], "MTF = 2,2,3,0,4,6,1,6,3,6"),
    ("DC11 p15: PPMC tables", ["ppm", "ACCBACCACBA", "--k", "2"], "'C': C=2, B=2, A=1, $=3"),
    ("DC11 p27-28: c after aabb, no exclusion: 4.585 bits", ["ppm", "aabbc", "--k", "1", "--alphabet", "abc", "--eof"],
     "[4.585 bits]"),
    ("DC11 p28: with exclusion: 3 bits", ["ppm", "aabbc", "--k", "1", "--alphabet", "abc", "--eof", "--exclusion"],
     "[3.000 bits]"),
]


def main():
    bad = 0
    for src, args, want in CASES:
        out = run(*args)
        ok = want in out
        bad += not ok
        print(("ok   " if ok else "FAIL ") + src)
    print(f"\n{len(CASES) - bad}/{len(CASES)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
