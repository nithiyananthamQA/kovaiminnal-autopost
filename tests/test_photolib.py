"""owner 29 Dec 2026: real photos only where they fit exactly; every doubt = AI picture; no repeats. python3 tests/test_photolib.py"""
import datetime, json, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "research_free")]
import photolib as P
P.STATE = Path(tempfile.mkdtemp()) / "used.json"
D = datetime.date(2026, 12, 29)


def ids(h, loc="கோவை", page="Kovai Minnal", used=(), day=D, **k):
    return [p["id"].replace("topic__", "") for p in P.candidates(dict(tamil_headline=h, location=loc, **k), page, day, list(used))]


# news that wrongly got a photo in the first test over past news: none may get one
for h, loc in [("வெள்ளலூர் பஸ் ஸ்டாண்டுக்கு ரூ.80 கோடியில் நிர்வாக அனுமதி", "வெள்ளலூர்"), ("விடுமுறைக்கு சென்ற வாகனங்கள் சென்னை நோக்கி அணிவகுப்பு", "சென்னை"),
               ("பொங்கலுக்கு 2 புதிய நெல் ரகங்கள் இறுதிப்பட்டியலில் தேர்வு", "கோவை"), ("கோவையில் வறண்ட வானிலை தொடரும்; அதிகாலையில் லேசான பனிமூட்டம்", "கோவை"),
               ("பருவமழை பொய்த்ததால் பள்ளிக்கரணையில் பறவைகள் வருகை குறைவு", "சென்னை"), ("காந்திபுரத்தில் ஈ.வெ.ரா. சிலையை மாற்றக் கோரி மனு", "காந்திபுரம், கோவை"),
               ("ஆழியாறு கவியருவி தற்காலிகமாக மூடல்", "ஆழியாறு, பொள்ளாச்சி"), ("மேட்டுப்பாளையம் சாலையில் ஒற்றை யானை: வாகன ஓட்டிகள் அச்சம்", "மேட்டுப்பாளையம்"),
               ("கோவையில் சாலைப் பணியாளர்கள் சங்கு ஊதி ஆர்ப்பாட்டம்", "கோவை"), ("கோவையில் குப்பை மின்சாரம், மறுசுழற்சி தண்ணீர் வழங்க பரிசீலனை", "கோவை"),
               ("கோவையில் அனுமதியற்ற குடிநீர், சுகாதாரப் பொருட்கள் பறிமுதல்", "கோவை"), ("கே.பி.ஆர். கல்லூரியில் பேராசிரியர் பயிற்சி முகாம்", "கோவை"),
               ("கோவை அரசு மருத்துவமனையில் 14 மாடி கட்டடம்: அரசு ஒப்புதல்", "கோவை"), ("அன்னூரில் புதிய பேரூராட்சி கட்டடம் பயன்பாட்டுக்கு வந்தது", "அன்னூர்"),
               ("ஜனப்பச்சத்திரம் – மேட்டுப்பாளையம் கூடுதல் பேருந்து கோரிக்கை", "ஜனப்பச்சத்திரம்"), ("பள்ளி மாணவிகள் பேண்ட் இசைப் போட்டியில் முதலிடம்", "கோவை"),
               ("வெங்கடகிரி அருகே 36 மணி நேரம் வெள்ளத்தில் சிக்கிய சென்னை ரயில்", "வெங்கடகிரி, ஆந்திரா"), ("கோவையில் நாளை மின்தடை", "கோவை"), ("கனமழையில் சுவர் இடிந்து முதியவர் பலி", "கோவை")]:
    assert ids(h, loc) == [], (h, ids(h, loc))
assert ids("வால்பாறையில் யானைகள் நடமாட்டம்", "வால்பாறை") == ["valparai__elephants_tea_1"]
assert ids("வால்பாறையில் யானைகள் நடமாட்டம்", "வால்பாறை", reel_script="யானை தாக்கியதில் ஒருவர் உயிரிழந்தார்") == []      # the script tells of a death
assert "drinking_water_tap_1" in ids("காரமடையில் குடிநீர் வினியோகம் நிறுத்தம்", "காரமடை")
assert "empty_classroom_benches_1" in ids("கோவையில் பள்ளிகளுக்கு விடுமுறை", "கோவை மாவட்டம்") and ids("சூலூரில் பள்ளிகளுக்கு விடுமுறை", "சூலூர்") == []
assert ids("தென்னை விலை உயர்வு", "சென்னை", "Chennai Minnal") == [] and ids("தென்னை விலை உயர்வு") == ["coconut_tree_1"]
assert sorted(ids("கிணத்துக்கடவில் தக்காளி விலை சரிவு", "கிணத்துக்கடவு")) == ["vegetable_market_street_2", "vegetable_shop_3"]      # only the photos that show tomatoes
# no repeats: same subject rests 2 days, same photo 14 days, per page
rain, u = "கோவையில் கனமழைக்கு வாய்ப்பு", [{"id": "topic__rain_night_1", "group": "rain", "page": "Kovai Minnal", "day": "2026-12-29"}]
d = lambda n: D + datetime.timedelta(days=n)
assert ids(rain, used=u, day=d(1)) == [] and "rain_night_1" not in ids(rain, used=u, day=d(2)) != [] and "rain_night_1" not in ids(rain, used=u, day=d(13))
assert "rain_night_1" in ids(rain, used=u, day=d(14)) and "rain_night_1" in ids(rain, "சென்னை", "Chennai Minnal", used=u, day=d(0))
# the model decides last; no answer / an unknown id / an error = AI pictures
st = dict(tamil_headline=rain, location="கோவை", reel_script="")
quiet = lambda *a: None
def broken(s, u): raise RuntimeError("no model")
for ask in (broken, lambda s, u: {}, lambda s, u: None, lambda s, u: [1], lambda s, u: {"topic": "null"}, lambda s, u: {"topic": "topic__beach_1"}):
    assert P.for_story(st, "Kovai Minnal", ask, quiet) is None
assert not P.STATE.exists()
assert P.for_story(st, "Kovai Minnal", lambda s, u: {"topic": "topic__dark_rain_clouds_1", "place": None}, quiet)
assert json.loads(P.STATE.read_text())[0]["id"] == "topic__dark_rain_clouds_1" and P.for_story(st, "Kovai Minnal", lambda s, u: {"topic": "topic__rain_night_1"}, quiet) is None
try:
    import io
    from PIL import Image
    for p in P._index():      # every photo is found again after a recompression; an AI picture is not a library photo
        im = Image.open(P.PHOTOS / f"{p['id']}.jpg"); assert im.size == (1440, 2560)
        b = io.BytesIO(); im.resize((1080, 1920)).save(b, "JPEG", quality=70)
        assert P.identify(Image.open(b))["id"] == p["id"], p["id"]
    assert P.identify(Image.new("RGB", (1080, 1920), (90, 110, 120))) is None
except ImportError:
    print("(pillow missing: picture part not tested)")
print("test_photolib OK")
