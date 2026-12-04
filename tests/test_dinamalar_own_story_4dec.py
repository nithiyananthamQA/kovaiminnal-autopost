"""owner 4 Dec: since 3 Dec Dinamalar keeps a story's own text in detailnews.detailpage[newsid].descriptions; "newsdescription" now
belongs to OTHER stories (trending cards). Kovai RN-545 ('new MEMU train', Kinathukadavu) was written and posted as the Delhi Olympic
association news, RN-544 / RN-547 / RN-555 the same way. The text must be the link's own story."""
import sys
import unittest
from pathlib import Path
from unittest import mock
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research_free"))
import sources      # noqa: E402

PAGE = (ROOT / "tests" / "data" / "dinamalar_4393683.txt").read_text(encoding="utf-8")
URL = "https://www.dinamalar.com/news/tamil-nadu-district-news-coimbatore/passenger-expectation-for-new-memu-train/4393683"


class OwnStory(unittest.TestCase):

    def test_text_is_the_links_own_story(self):
        with mock.patch.object(sources, "_get", return_value=PAGE):
            a = sources.article(URL)
        self.assertIn("மெமு", a["title"])
        self.assertIn("கிணத்துக்கடவு", a["text"])
        self.assertIn("பயணி", a["text"])
        self.assertNotIn("ஒலிம்பிக்", a["text"])      # the trending card (Delhi)
        self.assertNotIn("திருநெல்வேலி", a["text"])    # the other trending card

    def test_other_storys_newsdescription_is_never_taken(self):
        self.assertEqual(sources.json_field(PAGE, "newsdescription", "4393683"), "")
        self.assertTrue(sources.json_field(PAGE, "newsdescription"))      # without the id: the old behaviour

    def test_old_page_form_still_read(self):
        old = '{"newsid":4000001,"newstitle":"கோவையில் திருட்டு","newsdescription":"' + "கோவையில் நேற்று இரவு திருட்டு நடந்தது. " * 10 + '"}'
        with mock.patch.object(sources, "_get", return_value=old):
            a = sources.article("https://www.dinamalar.com/news/tamil-nadu-district-news-coimbatore/theft/4000001")
        self.assertIn("திருட்டு", a["text"])

    def test_foreign_fallback_text_dropped(self):
        self.assertFalse(sources.shares_title("புதிய மெமு ரயில் இயக்க பயணியர் எதிர்பார்ப்பு",
                                              "திருநெல்வேலி: தீயணைப்புத்துறை துணை இயக்குனர் அலுவலகத்தில் பணம் வைத்து லஞ்ச வழக்கில் சிக்க வைத்ததாக புகார்"))
        self.assertTrue(sources.shares_title("புதிய மெமு ரயில் இயக்க பயணியர் எதிர்பார்ப்பு", "கோவை – மதுரைக்கு புதிய ரயில் சேவை"))
