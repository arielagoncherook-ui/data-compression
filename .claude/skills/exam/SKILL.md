---
name: exam
description: Mock written exam for the data compression course in the style of the real one (Prof. Dana Shapira, 2026 format - 4 questions x 25 points, 150 minutes, closed book; question 1 is prove-or-disprove, the rest are hand computations). No feedback until the end, then grading per sub-item against tools/dc.py, an overall score and recommendations. Usage /exam [lectures, e.g. 1-7] [short]
argument-hint: "[הרצאות, למשל 1-7] [short]"
---

# /exam: מבחן מדומה

Arguments: **$ARGUMENTS**. The lecture range defaults to all lectures in the mapping table in `CLAUDE.md`.
`short` means 2 questions in 75 minutes instead of 4 in 150. Hebrew, with LaTeX math.

## Background
The real exam (2026 format): **150 minutes, no material at all except a simple calculator, 4 questions × 25 points.**
Question 1 is always "הוכח או הפרך באמצעות דוגמה נגדית" with 2–3 sub-items on codes; questions 2–4 are hand runs of algorithms with "הסבר".
Read `study/exam-patterns.md` and match topics, phrasing, sub-item structure and difficulty.

## Preparation (silently)
1. Read `CLAUDE.md`, `progress/progress.md`, `progress/mistakes.md`, `study/exam-patterns.md`.
2. Build the exam:
   - **Question 1:** 2–3 prove-or-disprove claims (UD / prefix-free / complete / Kraft / properties of Huffman, Fibonacci, Elias, Golomb codes). Mix true and false claims; do not make them all false.
   - **Questions 2–4:** three different lectures, each a hand computation with 2–4 sub-items in the exam style
     (start from a given state; "כיצד יקודד? כיצד יתעדכן? הסבירו"; "השלם/י את הטבלה"; "בייצוג הכי יעיל"; a deliberately missing detail with "הנח ש...").
     Favour the frequent topics (dynamic Huffman, arithmetic, LZ78/LZW, BWT+MTF) but include at least one topic that has not appeared in past exams yet.
   - Weight about 40% towards weak topics from `progress.md`. Do not tell the student which topics are weak.
   - **New inputs only.** Never copy a past exam, assignment or slide example.
3. Solve every computation with `python -P tools/dc.py` and write a rubric per sub-item (points, what earns partial credit). Do not show it.

## Running (no feedback!)
- Write the whole exam at once to `study/mock-exams/YYYY-MM-DD.md`, with the instructions header as in the real exam, the time budget, and "✏️ התשובה שלי" under each question.
- Write the start time (`date +%H:%M`). Say: "מבחן מדומה, <N> שאלות, <T> דקות, בלי חומר עזר. לא אגיד אם צדקת עד הסוף. כשמסיימים כותבים 'סיימתי'."
- The student answers in the file or in photos of the notebook (transcribe photos into the file first; ask about unreadable parts).
- During the exam: no hints and no checking. If asked, answer "בסוף". Only clarify the wording of a question, as a lecturer would.

## Grading (only after "סיימתי")
Record the end time. For each sub-item:
- **Score** by the rubric. For computations, compare step by step with dc.py; an early error that is carried through correctly loses points only once (as a fair grader would). Tie-breaks and consistent 0/1 swaps are not errors.
- **What was good**, and **what was missing or wrong**, at its exact location.
- **The misconception**, if any.
- **The model answer** (allowed now).

Then:
- **Final score** out of 100, time used, and readiness per topic: "מוכנה", "כמעט", "צריך עבודה".
- 3 concrete recommendations for what to do next (exact commands, for example `/drill LZW`).
- Update `progress/mistakes.md` (every real misconception) and `progress/progress.md` (level and review date for each topic tested, rules of `/quiz`; date from `date +%F`).
- Append the scores and recommendations to `study/mock-exams/YYYY-MM-DD.md`.
