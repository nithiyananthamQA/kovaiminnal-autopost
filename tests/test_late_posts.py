"""owner 30 Nov: Chennai RN-367 (a ticked power cut of 30 Nov) went out on 30 Nov at 17:28, after the cut. No ticked story skips these two checks."""
import sys, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "poster"), str(ROOT / "research_free")]
import post      # noqa: E402
IST = timezone(timedelta(hours=5, minutes=30))


def row(head, pub, filed, en="", **kw):
    return dict({"headline_ta": head, "headline_en": en, "published": pub, "researched": filed, "source": "https://x/1", "caption": "", "reel_script": ""}, **kw)


class PowerCutDay(unittest.TestCase):
    RN367 = row("சென்னையில் நவ.30 காலை 10 முதல் மதியம் 2 வரை மின் தடை: 4 பகுதிகள்", "2026-11-28T22:20:02+05:30", "29 Nov 2026, 01:05", "Power cut in Chennai on 30 Nov")

    def test_the_day_before_is_fine_the_day_itself_never(self):
        self.assertEqual(post.power_cut_row_over(self.RN367, date(2026, 11, 29)), "")
        self.assertIn("is today", post.power_cut_row_over(self.RN367, date(2026, 11, 30)))
        self.assertIn("over", post.power_cut_row_over(self.RN367, date(2026, 12, 1)))

    def test_day_words(self):
        tomorrow = row("சேலம் மாவட்டத்தில் நாளை மின்தடை: சுமங்கலி நகர்", "2026-11-22T15:00:00+05:30", "22 Nov 2026, 16:11")
        self.assertEqual(post.power_cut_row_over(tomorrow, date(2026, 11, 22)), "")
        self.assertIn("is today", post.power_cut_row_over(tomorrow, date(2026, 11, 23)))
        after = row("சென்னையில் நாளை மறுதினம் காலை 10 முதல் மதியம் 3 மணி வரை மின் தடை", "2026-11-17T22:24:02+05:30", "18 Nov 2026, 01:12")
        self.assertEqual(post.power_cut_row_over(after, date(2026, 11, 18)), "")      # the 18 Nov notice (cut 19 Nov) stays postable

    def test_other_news_and_undated_cuts_are_not_judged(self):
        self.assertEqual(post.power_cut_row_over(row("கோவையில் நவ.30 கூட்டம்", "2026-11-28", "29 Nov 2026, 01:05"), date(2026, 12, 2)), "")
        self.assertEqual(post.power_cut_row_over(row("நங்கநல்லூரில் மின் கம்பம் உடைந்து 4 மணி நேரம் மின்தடை", "2026-11-20", "20 Nov 2026, 21:05"), date(2026, 11, 20)), "")

    def test_no_publish_day_uses_the_day_it_was_written(self):
        r = row("நாளை மின்தடை: ஆவடி", "", "29 Nov 2026, 05:54")
        self.assertEqual(post.power_cut_row_over(r, date(2026, 11, 29)), "")
        self.assertIn("is today", post.power_cut_row_over(r, date(2026, 11, 30)))


class PickedAge(unittest.TestCase):
    def test_thirty_hours(self):
        r = row("செய்தி", "2026-11-28", "29 Nov 2026, 01:05")
        self.assertEqual(post.picked_too_old(r, datetime(2026, 11, 30, 7, 0, tzinfo=IST)), "")
        self.assertIn("stale", post.picked_too_old(r, datetime(2026, 11, 30, 7, 10, tzinfo=IST)))
        self.assertEqual(post.picked_too_old(row("செய்தி", "", ""), datetime(2026, 11, 30, tzinfo=IST)), "")

    def test_a_ticked_story_goes_through_both_gates(self):
        now = datetime.now(IST)
        today_cut = row(f"சென்னையில் {now.day}.{now.month}.{now.year} மின்தடை: ஆவடி", (now - timedelta(days=1)).isoformat(), now.strftime("%d %b %Y, %H:%M"))
        old = row("செய்தி", "", (now - timedelta(hours=40)).strftime("%d %b %Y, %H:%M"))
        fresh = row("செய்தி", "", now.strftime("%d %b %Y, %H:%M"))
        with mock.patch.object(post, "owner_picked", return_value=True), mock.patch.object(post, "is_ready_reel", return_value=True):
            self.assertIn("is today", post._skip_reason_base(today_cut))
            self.assertIn("stale: written", post._skip_reason_base(old))
            self.assertEqual(post._skip_reason_base(fresh), "")


if __name__ == "__main__":
    unittest.main()
