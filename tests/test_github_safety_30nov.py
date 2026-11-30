"""owner 30 Nov ("mainly ensure github safety"): 29 Nov Kovai had 260 posting runs, 46 made a reel; the pick job slept 143 minutes on a GitHub
machine. The next posting check starts only when something can really post (post.py next_check); no pick job waits. No network."""
import datetime, sys, unittest
from pathlib import Path
import yaml
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "poster"))
import post      # noqa: E402

PT = {"prime_time": {"enabled": True, "windows": [["06:00", "12:00"], ["15:00", "21:00"]]}}
at = lambda h, m=0, d=29: datetime.datetime(2026, 11, d, h, m, tzinfo=post.IST)


class NextCheck(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(post, "CONFIG", PT)
        p.start()
        self.addCleanup(p.stop)

    def test_stories_that_cannot_post_start_no_run(self):
        """'ready to post: 2', both already on Instagram / at the limit: it restarted the check every 6 minutes all night"""
        self.assertIsNone(post.next_check(False, [], 0, 12, at(2)))

    def test_gap(self):
        self.assertEqual(post.next_check(False, [2.0], 0, 12, at(8)), 615)
        self.assertEqual(post.next_check(False, [11.9, 3], 0, 12, at(8)), 60)
        self.assertEqual(post.next_check(True, [0], 0, 12, at(8)), 735)

    def test_window(self):
        self.assertEqual(post.next_check(False, [], 1, 12, at(14, 7)), 53 * 60 + 5)      # exactly when 15:00 opens
        self.assertIsNone(post.next_check(False, [], 1, 12, at(12, 30)))      # further away: the hourly run
        self.assertIsNone(post.next_check(False, [], 1, 12, at(21, 30)))
        self.assertEqual(post.prime_open_in(at(23, 0)), 7 * 3600)
        self.assertEqual(post.prime_open_in(at(8, 0)), 0)

    def test_the_timer_takes_every_answer(self):
        for h in range(24):
            for m in (0, 7, 31, 59):
                for args in ((True, [], 0), (False, [1], 0), (False, [], 1), (True, [5], 2)):
                    s = post.next_check(*args, 12, at(h, m))
                    self.assertTrue(s is None or 60 <= s <= 3600, (h, m, args, s))      # the Worker's limits

    def test_a_day(self):
        """28 news like 29 Nov (rounds write 4-7 at 01/05/09/13/17/21), 2 stories that can never post: every news goes out in its window,
        12 minutes apart, with under 110 runs (it was 260)"""
        waiting, last, posted, runs = 0, None, [], 0
        t, nxt = at(0, 0), None
        rounds = {1: 4, 5: 7, 9: 5, 13: 4, 17: 4, 21: 4}
        while t < at(0, 0, 30) + datetime.timedelta(hours=7):
            if t.minute == 40 and t.hour in rounds and t.day == 29:
                waiting += rounds[t.hour]
            if t.minute == 7 or (nxt and t >= nxt):
                nxt = None
                runs += t.day == 29
                primes, gaps, post_now = 0, [], False
                if waiting and post.prime_open_in(t):
                    primes = waiting
                elif waiting:
                    m = 1e9 if last is None else (t - last).total_seconds() / 60
                    if m >= 12:
                        post_now, last = True, t
                        posted.append(t)
                        waiting -= 1
                        gaps = [0] * waiting
                    else:
                        gaps = [m] * waiting
                s = post.next_check(post_now, gaps, primes, 12, t)
                if s:
                    nxt = t + datetime.timedelta(seconds=s)
            t += datetime.timedelta(minutes=1)
        self.assertEqual((waiting, len(posted)), (0, 28))
        self.assertTrue(all(post.prime_open_in(p) == 0 for p in posted))
        self.assertTrue(all((b - a).total_seconds() >= 720 for a, b in zip(posted, posted[1:])))
        self.assertTrue(any(p.hour == 6 and p.minute <= 1 for p in posted) and any(p.hour == 15 and p.minute <= 1 for p in posted))
        self.assertLess(runs, 110)


class Workflows(unittest.TestCase):
    def test_no_pick_job_waits(self):
        wf = (ROOT / ".github/workflows/pick.yml").read_text(encoding="utf-8")
        steps = yaml.safe_load(wf)["jobs"]["pick"]["steps"]
        names = [s.get("name") or "" for s in steps]
        first = next(i for i, n in enumerate(names) if n.startswith("Was every news of the LAST round posted"))
        self.assertLess(first, next(i for i, n in enumerate(names) if n.startswith("Collect and e-mail the list")))      # before the new round
        self.assertTrue(any(n.startswith("Fail loudly if news of the LAST round") for n in names))      # still never unnoticed
        self.assertNotIn("sleep 300\n          done\n          python -u research_free/pick.py verify", wf)

    def test_posting_chain_uses_the_answer(self):
        wf = (ROOT / ".github/workflows/post.yml").read_text(encoding="utf-8")
        yaml.safe_load(wf)
        self.assertIn("next check in [0-9]+", wf)
        self.assertNotIn('if [ "${n:-0}" -gt 0 ]', wf)
        self.assertIn("no GitHub machine sleeps", wf)


if __name__ == "__main__":
    unittest.main()
