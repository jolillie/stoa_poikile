"""Build and search the committed Stoa Poikile corpus."""

from __future__ import annotations

from collections.abc import Iterable
import json
import math
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "corpus"
RAW = CORPUS / "raw"
PASSAGES = CORPUS / "passages"
QUOTES = CORPUS / "quotes.jsonl"

XHTML = "{http://www.w3.org/1999/xhtml}"
EPUB_TYPE = "{http://www.idpf.org/2007/ops}type"
TEI = "{http://www.tei-c.org/ns/1.0}"
TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "what",
    "when",
    "with",
}

PHILOSOPHERS = {
    "zeno": "Zeno of Citium",
    "chrysippus": "Chrysippus of Soli",
    "musonius_rufus": "Musonius Rufus",
    "seneca": "Seneca",
    "epictetus": "Epictetus",
    "marcus_aurelius": "Marcus Aurelius",
}


def normalize_space(value: str) -> str:
    value = unicodedata.normalize("NFC", value)
    return re.sub(r"\s+", " ", value).strip()


def _text_without_noterefs(element: ET.Element) -> str:
    pieces: list[str] = []

    def visit(node: ET.Element) -> None:
        if node.text:
            pieces.append(node.text)
        for child in node:
            if "noteref" not in child.attrib.get(EPUB_TYPE, ""):
                visit(child)
            if child.tail:
                pieces.append(child.tail)

    visit(element)
    return normalize_space("".join(pieces))


def _parse_xml(path: Path) -> ET.Element:
    return ET.parse(path).getroot()


def _paragraphs(element: ET.Element) -> Iterable[ET.Element]:
    for paragraph in element.iter(f"{XHTML}p"):
        kind = paragraph.attrib.get(EPUB_TYPE, "")
        if "title" not in kind and "subtitle" not in kind:
            yield paragraph


def _passage(
    *,
    passage_id: str,
    philosopher: str,
    source_id: str,
    work: str,
    locator: str,
    text: str,
    language: str = "English",
    provenance: str = "direct",
    reported_by: str | None = None,
    heading: str | None = None,
) -> dict:
    item = {
        "id": passage_id,
        "philosopher": philosopher,
        "source_id": source_id,
        "work": work,
        "locator": locator,
        "language": language,
        "provenance": provenance,
        "text": normalize_space(text),
    }
    if reported_by:
        item["reported_by"] = reported_by
    if heading:
        item["heading"] = heading
    return item


def parse_marcus() -> list[dict]:
    source_id = "marcus-meditations-long"
    results: list[dict] = []
    for book in range(1, 13):
        root = _parse_xml(RAW / source_id / f"book-{book}.xhtml")
        section = root.find(f".//{XHTML}section[@id='book-{book}']")
        if section is None:
            raise ValueError(f"missing Meditations book {book}")
        number = 0
        for paragraph in _paragraphs(section):
            text = _text_without_noterefs(paragraph)
            if not text or re.fullmatch(r"This in .+\.", text):
                continue
            number += 1
            locator = f"Meditations {book}.{number}"
            results.append(
                _passage(
                    passage_id=f"{source_id}:{book}:{number}",
                    philosopher="marcus_aurelius",
                    source_id=source_id,
                    work="Meditations",
                    locator=locator,
                    text=text,
                )
            )
    return results


def parse_epictetus_discourses() -> list[dict]:
    source_id = "epictetus-discourses-long"
    results: list[dict] = []
    for book in range(1, 5):
        root = _parse_xml(RAW / source_id / f"book-{book}.xhtml")
        chapters = [
            section
            for section in root.iter(f"{XHTML}section")
            if section.attrib.get("id", "").startswith(f"chapter-{book}-")
        ]
        for chapter in chapters:
            chapter_number = chapter.attrib["id"].split("-")[-1]
            title_node = chapter.find(f"./{XHTML}hgroup/{XHTML}p")
            heading = (
                _text_without_noterefs(title_node) if title_node is not None else None
            )
            number = 0
            for paragraph in _paragraphs(chapter):
                text = _text_without_noterefs(paragraph)
                if not text:
                    continue
                number += 1
                locator = f"Discourses {book}.{chapter_number}.{number}"
                results.append(
                    _passage(
                        passage_id=f"{source_id}:{book}:{chapter_number}:{number}",
                        philosopher="epictetus",
                        source_id=source_id,
                        work="Discourses",
                        locator=locator,
                        text=text,
                        provenance="reported",
                        reported_by="Arrian",
                        heading=heading,
                    )
                )
    return results


def parse_epictetus_short_works() -> list[dict]:
    source_id = "epictetus-short-works-long"
    results: list[dict] = []
    for filename, prefix, work in (
        ("the-enchiridion.xhtml", "the-enchiridion-", "Enchiridion"),
        ("fragments.xhtml", "fragments-", "Fragments"),
    ):
        root = _parse_xml(RAW / source_id / filename)
        for section in root.iter(f"{XHTML}section"):
            section_id = section.attrib.get("id", "")
            suffix = section_id.removeprefix(prefix)
            if not section_id.startswith(prefix) or not suffix.isdigit():
                continue
            for number, paragraph in enumerate(_paragraphs(section), start=1):
                text = _text_without_noterefs(paragraph)
                if not text:
                    continue
                locator = f"{work} {int(suffix)}"
                if number > 1:
                    locator += f".{number}"
                results.append(
                    _passage(
                        passage_id=f"{source_id}:{work.lower()}:{suffix}:{number}",
                        philosopher="epictetus",
                        source_id=source_id,
                        work=work,
                        locator=locator,
                        text=text,
                        provenance="reported",
                        reported_by="Arrian"
                        if work == "Enchiridion"
                        else "later excerptors collected by George Long",
                    )
                )
    return results


def parse_diogenes() -> list[dict]:
    source_id = "diogenes-lives-yonge"
    root = _parse_xml(RAW / source_id / "book-7.xhtml")
    results: list[dict] = []
    people = {
        "part-7-1": ("zeno", "Life of Zeno"),
        "part-7-7": ("chrysippus", "Life of Chrysippus"),
    }
    for section_id, (philosopher, work_part) in people.items():
        section = root.find(f".//{XHTML}section[@id='{section_id}']")
        if section is None:
            raise ValueError(f"missing Diogenes section {section_id}")
        for number, paragraph in enumerate(_paragraphs(section), start=1):
            text = _text_without_noterefs(paragraph)
            if not text:
                continue
            locator = f"Book VII, {work_part}, paragraph {number}"
            results.append(
                _passage(
                    passage_id=f"{source_id}:{philosopher}:{number}",
                    philosopher=philosopher,
                    source_id=source_id,
                    work="Lives and Opinions of Eminent Philosophers",
                    locator=locator,
                    text=text,
                    provenance="reported",
                    reported_by="Diogenes Laertius",
                )
            )
            # Diogenes' Zeno section expands into a survey of Stoic doctrine
            # and repeatedly names Chrysippus's lost works. Duplicate those
            # explicitly attributed reports so Chrysippus retrieval is useful.
            if philosopher == "zeno" and "Chrysippus" in text:
                results.append(
                    _passage(
                        passage_id=f"{source_id}:chrysippus-doctrine:{number}",
                        philosopher="chrysippus",
                        source_id=source_id,
                        work="Lives and Opinions of Eminent Philosophers",
                        locator=f"Book VII, Stoic doctrines, paragraph {number}",
                        text=text,
                        provenance="reported",
                        reported_by="Diogenes Laertius",
                    )
                )
    return results


def parse_musonius() -> list[dict]:
    source_id = "musonius-reliquiae-hense"
    results: list[dict] = []
    for work_number in (1, 2):
        filename = f"tlg0628.tlg00{work_number}.1st1K-grc1.xml"
        root = _parse_xml(RAW / source_id / filename)
        for section in root.iter(f"{TEI}div"):
            if (
                section.attrib.get("type") != "textpart"
                or section.attrib.get("subtype") != "section"
            ):
                continue
            section_number = section.attrib.get("n", "unknown")
            heading_node = section.find(f"./{TEI}head")
            heading = (
                normalize_space("".join(heading_node.itertext()))
                if heading_node is not None
                else None
            )
            for paragraph_number, paragraph in enumerate(
                section.findall(f"./{TEI}p"), start=1
            ):
                text = normalize_space("".join(paragraph.itertext()))
                if not text:
                    continue
                locator = f"Hense, work {work_number}, section {section_number}, paragraph {paragraph_number}"
                results.append(
                    _passage(
                        passage_id=f"{source_id}:{work_number}:{section_number}:{paragraph_number}",
                        philosopher="musonius_rufus",
                        source_id=source_id,
                        work="C. Musonii Rufi reliquiae",
                        locator=locator,
                        text=text,
                        language="Ancient Greek",
                        provenance="reported",
                        reported_by="Lucius and later excerptors, as edited by Otto Hense",
                        heading=heading,
                    )
                )
    return results


ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(value: str) -> int:
    total = 0
    previous = 0
    for character in reversed(value):
        current = ROMAN_VALUES[character]
        if current < previous:
            total -= current
        else:
            total += current
            previous = current
    return total


def parse_seneca() -> list[dict]:
    source_id = "seneca-moral-letters-gummere"
    text = (RAW / source_id / "moral-letters.txt").read_text(encoding="utf-8")
    start = text.find("THE EPISTLES OF SENECA")
    if start < 0:
        raise ValueError("could not find the start of Seneca's letters")
    body = text[start:]
    # The current WS Export snapshot drops the Roman numeral from Letter 91's
    # body heading, although it is present in the table of contents.
    body = body.replace(
        "\nON THE LESSON TO BE DRAWN FROM THE BURNING OF LYONS[1]\n",
        "\nXCI. ON THE LESSON TO BE DRAWN FROM THE BURNING OF LYONS[1]\n",
        1,
    )
    # Body headings end in a non-digit; table-of-contents entries end in page
    # numbers and must not be mistaken for letter boundaries.
    heading_pattern = re.compile(r"(?m)^([IVXLCDM]+)\. ([A-Z][^\n]*[^\d\n])$")
    sequential: list[tuple[re.Match[str], int]] = []
    expected = 1
    for match in heading_pattern.finditer(body):
        number = roman_to_int(match.group(1))
        if number == expected:
            sequential.append((match, number))
            expected += 1
            if number == 124:
                break
    if len(sequential) != 124:
        raise ValueError(f"expected 124 Seneca letters, found {len(sequential)}")

    results: list[dict] = []
    for index, (match, number) in enumerate(sequential):
        end = (
            sequential[index + 1][0].start()
            if index + 1 < len(sequential)
            else len(body)
        )
        letter = body[match.end() : end]
        letter = re.split(r"\n\s*\* \* \*\s*\n", letter, maxsplit=1)[0]
        letter = normalize_space(letter)
        results.append(
            _passage(
                passage_id=f"{source_id}:{number}",
                philosopher="seneca",
                source_id=source_id,
                work="Moral Letters to Lucilius",
                locator=f"Letter {number}",
                text=letter,
                heading=normalize_space(match.group(2).title()),
            )
        )
    return results


def all_passages() -> dict[str, list[dict]]:
    groups = {
        "marcus_aurelius": parse_marcus(),
        "epictetus": parse_epictetus_discourses() + parse_epictetus_short_works(),
        "zeno_chrysippus": parse_diogenes(),
        "musonius_rufus": parse_musonius(),
        "seneca": parse_seneca(),
    }
    return groups


def write_jsonl(path: Path, records: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def build_passages() -> dict[str, int]:
    groups = all_passages()
    PASSAGES.mkdir(parents=True, exist_ok=True)
    expected_files = set()
    counts: dict[str, int] = {}
    for name, records in groups.items():
        destination = PASSAGES / f"{name}.jsonl"
        expected_files.add(destination)
        write_jsonl(destination, records)
        counts[name] = len(records)
    for obsolete in PASSAGES.glob("*.jsonl"):
        if obsolete not in expected_files:
            obsolete.unlink()
    return counts


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_passages() -> list[dict]:
    return [
        record
        for path in sorted(PASSAGES.glob("*.jsonl"))
        for record in load_jsonl(path)
    ]


def load_quotes() -> list[dict]:
    return load_jsonl(QUOTES)


def _tokens(value: str) -> set[str]:
    tokens = set()
    for token in TOKEN_RE.findall(value):
        folded = token.casefold()
        if len(folded) > 1 and folded not in STOP_WORDS:
            tokens.add(folded)
    return tokens


def _score(query_tokens: set[str], haystack: str, boosts: Iterable[str] = ()) -> float:
    haystack_tokens = _tokens(haystack)
    overlap = query_tokens & haystack_tokens
    if not overlap:
        return 0.0
    score = sum(1.0 + math.log(1 + len(token)) for token in overlap)
    folded = haystack.casefold()
    for boost in boosts:
        if boost and boost.casefold() in folded:
            score += 1.5
    return score / math.sqrt(max(1, len(haystack_tokens)))


def search_passages(
    query: str, philosopher: str | None = None, limit: int = 5
) -> list[dict]:
    query_tokens = _tokens(query)
    ranked = []
    for passage in load_passages():
        if philosopher and passage["philosopher"] != philosopher:
            continue
        score = _score(query_tokens, passage["text"], query_tokens)
        if score:
            ranked.append((score, passage))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [dict(item, score=round(score, 4)) for score, item in ranked[:limit]]


def search_quotes(
    query: str, philosopher: str | None = None, limit: int = 5
) -> list[dict]:
    query_tokens = _tokens(query)
    ranked = []
    for quote in load_quotes():
        if philosopher and quote["philosopher"] != philosopher:
            continue
        haystack = " ".join(
            [
                quote["canonical_quote"],
                quote.get("project_rendering", ""),
                quote.get("work", ""),
                " ".join(quote.get("themes", [])),
            ]
        )
        score = _score(query_tokens, haystack, quote.get("themes", []))
        if score:
            ranked.append((score, quote))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    if not ranked and not query_tokens:
        ranked = [
            (0.0, quote)
            for quote in load_quotes()
            if not philosopher or quote["philosopher"] == philosopher
        ]
    return [dict(item, score=round(score, 4)) for score, item in ranked[:limit]]


def source_map() -> dict[str, dict]:
    manifest = json.loads((CORPUS / "sources.json").read_text(encoding="utf-8"))
    return {source["id"]: source for source in manifest["sources"]}


def quote_source_line(quote: dict) -> str:
    source = source_map()[quote["source_id"]]
    credit = source.get("translator") or source.get("editor") or source["provider"]
    reference = quote["locator"]
    if not reference.casefold().startswith(quote["work"].casefold()):
        reference = f"{quote['work']}, {reference}"
    attribution = f"{reference} — {credit}"
    if quote["provenance"] == "reported":
        attribution += (
            f"; {quote['philosopher_display']}, reported by {quote['reported_by']}"
        )
    return attribution


def snippet(text: str, query: str, width: int = 420) -> str:
    folded = text.casefold()
    positions = [folded.find(token.casefold()) for token in _tokens(query)]
    positions = [position for position in positions if position >= 0]
    center = min(positions) if positions else 0
    start = max(0, center - width // 3)
    end = min(len(text), start + width)
    prefix = "…" if start else ""
    suffix = "…" if end < len(text) else ""
    return prefix + text[start:end].strip() + suffix
