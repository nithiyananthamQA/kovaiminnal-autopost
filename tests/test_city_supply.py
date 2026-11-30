"""tools/city_supply.py: the district comes from the paper's own address and only real notices are counted (no network)"""
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import city_supply as C      # noqa: E402


class Supply(unittest.TestCase):
    def test_district_is_the_papers_address(self):
        for u, k in (("https://www.dinamani.com/thiruvallur/2026/Nov/23/x", "tiruvallur"),
                     ("https://www.dinamani.com/all-editions/edition-thirunelveli/tuticorin/2026/Nov/23/x", "thoothukudi"),
                     ("https://www.dinamani.com/all-editions/edition-trichy/tanjore/2026/Nov/23/x", "thanjavur"),
                     ("https://www.dinamalar.com/news/tamil-nadu-district-news-kancheepuram/tomorrow-power-outage/4385000", "kanchipuram"),
                     ("https://www.dinamalar.com/news/tamil-nadu-district-news-madurai/power-outage-today-nov-20/1", "madurai"),
                     ("https://www.dinamalar.com/news/latest-tamil-news/power-cut/1", None)):
            self.assertEqual(C.district_of(u)[0], k, u)

    def test_only_notices(self):
        for s in ("நாளைய-மின்தடை-பாப்பரம்பாக்கம்", "திருச்செந்தூரில்-நவ-26இல்-மின்-நிறுத்தம்", "tomorrow-power-outage-thiruvallur", "power-cut-in-kochadai-area-tomorrow"):
            self.assertTrue(C.is_notice(s), s)
        for s in ("officials-disconnect-power-supply-misusing-collectors-name-petition", "people-protest-power-cut", "electricity-pole-damaged",
                  "measures-taken-to-ensure-uninterrupted-power-supply-on-diwali", "சாலை-மறியல்-மின்தடை"):
            self.assertFalse(C.is_notice(s), s)

    def test_place_names(self):
        got = C.place_names("மேலூா், செக்கானூரணி, தெற்கு வெளி வீதி, காந்தி நகா், காலை 9 மணி முதல், பாலமேடு.")
        self.assertEqual(got, {"மேலூர்", "செக்கானூரணி", "பாலமேடு"})


if __name__ == "__main__":
    unittest.main()
