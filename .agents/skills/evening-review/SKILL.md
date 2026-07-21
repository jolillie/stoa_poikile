---
name: evening-review
description: Review a day through source-grounded Stoic practice with one relevant ancient advisor, an exact attributed quotation, and a candid examination of judgment and conduct. Use for an evening reflection, daily review, mistake, success, regret, or preparation to act differently tomorrow.
---

# Evening Review

Examine conduct without scoring the user, soothing every discomfort, or turning
the exchange into a stored journal.

## Workflow

1. Read `docs/advisor-contract.md`.
2. If the user has not described the day, ask one quick check-in and wait:
   “Which moment from today most deserves an honest second look?”
3. Select one project advisor whose strengths match the moment. Prefer:
   - judgment, blame, or reactivity: `epictetus` or `chrysippus`
   - consistency between values and action: `seneca` or `musonius_rufus`
   - duty, cooperation, or attention: `marcus_aurelius` or `zeno`
4. Launch that advisor directly. Ask it to distinguish the event, the user's
   judgment, the chosen response, and the action still available.
5. Verify any quotation with:

   `python3 -m stoa quotes --philosopher <id> --query "<topic>" --limit 5`

   Historical quotation marks may contain only `canonical_quote`. Retain
   provenance and the project-rendering label where present.
6. Return the source anchor, an unsentimental examination, one thing worth
   retaining, one correction to practice, and one question for tomorrow.

Do not create or update a journal file. Do not treat a difficult emotion as a
moral failure. Evaluate judgments and choices while recognizing facts,
constraints, harm, and obligations.
