"""Command-line interface for the local Stoa Poikile corpus."""

from __future__ import annotations

import argparse
import json

from .corpus import (
    PHILOSOPHERS,
    build_passages,
    quote_source_line,
    search_passages,
    search_quotes,
    snippet,
    source_map,
)
from .validation import validate_repository


def _philosopher(value: str) -> str:
    normalized = value.strip().casefold().replace(" ", "_")
    aliases = {
        "marcus": "marcus_aurelius",
        "aurelius": "marcus_aurelius",
        "musonius": "musonius_rufus",
        "rufus": "musonius_rufus",
    }
    normalized = aliases.get(normalized, normalized)
    if normalized not in PHILOSOPHERS:
        raise argparse.ArgumentTypeError(f"unknown philosopher: {value}")
    return normalized


def _print_quotes(records: list[dict], as_json: bool) -> None:
    if as_json:
        print(json.dumps(records, indent=2, ensure_ascii=False))
        return
    if not records:
        print(
            "No curated quote matched. Use `python3 -m stoa search` for source-backed doctrine."
        )
        return
    for index, quote in enumerate(records, start=1):
        provenance = (
            "direct"
            if quote["provenance"] == "direct"
            else f"reported by {quote['reported_by']}"
        )
        print(f"[{index}] {quote['philosopher_display']} ({provenance})")
        print(f"Quote: {quote['canonical_quote']}")
        if quote.get("project_rendering"):
            print(f"Project rendering: {quote['project_rendering']}")
        print(f"Source: {quote_source_line(quote)}")
        print(f"URL: {quote['source_url']}")
        print(f"Themes: {', '.join(quote['themes'])}")
        if index != len(records):
            print()


def _print_passages(records: list[dict], query: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(records, indent=2, ensure_ascii=False))
        return
    if not records:
        print("No source passage matched.")
        return
    sources = source_map()
    for index, passage in enumerate(records, start=1):
        source = sources[passage["source_id"]]
        print(
            f"[{index}] {PHILOSOPHERS[passage['philosopher']]} — {passage['locator']}"
        )
        print(snippet(passage["text"], query))
        print(f"Source: {source['catalog_url']}")
        if index != len(records):
            print()


def main() -> None:
    parser = argparse.ArgumentParser(prog="stoa", description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser(
        "build", help="rebuild normalized passages from raw sources"
    )
    build.set_defaults(
        handler=lambda _args: print(json.dumps(build_passages(), indent=2))
    )

    quotes = subparsers.add_parser("quotes", help="retrieve exact, curated quotations")
    quotes.add_argument("--query", default="", help="topic or situation")
    quotes.add_argument("--philosopher", type=_philosopher)
    quotes.add_argument("--limit", type=int, default=5)
    quotes.add_argument("--json", action="store_true")
    quotes.set_defaults(
        handler=lambda args: _print_quotes(
            search_quotes(args.query, args.philosopher, max(1, args.limit)), args.json
        )
    )

    search = subparsers.add_parser("search", help="search normalized source passages")
    search.add_argument("--query", required=True, help="topic or situation")
    search.add_argument("--philosopher", type=_philosopher)
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--json", action="store_true")
    search.set_defaults(
        handler=lambda args: _print_passages(
            search_passages(args.query, args.philosopher, max(1, args.limit)),
            args.query,
            args.json,
        )
    )

    validate = subparsers.add_parser(
        "validate", help="verify corpus, quotes, agents, and skills"
    )

    def run_validation(_args: argparse.Namespace) -> None:
        errors = validate_repository()
        if errors:
            for error in errors:
                print(f"ERROR: {error}")
            raise SystemExit(1)
        print("Stoa Poikile validation passed.")

    validate.set_defaults(handler=run_validation)
    args = parser.parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
