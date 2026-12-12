---
name: drill
description: Hand-computation drill for the data compression course. Generates a fresh exam-style input for one algorithm (dynamic Huffman, arithmetic, LZ77/LZSS/LZ78/LZW, BWT/MTF, canonical Huffman, PPM, integer codes...), the student solves it by hand in the session file, then Claude checks every step against tools/dc.py and points at the first wrong step. Usage /drill <algorithm or lecture> [timed]
argument-hint: "<אלגוריתם או מספר הרצאה> [timed]"
---

# /drill: תרגול חישוב ביד

Arguments: **$ARGUMENTS**. If empty, pick the computational topic with the lowest level in `progress/progress.md`, preferring 🔥 topics.
Follow the teaching rules in `CLAUDE.md`. Hebrew, with LaTeX math; bit strings, tables and trees go in code blocks.

## Why this exists
The exam is mostly "run this algorithm by hand on a small input and explain". Errors are usually one wrong step that ruins everything after it.
The goal is accuracy first, then speed (about 35 minutes per exam question, so a single sub-item should take 5–15 minutes).

## Preparation (silently)
1. Read `progress/mistakes.md` for this algorithm, and `study/exam-patterns.md` for how the exam phrases it.
2. Build a **new** input in the exam style: short (5–12 symbols), small alphabet, and chosen so it exercises the tricky case:
   - dynamic Huffman: a repeated symbol that forces a swap; sometimes start from a given tree, as in exam 2026.
   - LZW decode: a code that is not yet in the table (the cScSc case).
   - LZ77: a self reference. LZ78: a final phrase that is already in the dictionary.
   - arithmetic: an EOF symbol `$`; adaptive: counts that change the order of intervals.
   - binary RLE: a run of exactly $2^k-1$, and a run longer than that.
   - BWT inverse: repeated letters, so the F→L order lemma matters. MTF: a symbol that was just used (index 0).
   - PPM: a symbol that needs two escapes; with and without exclusion.
   Never reuse an input from the slides, assignments, exams or `exercises.md`.
3. Run `python -P tools/dc.py ...` on it and keep the full step-by-step output for yourself. **Never show it before the student answers.**
   If dc.py does not cover the variant, solve it carefully yourself and write "לא נבדק בכלי" in your notes.

## Running
- Write the question to `study/sessions/הרצאה-N/YYYY-MM-DD-drill-<algorithm>.md`, worded like the exam ("הראה/י את כל השלבים", "הסבר/י"), with "✏️ התשובה שלי" under it.
  State the conventions that matter (interval order, NYT side, index from 0 or 1, raw code of a new symbol) exactly as the exam would.
- If `timed` was given, write the start time (`date +%H:%M`) in the file and tell the student the time budget.
- Wait. When the student says "עניתי" (file or photo), transcribe a photo first, then compare **step by step** with the dc.py output:
  - All correct: say so, ask **one** "why" question about the step most likely to go wrong (for example "why is the internal node swapped before it is incremented?").
  - Wrong: name the **first** step that differs (table row, tree node, bit), say what is wrong in it, and give hint 1. Do not reveal the rest.
    Second attempt still wrong: hint 2. After two real attempts, show the correct steps from that point on (you may paste the dc.py trace).
  - Differences only in tie-breaking or a consistent 0/1 swap are **correct**. Say so explicitly.
- Log every real misconception in `progress/mistakes.md`.
- Offer a second drill on the same algorithm with a new input if there was a mistake. Two clean runs in a row is the target.

## Wrap-up
- Summary in the session file: inputs, result per drill (✅ first try / ✅ after hint / ❌), time taken if timed, misconceptions.
- Update `progress/progress.md` for the topic, by the rules in `/quiz` (date from `date +%F`). For level 4 or above the drill must be both correct and within the time budget.
