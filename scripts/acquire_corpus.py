#!/usr/bin/env python3
"""Acquire the pinned, reusable source artifacts used by Stoa Poikile."""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "corpus"
RAW = CORPUS / "raw"
MANIFEST = CORPUS / "sources.json"


def github_raw(repo: str, revision: str, path: str) -> str:
    return f"https://raw.githubusercontent.com/{repo}/{revision}/{path}"


SE_SOURCES = [
    {
        "id": "marcus-meditations-long",
        "philosophers": ["marcus_aurelius"],
        "work": "Meditations",
        "language": "English",
        "translator": "George Long",
        "edition_year": 1862,
        "provider": "Standard Ebooks",
        "catalog_url": "https://standardebooks.org/ebooks/marcus-aurelius/meditations/george-long",
        "repository": "standardebooks/marcus-aurelius_meditations_george-long",
        "revision": "8cf29dcecdf26c7cc0e1d8ceba50d522c429af3c",
        "rights": {
            "status": "public-domain-us-and-cc0-editorial-work",
            "license": "CC0-1.0",
            "note": "The underlying work is public domain in the United States; Standard Ebooks contributors dedicate their editorial work to CC0.",
        },
        "files": [f"src/epub/text/book-{n}.xhtml" for n in range(1, 13)]
        + ["LICENSE.md"],
    },
    {
        "id": "epictetus-discourses-long",
        "philosophers": ["epictetus"],
        "work": "Discourses",
        "language": "English",
        "translator": "George Long",
        "edition_year": 1877,
        "provider": "Standard Ebooks",
        "catalog_url": "https://standardebooks.org/ebooks/epictetus/discourses/george-long",
        "repository": "standardebooks/epictetus_discourses_george-long",
        "revision": "ce5548136cfe3a2d324fa1cb0a27a7a2e59ca6cc",
        "rights": {
            "status": "public-domain-us-and-cc0-editorial-work",
            "license": "CC0-1.0",
            "note": "The underlying work is public domain in the United States; Standard Ebooks contributors dedicate their editorial work to CC0.",
        },
        "files": [f"src/epub/text/book-{n}.xhtml" for n in range(1, 5)]
        + ["LICENSE.md"],
    },
    {
        "id": "epictetus-short-works-long",
        "philosophers": ["epictetus"],
        "work": "The Enchiridion and Fragments",
        "language": "English",
        "translator": "George Long",
        "edition_year": 1877,
        "provider": "Standard Ebooks",
        "catalog_url": "https://standardebooks.org/ebooks/epictetus/short-works/george-long",
        "repository": "standardebooks/epictetus_short-works_george-long",
        "revision": "a739aa12574a955d3f6fc30ecad5f541a0d6dc4d",
        "rights": {
            "status": "public-domain-us-and-cc0-editorial-work",
            "license": "CC0-1.0",
            "note": "The underlying work is public domain in the United States; Standard Ebooks contributors dedicate their editorial work to CC0.",
        },
        "files": [
            "src/epub/text/the-enchiridion.xhtml",
            "src/epub/text/fragments.xhtml",
            "LICENSE.md",
        ],
    },
    {
        "id": "diogenes-lives-yonge",
        "philosophers": ["zeno", "chrysippus"],
        "work": "The Lives and Opinions of Eminent Philosophers, Book VII",
        "language": "English",
        "translator": "C. D. Yonge",
        "edition_year": 1853,
        "provider": "Standard Ebooks",
        "catalog_url": "https://standardebooks.org/ebooks/diogenes-laertius/the-lives-and-opinions-of-eminent-philosophers/c-d-yonge",
        "repository": "standardebooks/diogenes-laertius_the-lives-and-opinions-of-eminent-philosophers_c-d-yonge",
        "revision": "d099ede01b680de26d05da4993c3bdaeddfb820c",
        "rights": {
            "status": "public-domain-us-and-cc0-editorial-work",
            "license": "CC0-1.0",
            "note": "The underlying work is public domain in the United States; Standard Ebooks contributors dedicate their editorial work to CC0.",
        },
        "files": ["src/epub/text/book-7.xhtml", "LICENSE.md"],
    },
]


OTHER_SOURCES = [
    {
        "id": "seneca-moral-letters-gummere",
        "philosophers": ["seneca"],
        "work": "Moral Letters to Lucilius",
        "language": "English",
        "translator": "Richard M. Gummere",
        "edition_year": "1918-1925",
        "provider": "Wikisource WS Export",
        "catalog_url": "https://en.wikisource.org/wiki/Moral_letters_to_Lucilius",
        "revision": "retrieval-snapshot",
        "rights": {
            "status": "public-domain-us-with-cc-by-sa-export",
            "license": "CC-BY-SA-4.0",
            "note": "Gummere's translation is public domain in the United States. The Wikisource export and its contributors require attribution and share-alike treatment.",
        },
        "artifacts": [
            {
                "path": "corpus/raw/seneca-moral-letters-gummere/moral-letters.txt",
                "url": "https://ws-export.wmcloud.org/?lang=en&page=Moral_letters_to_Lucilius&format=txt",
            }
        ],
    },
    {
        "id": "musonius-reliquiae-hense",
        "philosophers": ["musonius_rufus"],
        "work": "C. Musonii Rufi reliquiae",
        "language": "Ancient Greek",
        "editor": "Otto Hense",
        "edition_year": 1905,
        "provider": "Open Greek and Latin First1KGreek",
        "catalog_url": "https://github.com/OpenGreekAndLatin/First1KGreek/tree/4c9c843d80ee94b4371f52add5f7d68bbfe7ba4c/data/tlg0628",
        "repository": "OpenGreekAndLatin/First1KGreek",
        "revision": "4c9c843d80ee94b4371f52add5f7d68bbfe7ba4c",
        "rights": {
            "status": "openly-licensed-edition",
            "license": "CC-BY-SA-4.0",
            "note": "The TEI edition identifies Open Greek and Latin and its named contributors; retain attribution and share alike.",
        },
        "files": [
            "data/tlg0628/tlg001/tlg0628.tlg001.1st1K-grc1.xml",
            "data/tlg0628/tlg002/tlg0628.tlg002.1st1K-grc1.xml",
            "license.md",
        ],
    },
    {
        "id": "perseus-greek-originals",
        "philosophers": ["marcus_aurelius", "epictetus", "zeno", "chrysippus"],
        "work": "Original-language Greek source archive",
        "language": "Ancient Greek",
        "provider": "Perseus Digital Library canonical-greekLit",
        "catalog_url": "https://github.com/PerseusDL/canonical-greekLit",
        "repository": "PerseusDL/canonical-greekLit",
        "revision": "91595f89e15b4d3000cd93efcf8990720c8be2b9",
        "rights": {
            "status": "openly-licensed-editions",
            "license": "CC-BY-SA-4.0",
            "note": "Individual TEI headers carry edition-specific attribution; the repository license is included with the archive.",
        },
        "files": [
            "data/tlg0562/tlg001/tlg0562.tlg001.perseus-grc2.xml",
            "data/tlg0557/tlg001/tlg0557.tlg001.perseus-grc2.xml",
            "data/tlg0557/tlg002/tlg0557.tlg002.perseus-grc2.xml",
            "data/tlg0004/tlg001/tlg0004.tlg001.perseus-grc2.xml",
            "license.md",
        ],
    },
    {
        "id": "perseus-latin-originals",
        "philosophers": ["seneca"],
        "work": "Moral Letters to Lucilius (Latin source archive)",
        "language": "Latin",
        "provider": "Perseus Digital Library canonical-latinLit",
        "catalog_url": "https://github.com/PerseusDL/canonical-latinLit",
        "repository": "PerseusDL/canonical-latinLit",
        "revision": "e69eee761e5bd89c00a5d0744efa2367c5e1d7e3",
        "rights": {
            "status": "openly-licensed-edition",
            "license": "CC-BY-SA-4.0",
            "note": "The TEI header carries edition-specific attribution; the repository license is included with the archive.",
        },
        "files": ["data/phi1017/phi015/phi1017.phi015.perseus-lat2.xml", "license.md"],
    },
]


def expand_sources() -> list[dict]:
    expanded: list[dict] = []
    for source in SE_SOURCES + OTHER_SOURCES:
        item = {key: value for key, value in source.items() if key != "files"}
        if "files" in source:
            artifacts = []
            for remote_path in source["files"]:
                filename = Path(remote_path).name
                local_path = f"corpus/raw/{source['id']}/{filename}"
                artifacts.append(
                    {
                        "path": local_path,
                        "url": github_raw(
                            source["repository"], source["revision"], remote_path
                        ),
                    }
                )
            item["artifacts"] = artifacts
        expanded.append(item)
    return expanded


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_existing_hashes() -> dict[str, str]:
    if not MANIFEST.exists():
        return {}
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {
        artifact["path"]: artifact["sha256"]
        for source in data.get("sources", [])
        for artifact in source.get("artifacts", [])
        if artifact.get("sha256")
    }


def download(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url, headers={"User-Agent": "stoa-poikile-corpus/0.1"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        with tempfile.NamedTemporaryFile(
            dir=destination.parent, delete=False
        ) as handle:
            temporary = Path(handle.name)
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
    return temporary


def acquire(*, refresh: bool, accept_changes: bool) -> None:
    sources = expand_sources()
    expected = load_existing_hashes()
    for source in sources:
        for artifact in source["artifacts"]:
            destination = ROOT / artifact["path"]
            if destination.exists() and not refresh:
                pass
            else:
                temporary = download(artifact["url"], destination)
                new_hash = sha256(temporary)
                old_hash = expected.get(artifact["path"])
                if old_hash and old_hash != new_hash and not accept_changes:
                    temporary.unlink(missing_ok=True)
                    raise SystemExit(
                        f"Upstream bytes changed for {artifact['path']}: "
                        "rerun with --accept-changes only after reviewing the source."
                    )
                os.replace(temporary, destination)
                print(f"downloaded {artifact['path']}")
            artifact["sha256"] = sha256(destination)
            artifact["bytes"] = destination.stat().st_size

        if source["id"] == "seneca-moral-letters-gummere":
            snapshot = ROOT / source["artifacts"][0]["path"]
            header = snapshot.read_text(encoding="utf-8")[:1000]
            marker = "Exported from Wikisource on "
            if marker in header:
                exported = header.split(marker, 1)[1].splitlines()[0].strip()
                source["retrieved_at"] = (
                    datetime.strptime(exported, "%B %d, %Y").date().isoformat()
                )

    CORPUS.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(
        json.dumps(
            {"schema_version": 1, "sources": sources}, indent=2, ensure_ascii=False
        )
        + "\n",
        encoding="utf-8",
    )
    checksum_lines = sorted(
        f"{artifact['sha256']}  {artifact['path']}"
        for source in sources
        for artifact in source["artifacts"]
    )
    (CORPUS / "CHECKSUMS.sha256").write_text(
        "\n".join(checksum_lines) + "\n", encoding="utf-8"
    )
    print(f"wrote {MANIFEST.relative_to(ROOT)} and corpus/CHECKSUMS.sha256")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh", action="store_true", help="re-download every source"
    )
    parser.add_argument(
        "--accept-changes",
        action="store_true",
        help="accept reviewed byte changes while refreshing",
    )
    args = parser.parse_args()
    acquire(refresh=args.refresh, accept_changes=args.accept_changes)


if __name__ == "__main__":
    main()
