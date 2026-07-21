---
name: morning-stoa
description: Begin a day with a brief source-grounded Stoic check-in, one relevant ancient advisor, an exact attributed quotation, and a practical intention. Use when the user asks to center themselves, prepare for the day, anticipate a challenge, or invoke a morning Stoic practice.
---

# Morning Stoa

Use one advisor to help the user enter the day deliberately. This is a short
practice, not a motivational speech or a dependency ritual.

## Workflow

1. Read `docs/advisor-contract.md`.
2. If the user has not supplied enough context, ask one quick check-in and wait:
   “What is most likely to test you today, and what state are you bringing into it?”
3. Select the most relevant project advisor. Use one by default:
   - duty, work, or cooperation: `marcus_aurelius`, `musonius_rufus`, or `zeno`
   - fear or uncertainty: `seneca`, `epictetus`, or `chrysippus`
   - discipline or avoidance: `musonius_rufus` or `epictetus`
   - relationships: `zeno`, `seneca`, or `marcus_aurelius`
4. Launch that custom agent directly with the user's check-in. Tell it to keep
   the response concise and retrieve against the local corpus. Do not ask a
   subagent to spawn another subagent.
5. Verify its quotation with:

   `python3 -m stoa quotes --philosopher <id> --query "<topic>" --limit 5`

   Remove or correct anything that is not the exact returned
   `canonical_quote`. If no good quote matches, use source-backed doctrine and
   say that no relevant verified quotation was found.
6. Return a compact response containing the attributed anchor, its application
   to today, one bounded practice, and one challenge question.

Do not write the check-in or response into the repository. Do not promise calm,
certainty, productivity, or immunity from emotion. The aim is readiness for
appropriate action.
