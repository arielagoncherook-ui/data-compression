---
name: explain-back
description: Feynman-style check for the data compression course. The student explains an algorithm or concept in their own words; Claude hunts for gaps, imprecisions and hidden misconceptions and asks probing follow-up questions (why it works, what it saves, when it fails, complexity). Usage /explain-back <topic>
argument-hint: <נושא>
---

# /explain-back: הסבר במילים שלך

Topic: **$ARGUMENTS**. If empty, ask which topic and stop.
The exam is written and closed-book, so the student must **remember** each algorithm and **understand why it works** well enough to rebuild a forgotten step. Hebrew, with LaTeX math.

## Preparation (silently)
- Read the material: `study/*/summary.md` for the topic, or the slides in `lectures-text/` (PDF for trees and formulas).
- Build a "gold-standard checklist": the precise definitions; the algorithm's steps **in order** (encoder and decoder); the invariant or reason it works
  (sibling property, prefix property, the F/L lemma of BWT, why the LZW decoder can lag one step, why escapes need a probability);
  what it achieves (bounds such as $H\le L<H+1$, "within $n$ bits of static", $\lceil-\log_2 r\rceil$); when it is bad (a counterexample input); complexity; links to other topics.
- Read `progress/mistakes.md` for known misconceptions on this topic.

## Running
1. Ask, in the session file `study/sessions/הרצאה-N/YYYY-MM-DD-explain-back-<topic>.md`:
   "הסבירי לי את **<נושא>** במילים שלך, כאילו אני סטודנט שלא היה בהרצאה: מה הבעיה, איך האלגוריתם עובד (גם המקודד וגם המפענח), ולמה זה עובד." Then **wait.**
2. **Do not correct right away and do not explain the material.** Compare with the checklist and find gaps, imprecision ("בערך נכון" that is actually wrong), and hidden misconceptions.
3. Ask **follow-up questions, one at a time**:
   - "אמרת ש-X. מה בדיוק קורה כש...?" (the edge case),
   - "למה המפענח יכול לשחזר את זה בלי לקבל את הטבלה?",
   - "תני קלט שבו השיטה הזו גרועה. למה?",
   - "מה ההבדל בין X ל-Y?", "איך זה מתחבר ל-<נושא אחר>?",
   - "מה הסיבוכיות? מה צריך לשמור בזיכרון?"
   When an answer is wrong, give a hint, not the answer.
4. Continue for 4–8 follow-ups, or until "מספיק".

## Wrap-up
- **What was excellent**, with specific points.
- **Holes found**, as a list: what was missing or wrong, and the slide reference (DCNN, slide k).
- **An improved explanation**, short and precise, **built from the student's wording** with the gaps filled in.
- A row in `progress/mistakes.md` for each real misconception.
- Update `progress/progress.md` for the topic (rules of `/quiz`, date from `date +%F`).
