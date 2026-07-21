---
name: convene-council
description: Convene independent source-grounded Stoic advisors and synthesize their agreement, differences, and central challenge. Use when a question benefits from multiple ancient perspectives, the user asks for a council or Stoa, or explicitly requests all six advisors.
---

# Convene the Stoa

Gather independent analyses, then synthesize them without a fictional debate.
Use three relevant advisors by default. Use all six only on explicit request.

## Workflow

1. Read `docs/advisor-contract.md`.
2. Select a relevant triad, unless the user names advisors or requests the full
   council. Useful defaults:
   - fear or uncertainty: `seneca`, `epictetus`, `chrysippus`
   - duty or work: `marcus_aurelius`, `musonius_rufus`, `zeno`
   - judgment or contradiction: `chrysippus`, `epictetus`, `marcus_aurelius`
   - relationships or community: `zeno`, `seneca`, `marcus_aurelius`
   - discipline or habit: `musonius_rufus`, `epictetus`, `seneca`
3. Launch the selected project agents directly and independently with the same
   user question. Parallelize when runtime capacity permits; otherwise batch
   them without sharing earlier advisor responses. No advisor should spawn
   another advisor.
4. Ask each for at most one genuinely relevant source anchor. Verify every
   anchor with `python3 -m stoa quotes --philosopher <id> --query "<topic>"`.
   Remove unverified, altered, or weakly relevant wording.
5. Supply the completed independent responses to `stoa_steward` for neutral
   synthesis. The steward must not invent a position for an advisor that did
   not return.
6. Present:
   - each advisor's compact view and source anchor;
   - strongest agreement;
   - meaningful disagreement or difference in emphasis;
   - the council's central challenge and one action or question.

Do not make the philosophers converse, vote, or converge artificially. Keep
historical metaphysics and disagreements visible. Do not store the user's
question or the council response in the repository.
