"""owner 29 Dec: "you speak school as college" (Kovai RN-1007) and "you post yesterday's news as today" (Kovai 17, 19, 28 Dec, Chennai 17 Dec)"""
import datetime
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "poster"), str(ROOT / "research_free")]
import daydate      # noqa: E402
import run      # noqa: E402
import validate      # noqa: E402

D16, D28 = datetime.date(2026, 12, 16), datetime.date(2026, 12, 28)


class PlainDay(unittest.TestCase):
    def test_dated_today(self):
        self.assertEqual(daydate.plain("அலுவலகம் முன்பு, இன்று (டிசம்பர் 16) ஆர்ப்பாட்டம் நடத்தினர்.", D16), "அலுவலகம் முன்பு, டிசம்பர் 16 அன்று ஆர்ப்பாட்டம் நடத்தினர்.")
        self.assertEqual(daydate.plain("விழா இன்று டிசம்பர் 27ஆம் தேதி கொண்டாடப்பட்டது.", D28), "விழா டிசம்பர் 27ஆம் தேதி கொண்டாடப்பட்டது.")

    def test_bare_words(self):
        self.assertEqual(daydate.plain("இன்று நடந்தது. நேற்று கைது.", D16), "டிசம்பர் 16 அன்று நடந்தது. டிசம்பர் 15 அன்று கைது.")
        self.assertEqual(daydate.plain("இன்று காலை 9 மணிக்கு", D16), "டிசம்பர் 16 காலை 9 மணிக்கு")
        self.assertEqual(daydate.plain("இன்று முதல்", D16), "டிசம்பர் 16 முதல்")

    def test_other_words_stay(self):
        for t in ("இன்றைய விலை", "நேற்று முன்தினம் நடந்தது", "நாளை (டிசம்பர் 17) நடக்கும்", "எம்ஜிஆர் நினைவு நாளை முன்னிட்டு"):
            self.assertEqual(daydate.plain(t, D16), t)

    def test_counted_from_the_printed_day(self):
        art = {"title": "கண்காட்சி", "text": "நேற்று நடந்தது", "published": "2026-12-27"}
        self.assertEqual(daydate.plain("நேற்று நடந்தது", D28, art), "டிசம்பர் 26 அன்று நடந்தது")

    def test_screen_limit(self):
        self.assertEqual(daydate.plain("இன்று விழா", D16, None, 18), "டிச.16 விழா")
        self.assertLessEqual(len(daydate.plain("இன்று நடந்த பெரிய விழா", D16, None, 23)), 23)

    def test_a_power_cut_and_the_headline_keep_their_words(self):
        cut = {"tamil_headline": "கோவையில் இன்று மின்தடை", "reel_script": "இன்று மின்தடை.", "caption": "இன்று மின்தடை"}
        self.assertIn("இன்று", daydate.add_dates(dict(cut), D16)["reel_script"])
        news = daydate.add_dates({"tamil_headline": "இன்று விழா", "reel_script": "இன்று விழா நடந்தது.", "caption": "இன்று விழா"}, D16)
        self.assertEqual((news["tamil_headline"], "இன்று" in news["reel_script"] + news["caption"]), ("இன்று விழா", False))

    def test_yesterday_told_as_today_is_held(self):
        d = {"tamil_headline": "பவள விழா", "reel_script": "விழா இன்று கொண்டாடப்பட்டது.", "caption": "", "slides_spec": {}}
        art = {"title": "விழா", "text": "நிறைவு நாளான நேற்று விழா நடத்தப்பட்டது.", "published": "2026-12-27"}
        got = run.day_problems(d, art)
        self.assertTrue(got and "wrong" in got[0] and "டிசம்பர் 26" in got[0], got)
        self.assertEqual(run.day_problems(d, dict(art, text="இன்று விழா நடந்தது. நேற்று ஊர்வலம்.")), [])


class Institution(unittest.TestCase):
    ART = "தொண்டாமுத்தூர் அரசு ஆண்கள் மேல்நிலைப்பள்ளியின் பவள விழா நடந்தது."

    def d(self, t):
        return {"tamil_headline": t, "reel_script": t, "caption": t, "slides_spec": {}}

    def test_school_is_not_a_college(self):
        got = validate.institution_problems(self.d("தொண்டாமுத்தூர் அரசு கலை அறிவியல் கல்லூரியின் பவள விழா"), self.ART)
        self.assertEqual(len(got), 1)
        self.assertIn("wrong", got[0])      # poster/post.py news_hold holds a draft on this word
        self.assertEqual(validate.institution_problems(self.d("அரசுப் பள்ளியின் பவள விழா"), self.ART), [])

    def test_the_papers_headline_wins_over_its_text(self):
        """the real case: Dinamalar's title says school, its first line college"""
        d = self.d("தொண்டாமுத்தூர் அரசு கல்லூரியில் பவள விழா")
        self.assertIn("wrong", validate.title_institution_problems(d, "தொண்டாமுத்தூர் பள்ளியில் பவள விழா")[0])
        self.assertEqual(validate.title_institution_problems(d, "அரசு கல்லுாரியில் பவள விழா"), [])
        self.assertEqual(validate.title_institution_problems(d, "தொண்டாமுத்தூரில் பவள விழா"), [])
        self.assertEqual(validate.title_institution_problems(self.d("பள்ளி, கல்லூரிகளுக்கு விடுமுறை"), "பள்ளிகளுக்கு விடுமுறை"), [])

    def test_hidden_characters_and_treatment(self):
        """Chennai RN-820 (Hindu Tamil prints zero-width characters inside words) and RN-909 ('treatment' names no hospital)"""
        self.assertEqual(validate.institution_problems(self.d("நேவல் மருத்துவமனை சாலை"), "நேவல் மருத்\u200bது\u200bவ\u200bமனை சாலை"), [])
        self.assertEqual(validate.institution_problems(self.d("காயமடைந்தவர்களுக்கு சிகிச்சை"), "10 பேர் காயம்"), [])
        self.assertEqual(validate.title_institution_problems(self.d("அரசு கல்லூரியில் விழா"), "அரசு கல்\u200bலூரியில் விழா"), [])
        d = {"tamil_headline": "", "reel_script": "விழா இன்று நடந்தது.", "caption": "", "slides_spec": {}}
        self.assertTrue(daydate.past_day_wrong(d, {"title": "", "text": "விழா நேற்\u200bறு நடந்தது.", "published": "2026-12-27"}))

    def test_old_print_and_places(self):
        self.assertEqual(validate.institution_problems(self.d("அரசு கல்லூரியில் விழா"), "அரசு கல்லுாரியில் விழா"), [])
        self.assertEqual(validate.institution_problems(self.d("பள்ளிப்பாளையத்தில் விபத்து, பள்ளிவாசல் அருகே"), "விபத்து நடந்தது"), [])


if __name__ == "__main__":
    unittest.main()
