"""owner 4 Dec: Kovai RN-553 (the 5 Dec cut of many areas - the kind of reel that reached 69k-159k views) was skipped as 'already on
Instagram' because the 3 Dec post (the 4 Dec cut) had almost the same headline. Two notices that print different cut days are two
cuts; the same cut is still one news."""
import datetime
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "poster"))
import freshness      # noqa: E402

OLD = "⚡ கோவையில் நாளை (டிசம்பர் 4) மின்தடை: காலை 10 – பிற்பகல் 3 மணி வரை"
NEW = "கோவை மாவட்டத்தில் நாளை (05-12-2026) மின்தடை: பல்வேறு பகுதிகளில் காலை 10 முதல் பிற்பகல் 3 மணி வரை"
TS = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")      # "filed just now": a fixed day made these tests fail once it was 3 days old


class OtherDay(unittest.TestCase):

    def test_other_printed_day_is_new_news(self):
        assert not freshness.similar(OLD[:len(NEW) + 8], NEW, 0.62, TS)
        assert freshness.different_power_cut(OLD, NEW, TS)

    def test_same_printed_day_still_one_news(self):
        again = "⚡ கோவையில் நாளை (டிசம்பர் 4) மின்தடை: காலை 10 முதல் பிற்பகல் 3 மணி வரை"
        assert freshness.similar(OLD[:len(again) + 8], again, 0.62, TS)

    def test_same_cut_other_date_format_still_one_news(self):
        again = "கோவையில் நாளை (04-12-2026) மின்தடை: காலை 10 – பிற்பகல் 3 மணி வரை"
        assert not freshness.different_power_cut(OLD, again, TS)
