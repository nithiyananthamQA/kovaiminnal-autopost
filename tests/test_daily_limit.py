"""owner 2 Dec: 20 news a day, then only urgent news up to 24, then nothing more that day (IST calendar day, counted on Instagram)"""
import datetime, os, sys, unittest
from pathlib import Path
from unittest import mock
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "poster"), str(R / "research_free")]
for k in ("BRIDGE_URL", "BRIDGE_KEY", "CLOUDINARY_CLOUD", "CLOUDINARY_PRESET"):
    os.environ.setdefault(k, "x")
import post

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
NOW = datetime.datetime(2026, 12, 3, 20, 0, tzinfo=IST)
NEWS = {"story_id": "RN-1", "headline_ta": "கோவையில் சாலை விபத்து", "category": "விபத்து"}
CUT = {"story_id": "RN-2", "headline_ta": "கோவையில் நாளை மின்தடை", "category": "மின் தடை"}


def recent(today, yesterday=10):
    t = [((NOW - datetime.timedelta(minutes=30 * i)).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000"), "") for i in range(today)]
    return t + [("2026-12-02T15:00:00+0000", "")] * yesterday      # 20:30 IST yesterday


class DailyLimit(unittest.TestCase):
    def wait(self, row, today, used=0):
        with mock.patch.object(post, "ig_recent", lambda p: recent(today) if today is not None else []), mock.patch.object(post, "SOFT_CAP", 20), \
                mock.patch.object(post, "DAY_MAX", 24), mock.patch.object(post, "pages_of", lambda r: ["coimbatore"]), mock.patch.dict(post.USED, {"coimbatore": used}), \
                mock.patch.object(post, "datetime", mock.Mock(now=lambda tz=None: NOW, fromisoformat=datetime.datetime.fromisoformat)):
            return post.cap_wait(row)

    def test_today_only(self):
        with mock.patch.object(post, "ig_recent", lambda p: recent(19)), mock.patch.object(post, "datetime", mock.Mock(now=lambda tz=None: NOW, fromisoformat=datetime.datetime.fromisoformat)):
            self.assertEqual(post.posts_today("coimbatore"), 19)      # yesterday's 10 do not count

    def test_twenty_then_urgent_then_nothing(self):
        self.assertEqual(self.wait(NEWS, 19), "")
        with mock.patch.object(post, "high_signal", lambda r: None):
            self.assertIn("only a power cut", self.wait(NEWS, 20))
            self.assertIn("only a power cut", self.wait(dict(NEWS, importance="High"), 21))      # the writer's label alone is not enough
            self.assertEqual(self.wait(CUT, 20), "")
            self.assertIn("at most 24", self.wait(CUT, 24))
        with mock.patch.object(post, "high_signal", lambda r: (0.6, "crime")):
            self.assertEqual(self.wait(NEWS, 23), "")      # rated viral by our insights
            self.assertIn("at most 24", self.wait(NEWS, 24))

    def test_instagram_not_readable(self):
        with mock.patch.object(post, "high_signal", lambda r: None):
            self.assertIn("only a power cut", self.wait(NEWS, None, used=21))      # the 24-hour count is used, never 0
        self.assertEqual(self.wait(NEWS, None, used=5), "")

    def test_verify_counts_it_as_waiting(self):
        import pick
        with mock.patch.object(post, "prime_wait", lambda r: ""), mock.patch.object(post, "cap_wait", lambda r: "waits: 20 posts today"):
            self.assertEqual(pick._waits(NEWS), "waits: 20 posts today")

    def test_workflow_values(self):
        y = (R / ".github/workflows/post.yml").read_text(encoding="utf-8")
        self.assertIn('DAILY_CAP: "20"', y)
        self.assertIn('DAILY_MAX: "24"', y)
        p = (R / ".github/workflows/pick.yml").read_text(encoding="utf-8")
        import re
        top = re.search(r'PICK_ROUND_TOP: "([^"]+)"', p).group(1)
        self.assertEqual(sum(int(x.split("=")[1]) for x in top.split(",")), 19)
        self.assertIn('PICK_EXTRA_MAX: "0"', p)


if __name__ == "__main__":
    unittest.main()
