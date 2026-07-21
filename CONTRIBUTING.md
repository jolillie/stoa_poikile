# Contributing

Contributions are welcome when they preserve the project's evidence and privacy
contract.

## Source and quote requirements

- Add only public-domain or openly licensed editions with a durable source URL,
  translator/editor, edition date, rights basis, and archived license text.
- Pin repository content to a commit. For dynamic exports, record the retrieval
  snapshot and checksum.
- Do not replace historical wording with a generated modernization.
- Add a quote only when its `canonical_quote` is an exact substring of the
  normalized declared source.
- Mark indirect evidence `reported`, name the reporting author or textual
  tradition, and retain disputed attribution in `note`.
- Keep a project rendering separate and labeled when no reusable English
  translation exists.
- Do not sanitize historical material. Add factual context where it changes the
  interpretation or exposes a conflict with current knowledge or values.

## Development workflow

```sh
python3 -m stoa build
python3 -m stoa validate
python3 -m unittest discover -s tests
```

When changing a skill, also run Codex's `quick_validate.py` from the installed
`skill-creator` skill. When changing raw sources, follow the reviewed refresh
process in `docs/corpus.md` and inspect every checksum change.

New advisors must add a read-only `.codex/agents/<id>.toml`, retrieval coverage,
at least three curated source anchors, and an explicit direct/reported evidence
model. New user practices should reuse the existing advisor contract rather
than duplicate source logic.

Never include personal check-ins, conversation history, credentials, or private
environment details in an issue, fixture, corpus file, or example.
