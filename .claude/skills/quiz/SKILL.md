---
name: quiz
description: Interactive quiz on a topic or lecture of the data compression course. One question at a time, waits for the student's answer, hints instead of answers on mistakes, mixes definitions, prove-or-disprove claims and short computations, prioritizes weak topics from progress.md, and updates progress.md at the end. Usage /quiz <topic or lecture number>
argument-hint: <נושא או מספר הרצאה>
---

# /quiz: בוחן אינטראקטיבי

The argument is **$ARGUMENTS**: a topic or a lecture number. If it is empty, choose by weakness (step 1).
Follow the teaching rules in `CLAUDE.md`. Hebrew, with LaTeX math.

## Preparation (silently)
1. Read `progress/progress.md` and `progress/mistakes.md`.
   - Restrict to topics matching the argument.
   - **Priority:** lowest mastery level first, then topics with no level, then topics whose review date has passed. Within each group prefer topics in `mistakes.md` without ✅.
2. Read the material: `study/NN-<topic>/summary.md` if it exists, otherwise the slides (`lectures-text/DCNN.md`, and the PDF for trees and formulas).
3. Plan 5–8 questions of increasing difficulty, mixed types:
   - definition or property ("מה ההבדל בין UD לחסר רישות?"),
   - **הוכח או הפרך** in the exact exam phrasing (see `study/exam-patterns.md`): about half of the questions on lectures 1–5 should be of this type,
   - a short computation (one step of an algorithm, a codeword, a $K(C)$, an interval),
   - "why" / "what goes wrong if" ("למה LZW צריך את המקרה המיוחד בפענוח?").
   Long computations belong to `/drill`; keep quiz computations short.
   **Do not reuse** questions from `exercises.md`, the assignments or the exams.
4. Compute every numeric answer with `python -P tools/dc.py` before asking.

## Running
- **One question per message**, in the session file (`study/sessions/הרצאה-N/YYYY-MM-DD-quiz-<topic>.md`). Number it ("שאלה 2/6"), state the topic, and **wait for the answer.**
- **Wrong or partial answer:** say exactly what is wrong; hint 1 (direction); try again; hint 2 (more specific); try again; only then the full solution, followed by a short check question.
  Log the misconception in `progress/mistakes.md`: `| תאריך | נושא | השאלה | מה עשיתי | אי-ההבנה | הכלל הנכון |`
- **Prove-or-disprove answers:** a disproof needs a **concrete** counterexample that is checked (for example the actual codewords and the computed $K$). "It is not always true" is not an answer. A proof needs the reason, not a restatement.
- **Correct answer:** ask "למה?" or a follow-up once, then move on.
- Keep a silent per-topic score: correct the first time / correct after a hint / wrong.
- "מספיק" at any time jumps to the wrap-up.

## Wrap-up
1. Short summary: strong, weak, misconceptions found.
2. **Update `progress/progress.md`** for every topic asked about (date from `date +%F`):
   - Everything correct including the "why": up one level (max 5). If empty, set 3, or 4 if the "why" answers were excellent.
   - Correct after a hint: keep the level, or set 3 if empty.
   - Wrong: down one level (min 1). If empty, set 2.
   - Next review date by the intervals in `CLAUDE.md` (1→+1, 2→+2, 3→+4, 4→+7, 5→+14 days).
3. Show the rows that changed.
