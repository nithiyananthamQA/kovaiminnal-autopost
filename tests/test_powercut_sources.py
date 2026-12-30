"""owner 30 Dec 2026: the power-cut finder searches this city's own places, two more papers, and says which page it could not open"""
import sys
import unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research_free"))
import powercut as P      # noqa: E402


class Sources(unittest.TestCase):

    def test_queries(self):
        self.assertEqual(len(P.QUERIES), len(set(P.QUERIES)))
        other = ("சூலூர்", "அன்னூர்", "கோவை") if P.PAGE_KEY == "chennai" else ("சென்னை", "ஆவடி")
        self.assertFalse([q for q in P.QUERIES + P.EXTRA_QUERIES + P.STATE_QUERIES for o in other if o in q])

    def test_extra_paper_is_kept_and_news18_is_not(self):
        t = "சென்னையில் நாளை மின்தடை ஏற்படும் பகுதிகள்"
        hit = [{"title": t, "site": "", "url": "https://www.dailythanthi.com/news/tamilnadu/a"}, {"title": t, "site": "", "url": "https://tamil.news18.com/b"}]
        with mock.patch.multiple(P.allnews, from_dinamalar_list=lambda: [], from_listing=lambda c: [], from_google=lambda q: hit, from_bing=lambda q: []):
            self.assertEqual([x["url"] for x in P.links()], ["https://www.dailythanthi.com/news/tamilnadu/a"])


if __name__ == "__main__":
    unittest.main()
