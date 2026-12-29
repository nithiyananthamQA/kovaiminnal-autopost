"""owner 29 Dec 2026 (Kovai RN-1030): not 'குற்றவாளி' before a verdict; what an arrested person did is the police's word"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research_free"))
import accused      # noqa: E402


def run(script, head="", art="", **sp):
    return accused.fix({"tamil_headline": head, "reel_script": script, "caption": script, "slides_spec": sp}, art)


class Accused(unittest.TestCase):

    def test_rn1030(self):
        d = run("ஆத்திரமடைந்த சஞ்சய், சுவாதியை கொலை செய்தார். போலீசார் அவரை கைது செய்தனர்.", "சுவாதி வழக்கு: குற்றவாளியின் பெற்றோர் மாற்றம்", hl1="குற்றவாளி சஞ்சய்")
        self.assertEqual(d["tamil_headline"], "சுவாதி வழக்கு: குற்றம் சாட்டப்பட்டவரின் பெற்றோர் மாற்றம்")
        self.assertEqual(d["reel_script"], "ஆத்திரமடைந்த சஞ்சய், சுவாதியை கொலை செய்ததாக போலீசார் தெரிவித்தனர். போலீசார் அவரை கைது செய்தனர்.")
        self.assertEqual(d["caption"], d["reel_script"])
        self.assertEqual(d["slides_spec"]["hl1"], "கைதானவர் சஞ்சய்")

    def test_second_act_is_worded_differently(self):
        s = run("அவர் மனைவியை வெட்டினார். மகனையும் வெட்டினார். போலீசார் கைது செய்தனர்.")["reel_script"]
        self.assertEqual(s, "அவர் மனைவியை வெட்டியதாக போலீசார் தெரிவித்தனர். மகனையும் வெட்டியதாகக் கூறப்படுகிறது. போலீசார் கைது செய்தனர்.")

    def test_verdict_is_left_alone(self):
        for s in ("குற்றவாளி ராஜனுக்கு ஆயுள் தண்டனை விதிக்கப்பட்டது. அவர் மனைவியை கொலை செய்தார். போலீசார் கைது செய்தனர்.",
                  "இருவரும் குற்றவாளிகள் என தீர்ப்பளிக்கப்பட்டது. அவர் கொலை செய்தார். போலீசார் வழக்கு பதிந்தனர்."):
            self.assertEqual(run(s)["reel_script"], s)
        self.assertIn("குற்றம் சாட்டப்பட்டவருக்கு", run("குற்றவாளிக்கு மரண தண்டனை வழங்க வேண்டும் என மக்கள் கோரினர்.")["reel_script"])      # a demand is no verdict

    def test_left_alone(self):
        for s in ("காங்கிரஸ் தலைவர் அரசைக் கடுமையாகத் தாக்கினார்.", "தாமதத்தால் குற்றவாளிகள் தப்பிக்கின்றனர்.", "16 சரித்திரப் பதிவேடு குற்றவாளிகள் கைது செய்யப்பட்டனர்.",
                  "குற்றவாளியைக் கண்டறிய 7 தனிப்படைகள் அமைக்கப்பட்டன."):
            self.assertEqual(run(s)["reel_script"], s)

    def test_many(self):
        self.assertEqual(run("", "3 குற்றவாளிகள் கைது")["tamil_headline"], "3 பேர் கைது")

    def test_party_clash(self):
        self.assertIn("தாக்கியதாகக் கூறப்படுகிறது", run("மணி என்பவரை அ ம மு க வினர் தாக்கினர். போலீசார் வழக்கு பதிந்தனர்.")["reel_script"])


if __name__ == "__main__":
    unittest.main()
