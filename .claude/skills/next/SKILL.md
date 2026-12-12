---
name: next
description: Recommends the single best thing for the student to study right now in the data compression course, based on progress.md (due reviews, weak topics, unlearned lectures, exam-frequent topics), mistakes.md and which study materials exist. Usage /next
---

# /next: מה הכי נכון ללמוד עכשיו?

Hebrew. Short and decisive: **one main recommendation**, not a menu. This command only reads; it changes no files.

## Data
1. Today's date: `date +%F`.
2. Read `progress/progress.md`, `progress/mistakes.md`, the mapping table in `CLAUDE.md`, and `study/exam-patterns.md`.
3. Check which study materials exist: Glob `study/*/summary.md` and `study/*/exercises.md`.
4. Look at the latest file in `study/plans/` and at `handoff.md`: an open step in today's plan wins over everything below, unless the student asks otherwise.

## Priority order (first that applies)
1. **A lecture that will be studied next has no summary:** recommend running the `summarizer` agent on it, then studying it with the method in `CLAUDE.md` (worked example, then a similar problem).
2. **Open misconceptions** in `mistakes.md`, especially recurring ones, or **overdue reviews**: `/review`.
3. **A 🔥 computational topic at level 1–2** (dynamic Huffman, arithmetic, LZ78/LZW, BWT/MTF, canonical Huffman): `/drill <topic>`.
4. **Any topic at level 1–2:** read the relevant part of `summary.md`, then `/quiz <topic>`.
5. **A topic never checked** from a lecture already studied: `/quiz <lecture>` (or `exercise-maker` first if there are no exercises).
6. **Level 3 topics:** `/drill <topic> timed` for computations, `/explain-back <topic>` for concepts.
7. **Everything at 4 or higher:** `/exam` (or `/exam short`), or solving a past exam from `דחיסת נתונים/` without looking, then `checker`.

## Output
- **עכשיו:** the exact command and topic.
- **למה:** 1–2 sentences from the data (level, date, mistake, exam frequency).
- **זמן משוער:** minutes.
- **אחרי זה:** 1–2 next steps.
- One overview line: topics due today, open misconceptions, average mastery, lectures not yet studied.
