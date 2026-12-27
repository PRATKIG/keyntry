import tempfile
import unittest
from pathlib import Path

from keyntry import Keyword, cluster, gaps, intent, load_keywords, load_pages, match_pages
from keyntry.words import stem, topic_terms

EXAMPLES = Path(__file__).parent.parent / "examples"


class Words(unittest.TestCase):
    def test_forms_share_a_stem(self):
        for group in (["grinder", "grinders"], ["make", "makes", "making"], ["run", "running"],
                      ["berry", "berries"], ["clean", "cleaning", "cleaned"]):
            self.assertEqual(len({stem(w) for w in group}), 1, group)

    def test_short_words_survive(self):
        self.assertEqual([stem(w) for w in ("gas", "bus", "string", "glass")], ["gas", "bus", "string", "glass"])

    def test_intent(self):
        for text, expected in {
            "buy best kettle": "transactional", "plumber near me": "transactional", "a vs b": "commercial",
            "acme login": "navigational", "how to boil water": "informational", "stopwatch": "informational",
        }.items():
            self.assertEqual(intent(text), expected, text)

    def test_intent_words_are_not_the_topic(self):
        self.assertEqual(topic_terms("best kettle 2026"), topic_terms("how to buy kettles"))
        self.assertTrue(topic_terms("how to"))


class Clustering(unittest.TestCase):
    def test_every_keyword_lands_in_exactly_one_topic(self):
        keywords = load_keywords(EXAMPLES / "keywords.csv")
        placed = [k.text for t in cluster(keywords) for p in t.plans for k in p.keywords]
        self.assertCountEqual(placed, [k.text for k in keywords])

    def test_order_of_input_does_not_matter(self):
        keywords = load_keywords(EXAMPLES / "keywords.csv")
        self.assertEqual(cluster(keywords), cluster(keywords[::-1]))

    def test_shared_results_beat_wording(self):
        same, other = frozenset("abcd"), frozenset("wxyz")
        topics = cluster([
            Keyword("cheap flights", 300, urls=same),
            Keyword("low cost airfare", 200, urls=same),
            Keyword("cheap flights tracker", 100, urls=other),
        ])
        self.assertEqual([t.name for t in topics], ["cheap flights", "cheap flights tracker"])

    def test_empty_input(self):
        self.assertEqual(cluster([]), [])


class Gaps(unittest.TestCase):
    def setUp(self):
        self.keywords = load_keywords(EXAMPLES / "keywords.csv")
        self.topics = cluster(self.keywords)
        match_pages(self.topics, load_pages(EXAMPLES / "pages.csv"), self.keywords)
        self.plans = {k.text: p for t in self.topics for p in t.plans for k in p.keywords}

    def test_page_must_match_topic_and_intent(self):
        self.assertEqual(self.plans["best coffee grinder"].covered_by, "/reviews/grinders")
        self.assertEqual(self.plans["coffee grinder price"].covered_by, "")
        self.assertEqual(self.plans["best french press"].covered_by, "")

    def test_gaps_are_ordered_by_opportunity(self):
        scores = [plan.opportunity for _, plan in gaps(self.topics)]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_difficulty_lowers_opportunity(self):
        self.assertAlmostEqual(Keyword("x", 100, 80).opportunity, 20)
        self.assertGreater(Keyword("x", 100, 10).opportunity, Keyword("x", 100, 90).opportunity)
        self.assertEqual(Keyword("x", 100).opportunity, 50)


class Loading(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "k.csv"
            path.write_text(text, encoding="utf-8")
            return load_keywords(path)

    def test_duplicates_keep_the_larger_volume(self):
        self.assertEqual(self.load('Keyword,Volume\nTea,10\n tea ,"1,000"\n'), [Keyword("tea", 1000)])

    def test_errors_say_where(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            self.load("keyword,volume\ntea,lots\n")
        with self.assertRaisesRegex(ValueError, "keyword"):
            self.load("term,volume\ntea,1\n")


if __name__ == "__main__":
    unittest.main()
