# Stoa Poikile

A source-grounded Stoic advisory toolkit for Codex Desktop and CLI.

Stoa Poikile provides six read-only advisor agents—Zeno, Chrysippus, Musonius
Rufus, Seneca, Epictetus, and Marcus Aurelius—and four daily practices. Their
responses begin with retrieved primary or ancient reported text, preserve the
source trail, and then apply the historical idea to a modern question.

This is a philosophical reflection and education project. It is not therapy,
medical or legal advice, crisis support, or an attempt to impersonate historical
people.

## Quick start

Requirements: Git, Python 3.11 or newer, and Codex Desktop or CLI. There is no
database, package install, external model API, or corpus download required.

```sh
git clone https://github.com/jolillie/stoa_poikile.git
cd stoa_poikile
python3 scripts/setup.py
```

Open the cloned folder in Codex. Project agents under `.codex/agents/` and
skills under `.agents/skills/` are discovered from the repository.

Try:

```text
Use $morning-stoa to help me prepare for a difficult planning meeting.

Use $consult-stoic with Epictetus. I am waiting on a decision I cannot force.

Use $evening-review. I avoided a conversation I said mattered to me.

Use $convene-council on whether ambition is pulling me away from my duties.
```

The council chooses three relevant advisors by default. Ask for the “full
council” to use all six.

## What makes the answers grounded

The response path is deliberately constrained:

```mermaid
flowchart LR
    Q["Your question"] --> S["Invoked skill"]
    S --> A["Read-only advisor agent"]
    A --> R["Local quote and passage retrieval"]
    R --> C["Pinned corpus with provenance"]
    C --> A
    A --> O["Quote + source + modern application + challenge"]
```

- Historical quotation marks may contain only an exact `canonical_quote`
  returned by the local corpus tool.
- Zeno, Chrysippus, Musonius Rufus, and Epictetus are identified through the
  ancient writers who report or preserve their words.
- A generated modern rendering is labeled and kept outside quotation marks.
- If no relevant verified quote exists, the advisor says so and uses
  source-backed doctrine instead.
- Ancient theology, physics, logic, social assumptions, and uncomfortable
  context are explained rather than silently removed.

The binding behavior is in [the advisor contract](docs/advisor-contract.md).

## Advisors and practices

| Advisor | Primary emphasis |
| --- | --- |
| Zeno | foundations, virtue, nature, community, restraint |
| Chrysippus | logic, judgments, emotion, causality, consistency |
| Musonius Rufus | training, simplicity, equality, endurance, conduct |
| Seneca | time, fear, wealth, friendship, mortality |
| Epictetus | agency, impressions, assent, roles, desire |
| Marcus Aurelius | duty, cooperation, attention, self-government |

The four manually invoked skills are `$morning-stoa`, `$evening-review`,
`$consult-stoic`, and `$convene-council`. Scheduling is intentionally outside
v1; once a user's practice is stable, Codex automations or an application can
invoke the same workflows.

## Local corpus tools

Everything below runs offline after cloning:

```sh
# Exact curated quotations
python3 -m stoa quotes --philosopher seneca --query "fear of what may happen"

# Broader normalized source passages
python3 -m stoa search --philosopher epictetus --query "reputation and agency"

# Rebuild normalized passages from the committed raw archive
python3 -m stoa build

# Verify sources, checksums, quotes, agents, and skills
python3 -m stoa validate
python3 -m unittest discover -s tests
```

See [corpus documentation](docs/corpus.md) for sources, rights, provenance, and
the reviewed refresh process.

## Privacy

This public repository stores no check-ins, reflections, or conversation
history. Codex memory may provide conversational continuity on a user's own
installation, but it is not guaranteed archival storage. A future application
can add a private journal or vector index without changing the public corpus.
See [privacy and persistence](docs/privacy.md).

## Project status

V1 is Codex-native and local-first. The corpus, retrieval CLI, agents, and four
skills are functional. Known limits include a deliberately small curated quote
index and no provenance-safe reusable English Musonius translation; Musonius is
therefore quoted in Greek with clearly labeled project renderings.

Architecture and future app boundaries are documented in
[docs/architecture.md](docs/architecture.md). Contributions are welcome under
[CONTRIBUTING.md](CONTRIBUTING.md).

## Licensing

Project code and original documentation are Apache-2.0. Corpus artifacts are
not relicensed: each retains its own public-domain or open-license terms. Read
[CORPUS_RIGHTS.md](CORPUS_RIGHTS.md) and `corpus/sources.json` before
redistributing corpus data.

Codex project-agent and project-skill conventions follow the current official
[subagent](https://learn.chatgpt.com/docs/agent-configuration/subagents.md) and
[skill](https://learn.chatgpt.com/docs/build-skills.md) documentation.
