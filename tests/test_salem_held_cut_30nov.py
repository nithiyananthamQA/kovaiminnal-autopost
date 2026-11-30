"""owner 30 Nov ("fix the salem"): Salem RN-3 (24 Nov, a 25 Nov cut) was held by the fact-check ("monthly maintenance", a reason the notice
does not print) and never posted: autofix ran only inside pick.yml, which a power-cut-only page does not run. Now powercut.yml rewrites a
held cut in every check, and a notice whose day has come never goes out, however late its hold is lifted. No network."""
import datetime, json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
import yaml
ROOT = Path(__file__).resolve().parent.parent
for d in ("poster", "research_free", "tools"):
    sys.path.insert(0, str(ROOT / d))
import autofix      # noqa: E402
import post      # noqa: E402

IST = autofix.IST
URL = "https://tamil.samayam.com/tamil-nadu/news/power-outage-in-tamilnadu-on-november-25-2026/articleshow/136116766.cms#district-section"
RN3 = {"story_id": "RN-3", "source": URL, "published": "2026-11-24T06:30:00+05:30", "review": "Auto", "location": "அதனூர்பட்டி",
       "headline_ta": "9 பகுதிகளில் நாளை (நவம்பர் 25) மின்தடை: காலை 9 முதல் மாலை 4 மணி வரை",
       "headline_en": "Power shutdown in 9 areas tomorrow (Nov 25) from 9 AM to 4 PM", "category": "மின் தடை",
       "verification": "DRAFT (x) - NOT CLEAN, held from posting - problems: fact-check: Draft states the power cut is due to monthly "
                       "maintenance work, but the article does not mention any cause"}


class HeldNoticeIsRewritten(unittest.TestCase):
    def ids(self, now):
        with mock.patch.object(autofix, "FIX", Path(tempfile.mkdtemp())), mock.patch.object(post, "page_done", return_value=False), \
                mock.patch.object(post, "_skip_reason_base", return_value=""), mock.patch.object(post, "_numbers_still_missing", side_effect=lambda r, p: p):
            return [r["story_id"] for r in autofix.candidates([dict(RN3)], now)]

    def test_rn3_is_picked_up_the_day_before(self):
        self.assertEqual(self.ids(datetime.datetime(2026, 11, 24, 8, 0, tzinfo=IST)), ["RN-3"])

    def test_never_on_its_day_or_after(self):
        self.assertEqual(self.ids(datetime.datetime(2026, 11, 25, 6, 0, tzinfo=IST)), [])
        self.assertEqual(self.ids(datetime.datetime(2026, 11, 30, 6, 0, tzinfo=IST)), [])


class NoticeDayGate(unittest.TestCase):
    """powercut.py notices count as picked: this is the only date check they get"""
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        d = self.tmp / "research_free" / "archive"
        d.mkdir(parents=True)
        self.id = sorted(post._source_ids(RN3))[0]
        self.today = datetime.datetime.now(IST).date()
        def write(off, title="நாளை மின்தடை: அதனூர்பட்டி", ahead=1):      # printed `ahead` days before its day
            pub = self.today + datetime.timedelta(days=off - ahead)
            (d / "powercut_state.json").write_text(json.dumps({"done": {self.id: {"title": title, "published": pub.isoformat() + "T18:00:00+05:30",
                                                                                  "cut_day": pub.isoformat()}}}), encoding="utf-8")
        self.write = write
        self.p = mock.patch.object(post, "ROOT", self.tmp)
        self.p.start()
        self.addCleanup(self.p.stop)

    def test_over_today_and_ahead(self):
        self.write(-1)
        self.assertIn("over", post.power_cut_notice_over(RN3))
        self.write(0)
        self.assertIn("only before its day", post.power_cut_notice_over(RN3))
        self.write(1)
        self.assertEqual(post.power_cut_notice_over(RN3), "")

    def test_backtest_real_notices_are_not_blocked(self):
        """titles of live notices; the first version of this gate blocked the மறுதினம் one (Chennai 18 Nov) too early"""
        self.write(1, "நாளைய மின் தடை")
        self.assertEqual(post.power_cut_notice_over(RN3), "")
        self.write(2, "சென்னையில் நாளை மறுதினம் மின் தடை", ahead=2)
        self.assertEqual(post.power_cut_notice_over(RN3), "")
        self.write(1, "சென்னையில் நாளை மறுதினம் மின் தடை", ahead=2)      # printed yesterday: its day is tomorrow
        self.assertEqual(post.power_cut_notice_over(RN3), "")
        self.write(1, "Chennai Power Cut: 10 மணிக்குள்ளே முடிச்சுடுங்க")      # the title does not say the day: not judged
        self.assertEqual(post.power_cut_notice_over(RN3), "")

    def test_a_picked_notice_is_refused_too(self):
        self.write(-1)
        with mock.patch.object(post, "owner_picked", return_value=True), mock.patch.object(post, "is_ready_reel", return_value=True):
            self.assertTrue(post._skip_reason_base(dict(RN3)).startswith("stale"))
            self.write(1)      # the notice is for tomorrow (its own headline is another gate: tests/test_late_posts.py)
            with mock.patch.object(post, "power_cut_row_over", return_value=""), mock.patch.object(post, "picked_too_old", return_value=""):
                self.assertEqual(post._skip_reason_base(dict(RN3)), "")

    def test_other_picked_news_is_not_touched(self):
        self.write(-1)
        self.assertEqual(post.power_cut_notice_over({"source": "https://www.dinamalar.com/news/1", "headline_ta": "மின்தடையால் அவதி"}), "")

    def test_no_state_file(self):
        self.assertEqual(post.power_cut_notice_over(RN3), "")


class CutDay(unittest.TestCase):
    """reference abb99e6b, written for our test runner"""
    def test_by_headline(self):
        now = datetime.datetime.now(IST)
        r = lambda h, ago: {"headline_ta": h, "headline_en": "", "published": (now - datetime.timedelta(days=ago)).isoformat()}
        self.assertTrue(post.power_cut_day_passed(r("குமார் நகர் பகுதியில் நாளை மின் தடை", 3)).startswith("stale"))
        self.assertEqual(post.power_cut_day_passed(r("நாளை மின்தடை: பொங்கலூர்", 0)), "")
        self.assertEqual(post.power_cut_day_passed(r("சாலை விபத்து: இருவர் காயம்", 5)), "")
        self.assertEqual(post.change_hold(r("நாளை மின்தடை ரத்து: பல்லடம்", 0)), "")


class Workflow(unittest.TestCase):
    def test_every_check_rewrites_saves_then_posts(self):
        steps = yaml.safe_load((ROOT / ".github/workflows/powercut.yml").read_text(encoding="utf-8"))["jobs"]["powercut"]["steps"]
        names = [s.get("name") or "" for s in steps]
        at = lambda start: next(i for i, n in enumerate(names) if n.startswith(start))
        fix, save, start = at("Write a held power cut again"), at("Save state"), at("Post the corrected power cut")
        self.assertTrue(fix < save < start)
        self.assertNotIn("env.N", steps[fix]["if"])      # also when no new notice was found
        self.assertEqual(steps[fix]["env"]["CLAUDE_MAX_CALLS"], "12")
        self.assertIn("poster/fixed", steps[save]["run"])


if __name__ == "__main__":
    unittest.main()
