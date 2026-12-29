"""owner 29 Dec 2026: the short power-cut reel never loses a place; not read safely = None (the full reel)"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "reel"))
import cutreel as C      # noqa: E402
SPEC = {"cat": "மின் தடை", "mini": "கோவையில் நாளை மின்தடை", "hook": ["", ""], "full_text": "📍 ஒன்னிபாளையம், காட்டம்பட்டி, புத்தூர், வடவள்ளி"}
FIRST = "இருகூர் பகுதியில் நாளை, டிசம்பர் 30ஆம் தேதி, காலை 10 மணி முதல் பிற்பகல் 3 மணி வரை மின்தடை."
TWELVE = "குப்பேபாளையம் துணை மின் நிலையத்தின் கீழ் வரும் ஒன்னிபாளையம், காட்டம்பட்டி, புத்தூர், வடவள்ளி, சூலூர், பாரதி நகர், நேரு நகர், சிட்ரா, அரசூர், மோகனூர், இடிகரை மற்றும் நவக்கரை ஆகிய பகுதிகளில் மின்தடை இருக்கும்."


def go(*says, spec=SPEC):
    return C.compose(spec, [{"say": s} for s in says])


class CutReel(unittest.TestCase):

    def test_short_voice_every_area_on_screen(self):
        sents, areas = go(FIRST, "மாதாந்திர பராமரிப்புப் பணிகள் நடைபெறுகின்றன.", TWELVE, "மின்தடை நேரத்தில் லிஃப்ட் பயன்படுத்தாதீர்கள்.")
        self.assertEqual(len(areas), 12)
        self.assertEqual((areas[0], areas[-1]), ("ஒன்னிபாளையம்", "நவக்கரை"))
        voice = " ".join(s["say"] for s in sents)
        self.assertTrue(voice.startswith(FIRST) and "உள்ளிட்ட 12 பகுதிகளில்" in voice and "லிஃப்ட்" not in voice)
        self.assertEqual([a for p in C.pages(areas) for a in p], areas)

    def test_one_place_in_its_own_sentence(self):
        _, areas = go(FIRST, TWELVE, "செல்வபுரம் ஒரு பகுதியிலும் மின்தடை இருக்கும்.")
        self.assertEqual(areas[-1], "செல்வபுரம் (ஒரு பகுதி)")

    def test_a_place_that_cannot_be_read_keeps_the_full_reel(self):
        self.assertIsNone(go(FIRST, TWELVE, "கவுண்டம்பாளையம் சாலையில் உள்ள கடைகளுக்கும் இது பொருந்தும்."))

    def test_another_time_is_still_spoken(self):
        sents, _ = go(FIRST, TWELVE, "இருகூர் பகுதியில் மட்டும் மாலை 5 மணி வரை நீடிக்கும்.")
        self.assertIn("மாலை 5 மணி", " ".join(s["say"] for s in sents))

    def test_other_news_and_cancelled_cuts(self):
        self.assertIsNone(go(FIRST, TWELVE, "நன்றி.", spec={"cat": "மழை", "mini": "கோவையில் மழை"}))
        self.assertIsNone(go(FIRST, TWELVE, "நன்றி.", spec={"cat": "மின் தடை", "mini": "நாளைய மின்தடை ரத்து"}))

    def test_the_screen_shows_the_full_list_of_the_caption(self):
        full = "📍 பகுதிகள்: ஒன்னிபாளையம், காட்டம்பட்டி, புத்தூர், வடவள்ளி, சூலூர், பாரதி நகர், நேரு நகர், சிட்ரா, அரசூர், மோகனூர், இடிகரை, நவக்கரை, நவாவூர்"
        sents, areas = go(FIRST, TWELVE, "நன்றி.", spec=dict(SPEC, full_text=full))
        self.assertEqual((len(areas), areas[-1]), (13, "நவாவூர்"))
        self.assertIn("13 பகுதிகளில்", " ".join(s["say"] for s in sents))

    def test_caption_and_script_that_do_not_agree(self):
        for extra in ("நவாவூர்", "ஹோப்ஸ்"):
            self.assertIsNone(go(FIRST, TWELVE, "நன்றி.", spec=dict(SPEC, full_text=f"📍 ஒன்னிபாளையம், காட்டம்பட்டி, {extra}, வடவள்ளி")))
        self.assertIsNone(go(FIRST, TWELVE, "நன்றி.", spec=dict(SPEC, full_text="")))

    def test_two_different_days(self):
        self.assertIsNone(go(FIRST, TWELVE, "நன்றி.", spec=dict(SPEC, hook=["டிச.31 மின்தடை", ""])))

    def test_cover(self):
        s = [{"say": "இருகூர், சூலூர் உள்ளிட்ட பகுதிகளில் நாளை, டிசம்பர் 23ஆம் தேதி, மின்தடை."}]
        a = ["இருகூர்", "சூலூர்", "அரசூர்", "நவக்கரை"]
        clock = "காலை 10 – மதியம் 3 மணி"
        self.assertEqual(C.heading({"hook": ["கோவையில் மின் தடை: பல பகுதிகள்", clock]}, s, a)[0], ["இருகூர், சூலூர் மின்தடை", "டிச. 23 • " + clock])
        named = ["உக்கடத்தில் நாளை மின்தடை", clock]
        self.assertEqual(C.heading({"hook": named}, s, a), (named, "டிச. 23 • " + clock))
        dated = ["கோவை மாவட்டத்தில் மின்தடை", "23-12-2026 அன்று"]
        self.assertEqual(C.heading({"hook": dated, "mini": "m"}, s, a), (dated, "m"))


if __name__ == "__main__":
    unittest.main()
