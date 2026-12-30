"""owner 30 Dec 2026: when the AI writers fail, a power cut is written by code from the notice - or not at all, never with a guess"""
import datetime, os, sys, unittest
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "poster"), str(R / "research_free")]
for k in ("BRIDGE_URL", "BRIDGE_KEY", "CLOUDINARY_CLOUD", "CLOUDINARY_PRESET"):
    os.environ.setdefault(k, "x")
import allnews
import collect
import cut_code
import cutsame

OWN = allnews.OWN_NAMES[0]
TODAY = datetime.date(2026, 12, 18)
A1 = "மேலூர், டி.எம்.நகர், ராமநாதபுரம், பாரதி காலனி (ஒரு பகுதி)"
A2 = "கீழூர், மணியகாரம்பாளையம், ஜோதி நகர்"
TEXT = (f"{OWN} மாவட்டத்தில் நாளை (டிசம்பர் 19, 2026) பராமரிப்புப் பணிகள் நடைபெற உள்ளதால், காலை 10 மணி முதல் பிற்பகல் 3 மணி வரை மின்சாரம் தடை செய்யப்படும். "
        f"மின் விநியோகம் தடைப்படும் பகுதிகள் மேலூர் துணை மின்நிலையம் {A1}. கீழூர் துணை மின் நிலையம் {A2}. மின்தடை நேரத்தில் செய்ய வேண்டியவை மொபைல் சார்ஜ் செய்யுங்கள்.")


def art(text=TEXT, title=f"{OWN} மாவட்டத்தில் நாளை (19-12-2026) மின்தடை"):
    return {"title": title, "text": text, "published": "2026-12-18T06:42:15+05:30", "url": "https://a/1"}


class Write(unittest.TestCase):
    def test_every_area_day_and_time(self):
        d = cut_code.build(art(), TODAY)
        self.assertIsNotNone(d, cut_code.LAST_WHY)
        for x in (A1 + ", " + A2).split(", "):
            self.assertIn(x, d["caption"])
            self.assertIn(x, d["reel_script"])
        for k in ("tamil_headline", "caption", "reel_script"):
            self.assertIn("டிசம்பர் 19", d[k])
            self.assertIn("காலை 10", d[k])
            self.assertIn("பிற்பகல் 3", d[k])
        self.assertTrue(cutsame.is_cut(d["tamil_headline"]))
        self.assertNotIn("மொபைல் சார்ஜ் செய்யுங்கள்", d["caption"])

    def test_never_a_guess(self):
        no = lambda t, **k: self.assertIsNone(cut_code.build(art(t, **k), TODAY), cut_code.LAST_WHY)
        no(TEXT.replace("(டிசம்பர் 19, 2026)", ""), title=f"{OWN} மாவட்டத்தில் நாளை மின்தடை")      # no printed date
        no(TEXT.replace("ஜோதி நகர்.", "ஜோதி நகர். மாலை 4 மணி முதல் மாலை 6 மணி வரை"))      # two windows
        no(TEXT.replace("காலை 10 மணி முதல் பிற்பகல் 3 மணி வரை", ""))      # no time
        no(TEXT.replace("கீழூர், மணி", "24 மணி நேரமும் குடிநீர் வழங்கும் திட்டம், மணி"))      # an item that is no area
        no(TEXT.replace(A2, "விவரம் பின்னர் வெளியாகும்"))      # one substation not read: nothing, not half a list
        no(TEXT.replace("மேலூர் துணை மின்நிலையம் " + A1, "மேலூர் துணை மின்நிலையம் 24 மணி நேரமும் குடிநீர் வழங்கும் திட்டம், " + A1))      # the first one (8 Dec)
        no(TEXT.replace("19", "18"), title=f"{OWN} மாவட்டத்தில் இன்று (18-12-2026) மின்தடை")      # not ahead
        no(TEXT, title=f"{OWN} மாவட்டத்தில் நாளை (19-12-2026) மின்தடை ரத்து")
        no(TEXT, title="அரியலூரில் நாளை (19-12-2026) மின்தடை")      # another district
        no(TEXT + " அரியலூர் மாவட்டத்தில் மின்தடை பகுதிகள்: அ, ஆ")

    def test_windows(self):
        self.assertEqual(cut_code.windows("காலை 9 முதல் மாலை 5 மணி வரை"), {(540, 1020)})
        self.assertEqual(cut_code.windows("காலை 9.30 மணி முதல் 2 மணி வரை"), {(570, 840)})
        self.assertEqual(cut_code.clock(720), "மதியம் 12")


class OnlyWhenTheAiFails(unittest.TestCase):
    def test_rescue(self):
        good = ({"tamil_headline": "a", "scenes": ["s"], "caption": "c", "reel_script": "r", "slides_spec": {}}, "model", [], 1)
        self.assertEqual(cut_code.rescue(art(), good), (good, None))      # the AI's story stays
        err = RuntimeError("no usable answer")
        self.assertEqual(cut_code.rescue(art(title="பேருந்து மோதி விபத்து"), err, lambda m: None), (err, None))      # other news is never written by code
        self.assertTrue(cut_code.failed(err))
        self.assertTrue(cut_code.failed(({"tamil_headline": "a"}, "m", [], 1)))      # 'bad draft: scenes' (16 Dec)

    def test_filed_like_any_story(self):
        d = cut_code.build(art(), TODAY)
        spec = d["slides_spec"]
        self.assertEqual((spec["v"], spec["cat"]), (3, "மின் தடை"))
        self.assertTrue(all(len(x) <= 80 for s in spec["slides"] for x in s["lines"]))


if __name__ == "__main__":
    unittest.main()
