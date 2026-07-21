# Architecture

V1 is a static repository with two planes: historical evidence and Codex
orchestration. It deliberately has no service, database, embedding model, or
separate API credential.

## Components

```mermaid
flowchart TB
    subgraph Codex["Codex orchestration"]
        Skills["Four project skills"]
        Advisors["Six read-only advisors"]
        Steward["Neutral Stoa steward"]
        Skills --> Advisors
        Skills --> Steward
    end

    subgraph Evidence["Versioned evidence"]
        Raw["corpus/raw: pinned upstream bytes"]
        Manifest["sources.json + SHA-256"]
        Passages["normalized JSONL passages"]
        Quotes["curated exact quote index"]
        Raw --> Passages
        Manifest --> Raw
        Passages --> Quotes
    end

    CLI["Dependency-free Python retrieval + validation"]
    Advisors --> CLI
    Steward --> CLI
    CLI --> Passages
    CLI --> Quotes
```

`.codex/agents/*.toml` defines the selectable advisor roles. All are read-only.
The four `.agents/skills/*/SKILL.md` files describe the user-facing workflows.
`AGENTS.md` binds the project-wide grounding, routing, privacy, and safety rules.

The Python layer handles only deterministic local data work:

- `scripts/acquire_corpus.py`: reviewed acquisition of pinned upstream bytes;
- `python3 -m stoa build`: raw-source normalization;
- `python3 -m stoa quotes`: exact curated quote retrieval;
- `python3 -m stoa search`: broader lexical passage retrieval;
- `python3 -m stoa validate`: integrity and configuration checks.

The language model performs the modern application, but it cannot silently
replace the retrieved historical wording under the advisor contract.

## Council topology

The parent Codex agent launches a relevant triad directly and independently.
It uses all six only on explicit request. The neutral steward receives completed
responses and synthesizes agreement, differences, and the central challenge.
Advisors do not spawn one another, so the design works with the standard
one-level subagent depth and can batch when concurrency is limited.

## Future application boundary

A web or local application can wrap the same corpus and contracts:

- expose retrieval through an API;
- add links into source pages;
- schedule morning or evening invocations;
- maintain a private user-owned journal;
- build an embedding or vector index as a disposable derivative.

The raw archive, manifests, exact quote index, and attribution rules remain the
source of truth. A vector database must never become the only copy of source or
personal data. Public corpus data and private reflections should use separate
stores, backup policies, and deletion controls.
