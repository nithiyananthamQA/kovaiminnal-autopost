"""owner 30 Dec 2026 (RN-815): a power cut is a repeat only when it is for the same day and every area is already out - on every path"""
import datetime, os, sys, unittest
from pathlib import Path
from unittest import mock
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "poster"), str(R / "research_free")]
for k in ("BRIDGE_URL", "BRIDGE_KEY", "CLOUDINARY_CLOUD", "CLOUDINARY_PRESET"):
    os.environ.setdefault(k, "x")
import collect
import cutsame
import freshness
import post
import powercut

TOP = ("⚡ மாவட்டத்தில் நாளை (டிசம்பர் {d}) மின்தடை: காலை 10 முதல் பிற்பகல் 3 மணி வரை\n\n📰 முழு விவரம்:\nமாவட்டத்தில் பல்வேறு பகுதிகளில் நாளை (டிசம்பர் {d}, 2026) "
       "மின் பாதையில் பராமரிப்புப் பணிகள் நடைபெற உள்ளன. மின்கம்பங்கள் மற்றும் மின்வழித்தடங்களில் உள்ள மரக்கிளைகளை அகற்றுவது போன்ற பணிகளில் ஊழியர்கள் ஈடுபடுவார்கள்.\n"
       "🕘 நேரம்: காலை 10 மணி முதல் பிற்பகல் 3 மணி வரை மின்சாரம் நிறுத்தப்படும்.\n🏘️ பகுதிகள்: {a}\n🔋 மொபைல் சார்ஜ், குடிநீரை முன்கூட்டியே தயார் செய்துகொள்ளுங்கள்.\n#மின்தடை")
EAST = "மேலூர், கீழூர், ராமநாதபுரம், குமரபுரம், எம்.ஜி. சாலை, ஜோதி நகர்"
WEST = "வடபட்டி, தென்பட்டி, சின்னபுதூர், கண்ணம்பாளையம், பாரதி நகர், காந்தி காலனி"


def head(d):
    return f"மாவட்டத்தில் நாளை (டிசம்பர் {d}) மின்தடை: காலை 10 முதல் பிற்பகல் 3 மணி வரை"


def row(d, a, i="RN-2", pub=None, **k):
    return dict({"story_id": i, "headline_ta": head(d), "caption": TOP.format(d=d, a=a), "reel_script": f"நாளை மின்தடை. {a} பகுதிகளில் மின்சாரம் இருக்காது.",
                 "published": pub or f"2026-12-{d - 1:02d}T06:42:15+05:30"}, **k)


class OnInstagram(unittest.TestCase):
    def dup(self, r, *posts):
        with mock.patch.object(post, "ig_recent", lambda p: [(f"2026-12-{d - 1:02d}T05:00:00+0000", TOP.format(d=d, a=a)) for d, a in posts]):
            return post.ig_duplicate(r, "p")

    def test_next_days_cut_goes_out(self):
        self.assertEqual(self.dup(row(19, WEST), (18, EAST)), "")
        self.assertEqual(self.dup(row(19, EAST), (18, EAST)), "")      # the same places, another day

    def test_other_areas_of_the_same_day_go_out(self):
        self.assertEqual(self.dup(row(19, WEST), (19, EAST)), "")
        self.assertEqual(self.dup(row(19, EAST + ", " + WEST), (19, EAST)), "")

    def test_the_same_notice_never_twice(self):
        self.assertTrue(self.dup(row(19, EAST), (19, EAST)))
        other = "இராமநாதபுரம், குமாரபுரம், எம்.ஜி. ரோடு, ஜோதிநகர், மேலூர்"      # another paper's spelling
        self.assertTrue(self.dup(row(19, other), (19, EAST)))

    def test_two_posts_together_cover_it(self):
        self.assertTrue(self.dup(row(19, EAST + ", " + WEST), (19, EAST), (19, WEST)))

    def test_a_cancellation_is_news(self):
        r = row(19, EAST)
        r["headline_ta"] = "நாளை (டிசம்பர் 19) மின்தடை ரத்து"
        self.assertEqual(self.dup(r, (19, EAST)), "")


class OnTheSheet(unittest.TestCase):
    def why(self, r, *rows):
        with mock.patch.dict(post.CONFIG, {"posting": {"cut_repeat_check": True}}), mock.patch.object(post, "ALL_ROWS", [dict(x, post_status="Posted") for x in rows]), \
                mock.patch.object(post, "RECENT_OK", [True]), mock.patch.object(post, "ig_recent", lambda p: []), mock.patch.object(post, "pages_of", lambda x: ["p"]):
            return post.cut_repeat(r)

    def test_sheet(self):
        self.assertEqual(self.why(row(19, WEST), row(19, EAST, "RN-1")), "")
        self.assertIn("RN-1", self.why(row(19, EAST), row(19, EAST, "RN-1")))

    def test_waiting_story_is_not_out(self):
        with mock.patch.object(post, "ALL_ROWS", [row(19, EAST, "RN-1", post_status="Queued")]):
            self.assertEqual(post.posted_cuts(row(19, EAST)), [])


class AtTheWriter(unittest.TestCase):
    def dup(self, new, *recent):
        d = {"tamil_headline": new["headline_ta"], "caption": new["caption"], "reel_script": new["reel_script"]}
        return collect.is_dup({"url": "https://a/2", "title": "நாளை மின்தடை", "published": new["published"]}, d, list(recent))

    def test_after_write(self):
        old = row(19, EAST, "RN-1", source="https://a/1", researched="18 Dec 2026, 07:00")
        self.assertFalse(self.dup(row(19, WEST), old))
        self.assertTrue(self.dup(row(19, EAST), old))
        self.assertTrue(self.dup(row(19, WEST), dict(old, source="https://a/2")))      # the same article is never written twice

    def test_other_news_keeps_its_own_checks(self):
        self.assertIsNone(collect.cut_verdict("பேருந்து மோதி ஒருவர் காயம்", EAST, "2026-12-18", []))


class AtTheFinder(unittest.TestCase):
    def test_more_areas_is_another_notice(self):
        a = {"url": "u1", "cut_day": "2026-12-19", "title": "மேலூரில் நாளை மின்தடை", "published": "2026-12-18", "areas": cutsame.areas(EAST)}
        b = dict(a, url="u2")
        self.assertTrue(powercut.same_cut(b, a))
        self.assertFalse(powercut.same_cut(dict(b, areas=cutsame.areas(EAST + ", " + WEST)), a))
        self.assertTrue(powercut.same_cut(dict(b, areas=[]), a))      # areas not read: the headline decides as before


class NotHeld(unittest.TestCase):
    """RN-869: a cut that lists its areas is not held because its location is the whole district"""
    def hold(self, **k):
        with mock.patch.object(post, "_town_in_story", lambda r: False):
            return post.news_hold(dict(row(22, WEST), location="Some district", verification="clean", **k))

    def test_location(self):
        self.assertFalse(self.hold())
        self.assertIn("only the district", self.hold(caption="நாளை பராமரிப்பு பணி", reel_script="மின்தடை இருக்கும்"))      # no area named
        self.assertIn("only the district", self.hold(headline_ta="சாலை பணிகள் தொடக்கம்"))      # other news: as before
        self.assertIn("fact-check", self.hold() or post.news_hold(dict(row(22, WEST), location="Some district", verification="NOT CLEAN problems: fact-check: the time is wrong")))


class Reader(unittest.TestCase):
    def test_areas(self):
        got = cutsame.areas(TOP.format(d=19, a=EAST))
        self.assertEqual([x for x in EAST.split(", ") if x not in got], [])
        self.assertEqual([x for x in got if x not in EAST], [])

    def test_no_area_no_verdict(self):
        self.assertIsNone(cutsame.repeat(("நாளை மின்தடை", "பராமரிப்பு பணி", "2026-12-18"), []))

    def test_day_from_the_text(self):
        self.assertEqual(cutsame.day_of("நாளை மறுநாள் மின்தடை", "டிசம்பர் 20 அன்று மின்தடை", "2026-12-18"), (datetime.date(2026, 12, 20), True))


if __name__ == "__main__":
    unittest.main()
