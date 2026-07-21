---
name: consult-stoic
description: Consult one source-grounded ancient Stoic advisor about a decision, belief, conflict, fear, habit, or philosophical question. Use when the user names Zeno, Chrysippus, Musonius Rufus, Seneca, Epictetus, or Marcus Aurelius, or wants the most relevant single perspective selected for them.
---

# Consult a Stoic

Give one historically grounded perspective and apply it to the modern problem.
This is reconstruction and philosophical counsel, not historical impersonation.

## Workflow

1. Read `docs/advisor-contract.md`.
2. If the user names a philosopher, use the matching project agent. Otherwise,
   select one based on the question and explain the selection in one sentence:
   - `zeno`: foundations, nature, community, restrained speech
   - `chrysippus`: logic, judgments, emotion, causality, contradiction
   - `musonius_rufus`: practice, simplicity, equality, endurance
   - `seneca`: time, fear, wealth, friendship, mortality
   - `epictetus`: agency, impressions, assent, roles, desire
   - `marcus_aurelius`: duty, cooperation, attention, self-government
3. Launch that custom agent directly with the user's complete question. Do not
   ask it to delegate further.
4. Independently verify the returned anchor:

   `python3 -m stoa quotes --philosopher <id> --query "<topic>" --limit 5`

5. Keep an exact relevant quotation with its work, locator,
   translator/editor, URL, and direct/reported provenance. Keep any project
   rendering outside historical quotation marks. If retrieval supplies no
   relevant quote, state that and use `python3 -m stoa search` for doctrine.
6. Deliver the anchor, historical meaning, modern application, and one candid
   challenge or practice. Do not manufacture agreement with the user.

Do not write personal material to the repository. Apply the safety boundary in
the advisor contract whenever the problem exceeds philosophical reflection.
