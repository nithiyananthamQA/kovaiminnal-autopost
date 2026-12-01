"""1 Dec (Madurai's first day): the same power cut from three papers went out twice, 7 minutes apart - the job's notices count as ticked"""
import os, sys, unittest
from pathlib import Path
from unittest import mock
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "poster"), str(R / "research_free")]
for k in ("BRIDGE_URL", "BRIDGE_KEY", "CLOUDINARY_CLOUD", "CLOUDINARY_PRESET"):
    os.environ.setdefault(k, "x")
import freshness
import post

OUT = {"story_id": "RN-7", "headline_ta": "நாளை (டிச. 2) மின்தடை", "reel_script": "A", "researched": "01 Dec 2026, 12:23", "post_status": "Posted"}
NEW = {"story_id": "RN-8", "headline_ta": "மதுரையில் நாளை (டிசம்பர் 2) மின்தடை", "reel_script": "B", "published": "2026-12-01T11:35:42+05:30", "post_to": "x"}


class CutRepeat(unittest.TestCase):
    def why(self, rows, on=True, same=True, ig=(), recent=True):
        with mock.patch.dict(post.CONFIG, {"posting": {"cut_repeat_check": on}}), mock.patch.object(post, "ALL_ROWS", rows), \
                mock.patch.object(post, "RECENT_OK", [recent]), mock.patch.object(post, "ig_recent", lambda p: list(ig)), mock.patch.object(post, "pages_of", lambda r: ["p"]), \
                mock.patch.object(freshness, "same_power_cut", lambda *a: False), mock.patch.object(freshness, "same_cut_areas", lambda *a: same):
            return post.cut_repeat(NEW)

    def test_posted_row(self):
        self.assertIn("duplicate of RN-7", self.why([OUT, NEW]))

    def test_waiting_row_is_not_out(self):
        self.assertEqual(self.why([dict(OUT, post_status="Queued"), NEW]), "")

    def test_instagram_itself(self):
        self.assertIn("Instagram", self.why([NEW], ig=[("2026-12-01T07:00:33+0000", "⚡ நாளை (டிச. 2) மின்தடை\n\nசெக்கானூரணி")]))

    def test_never_blind(self):
        self.assertIn("waits", self.why([NEW], recent=False))
        self.assertIn("Instagram", self.why([NEW], recent=False, ig=[("2026-12-01T07:00:33+0000", "நாளை (டிச. 2) மின்தடை")]))      # Instagram's own captions are enough
        self.assertEqual(self.why([NEW], recent=False, same=False, ig=[("2026-12-01T07:00:33+0000", "நாளை (டிச. 2) மின்தடை")]), "")

    def test_another_cut_goes_out(self):
        self.assertEqual(self.why([OUT, NEW], same=False), "")

    def test_off_on_every_other_page(self):
        self.assertEqual(self.why([OUT, NEW], on=False), "")

    def test_ticked_does_not_open_the_door(self):
        with mock.patch.object(post, "owner_picked", lambda r: True), mock.patch.object(post, "cut_repeat", lambda r: "duplicate of RN-7"), \
                mock.patch.object(post, "power_cut_notice_over", lambda r: ""), mock.patch.object(post, "power_cut_row_over", lambda r: ""), mock.patch.object(post, "is_ready_reel", lambda r: True):
            self.assertEqual(post._skip_reason_base(dict(NEW)), "duplicate of RN-7")

    def test_gap(self):
        with mock.patch.object(post, "pages_of", lambda r: ["p"]), mock.patch.object(post, "minutes_since_last_post", lambda p: 7.0):
            with mock.patch.dict(post.CONFIG, {"posting": {"urgent_gap_min": 60}}):
                self.assertEqual(post.urgent_gap(NEW), 53.0)
            with mock.patch.dict(post.CONFIG, {"posting": {}}):
                self.assertEqual(post.urgent_gap(NEW), 0)
        with mock.patch.object(post, "pages_of", lambda r: ["p"]), mock.patch.object(post, "minutes_since_last_post", lambda p: 1e9), mock.patch.dict(post.CONFIG, {"posting": {"urgent_gap_min": 60}}):
            self.assertEqual(post.urgent_gap(NEW), 0)

    def test_verify_knows_a_stopped_repeat_and_the_gap(self):
        import powercut
        with mock.patch.object(post, "skip_reason", lambda r: "duplicate of RN-7" if post.ALL_ROWS == [OUT] else ""), mock.patch.object(post, "_ig_dup_for_check", lambda r, p: ""):
            old = post.ALL_ROWS
            try:
                powercut._know([OUT])
                self.assertEqual(powercut._never_posted(NEW), "duplicate of RN-7")
            finally:
                post.ALL_ROWS = old
        with mock.patch.object(post, "urgent_gap", lambda r: 12.0):
            self.assertEqual(powercut._gap_left(NEW), 12.0)
        self.assertEqual(powercut._gap_left(None), 0)


if __name__ == "__main__":
    unittest.main()
