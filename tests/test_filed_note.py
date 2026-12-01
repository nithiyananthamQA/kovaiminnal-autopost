"""1 Dec (Madurai): the district named by the newspaper's own page is not an invented detail - and no other page gets the note"""
import json, sys, unittest
from pathlib import Path
from unittest import mock
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "research_free"))
import allnews, run

U = "https://www.dinamalar.com/news/tamil-nadu-district-news-%s/x/4390267"


class FiledNote(unittest.TestCase):
    def note(self, name, slug, slugs=("madurai",)):
        with mock.patch.object(run, "HERE", R / "research_free"), mock.patch.object(allnews, "DISTRICT_SLUGS", slugs), \
                mock.patch.object(run.Path, "read_text", lambda *a, **k: json.dumps({"filed_district": name} if name else {})):
            return run.filed_note({"url": U % slug})

    def test_own_page(self):
        n = self.note("மதுரை (Madurai)", "madurai")
        self.assertIn("Madurai", n)
        self.assertIn("must still be in the ARTICLE", n)

    def test_other_district_and_other_pages(self):
        self.assertEqual(self.note("மதுரை (Madurai)", "theni"), "")
        self.assertEqual(self.note("", "madurai"), "")      # Kovai, Chennai, Salem: no "filed_district" in config.json
        self.assertEqual(run.filed_note({"title": "t", "text": "x"}), "")

    def test_this_page_has_no_note(self):
        cfg = json.loads((R / "poster" / "config.json").read_text(encoding="utf-8"))
        if "filed_district" not in cfg:
            self.assertEqual(run.filed_note({"url": U % "coimbatore"}), "")


if __name__ == "__main__":
    unittest.main()
