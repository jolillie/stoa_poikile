# Corpus and provenance

The corpus is committed so a clone remains useful if an upstream site changes
or disappears. V1 includes 34 raw artifacts, their upstream URLs and revisions,
byte sizes, SHA-256 hashes, normalized passages, and a curated exact quote
index.

## Canonical v1 sources

| Advisor | Canonical English source | Original-language archive | Provenance |
| --- | --- | --- | --- |
| Zeno | Diogenes Laertius, Book VII, trans. C. D. Yonge | Perseus Greek Diogenes | reported by Diogenes Laertius |
| Chrysippus | Diogenes Laertius, Book VII, trans. C. D. Yonge | Perseus Greek Diogenes | reported fragments and doctrines |
| Musonius Rufus | none accepted for v1 | Hense 1905 Greek TEI | reported through pupils/excerptors |
| Seneca | *Moral Letters*, trans. Richard M. Gummere | Perseus Latin TEI | direct letters |
| Epictetus | *Discourses* and *Enchiridion*, trans. George Long | Perseus Greek TEI | reported/compiled by Arrian |
| Marcus Aurelius | *Meditations*, trans. George Long | Perseus Greek TEI | direct notebook text |

Standard Ebooks supplies the clean English XHTML for Marcus Aurelius,
Epictetus, and Diogenes Laertius. Wikisource WS Export supplies the complete
Gummere Seneca snapshot. Open Greek and Latin and Perseus supply TEI originals.
Exact revisions and URLs live in `corpus/sources.json`.

## Musonius Rufus caveat

The project did not find a reusable English translation with sufficiently clear
public-domain or open-license provenance. It does not solve that gap by asking a
model to manufacture a canonical English quotation. `canonical_quote` remains
the exact Greek in Hense's edition. Generated English is stored and displayed as
`project_rendering` and must be labeled **Project rendering**.

## Data layers

- `corpus/raw/`: archived upstream bytes and upstream license files;
- `corpus/sources.json`: work, translator/editor, provider, revision, rights,
  URL, artifact path, byte size, and hash;
- `corpus/CHECKSUMS.sha256`: portable checksums for all raw artifacts;
- `corpus/passages/*.jsonl`: deterministic normalized retrieval units;
- `corpus/quotes.jsonl`: hand-curated exact excerpts with themes and provenance.

The validator requires each curated quotation to be an exact normalized
substring of a passage from its declared source. Reported quotations require a
`reported_by` value. Non-English entries require a project rendering.

## Rebuild and search

```sh
python3 -m stoa build
python3 -m stoa quotes --query "difficult conversation" --limit 5
python3 -m stoa search --query "fear and reputation" --limit 5
python3 -m stoa validate
```

Retrieval is intentionally transparent lexical ranking in v1. It is small,
offline, inspectable, and adequate for constraining a model to the committed
texts. An embedding index can be added later as a rebuildable derivative.

## Refreshing upstream artifacts

Normal users do not need network access. Maintainers can acquire missing files:

```sh
python3 scripts/acquire_corpus.py
```

To audit upstream again, first review the pinned repositories and source rights,
then run:

```sh
python3 scripts/acquire_corpus.py --refresh
```

The script refuses changed bytes when an existing hash differs. After manually
reviewing the new source, license, attribution, and parser impact, a maintainer
may rerun with `--refresh --accept-changes`, rebuild passages, inspect the diff,
and run the full validation suite. A dynamic Wikisource export is expected to
change metadata over time and therefore requires the same review.
