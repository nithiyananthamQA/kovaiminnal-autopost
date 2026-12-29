"""owner 29 Dec 2026: 'தொகை' (money) and 'நேரம்' (time) only for real money and time, not for letters inside a place or a person's name"""
import re
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "reel" / "reel4.py").read_text(encoding="utf-8")
ns = {"re": re}
exec(src[src.index("KINDS = ["):src.index("def accent_for")] + src[src.index("def card_for"):src.index("def phrases")], ns)      # no playwright needed


class Labels(unittest.TestCase):
    def label(self, t):
        return ns["card_for"](t)["label"]

    def test_names_are_not_money_or_time(self):
        for t in ("ஓடையகுளம் பேரூராட்சி, மக்கள் சக்தி நகரில் மனு", "பேரூர் போலீசார் வழக்குப்பதிவு செய்தனர்", "இந்த ரயில் கரூர் ரயில் நிலையத்தில் நிறுத்தப்படும்", "கோவை நகருக்கு தினமும் 25 கோடி லிட்டர் தண்ணீர்",
                  "2.60 லட்சம்க்கும் அதிகமான விவசாயிகள் மாறியுள்ளனர்", "வேலுமணி முக்கியப் பொறுப்பாளராக இருந்தவர் என்றார்", "உருமாணம்பாளையம், சுப்பிரமணியம்பாளையம்", "மணிக்கு 160 கி.மீ. வேகத்தில் ரயில் இயக்க வசதி"):
            self.assertNotIn(self.label(t), ("தொகை", "நேரம்"), t)

    def test_real_money_and_time(self):
        for t in ("சேதமான பொருள்கள் ரூ.1 லட்சம் மதிப்புடையவை", "₹500 அபராதம்", "5 லட்சம் மதிப்பீட்டில் வீடு", "20 ஆயிரம் ரூபாய் கொடுத்தார்", "ரூ. 80 கோடி ஒதுக்கீடு"):
            self.assertEqual(self.label(t), "தொகை", t)
        for t in ("காலை 9 மணி முதல் மாலை 5 மணி வரை", "இரவு 11.55 மணிக்கு புறப்படும்", "நேரம்: காலை 10"):
            self.assertEqual(self.label(t), "நேரம்", t)

    def test_how_many_needs_a_number(self):
        self.assertNotEqual(self.label("இணைப்பு வழங்கினால் குடிநீர் தட்டுப்பாடு ஏற்படும் என மக்கள்"), "எத்தனை பேர்")
        self.assertEqual(self.label("மேலும் 6 பேர் நீக்கம்"), "எத்தனை பேர்")


if __name__ == "__main__":
    unittest.main()
