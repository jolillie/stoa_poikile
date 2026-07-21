from __future__ import annotations

from collections import Counter
import unittest

from stoa.corpus import (
    PHILOSOPHERS,
    load_passages,
    load_quotes,
    search_passages,
    search_quotes,
)
from stoa.validation import validate_repository


class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.passages = load_passages()
        cls.quotes = load_quotes()

    def test_every_advisor_has_curated_anchors(self) -> None:
        counts = Counter(quote["philosopher"] for quote in self.quotes)
        self.assertEqual(set(PHILOSOPHERS), set(counts))
        self.assertTrue(all(count >= 3 for count in counts.values()))

    def test_seneca_fear_query_returns_verified_anchor(self) -> None:
        results = search_quotes("fear and imagined danger", "seneca", 3)
        self.assertTrue(results)
        self.assertEqual("seneca-imagination-and-fear", results[0]["id"])

    def test_musonius_keeps_greek_and_rendering_separate(self) -> None:
        quote = next(
            item for item in self.quotes if item["id"] == "musonius-virtue-practical"
        )
        self.assertEqual("Ancient Greek", quote["language"])
        self.assertTrue(quote["project_rendering"])
        self.assertTrue(
            any(ord(character) > 127 for character in quote["canonical_quote"])
        )
        self.assertNotEqual(quote["canonical_quote"], quote["project_rendering"])

    def test_chrysippus_doctrine_is_searchable(self) -> None:
        results = search_passages("passions judgments", "chrysippus", 5)
        self.assertTrue(results)
        self.assertTrue(any("judgments" in item["text"] for item in results))

    def test_repository_contract_validates(self) -> None:
        self.assertEqual([], validate_repository())


if __name__ == "__main__":
    unittest.main()
