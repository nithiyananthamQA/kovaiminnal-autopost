"""owner 30 Dec 2026 (the reference's 21 Dec rule): a power cut never depends on an AI writer. When the models give no usable story for a
power-cut notice, the story is written HERE from the notice itself: its printed date, its one time window and its areas, word for word.

Nothing is guessed. No printed date, two time windows, several districts, or one item that is not surely an area = no story (LAST_WHY says it),
exactly as before this file."""
import datetime
import re
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _d in (HERE, HERE.parent / "poster"):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))
import cutsame      # noqa: E402

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
_T = "\u0B80-\u0BFF"
MONTHS = ("ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்")
DAYS = ("திங்கட்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை", "வெள்ளிக்கிழமை", "சனிக்கிழமை", "ஞாயிற்றுக்கிழமை")
PART = r"(காலை|மதியம்|நண்பகல்|பிற்பகல்|மாலை|இரவு)"
NUM = r"(\d{1,2})(?:[.:](\d{2}))?"
WINDOW = re.compile(PART + r"\s*" + NUM + r"\s*(?:மணி\s*)?(?:முதல்|[-–])\s*" + PART + r"?\s*" + NUM + r"\s*(?:மணி)?\s*வரை")
SUB = re.compile(r"துணை\s*மின்\s*நிலைய[" + _T + r"]*")
START = re.compile(r"(?:மின்\s*தடை|மின்\s*வி?நியோகம்|மின்சாரம்|பாதிக்கப்படும்)[" + _T + r"\s]{0,40}(?:பகுதிகள்|இடங்கள்)\s*:?")
END = re.compile(r"மின்\s*தடை\s*நேரத்தில்|செய்ய\s*வேண்டியவை|இதையும்\s*படி|பொதுமக்கள்|மின்\s*வாரியம்\s*(?:தெரிவி|அறிவி)|மேற்கண்ட|தகவல்\s*:|பணிகள்\s*முடி")
PLACE = re.compile(r"(?:பாளையம்|புரம்|நகர்|புதூர்|பட்டி|ூர்|மேடு|காலனி|சாவடி|குளம்|பள்ளி|பேட்டை|பாக்கம்|சேரி|வாக்கம்)$")
BAD = re.compile(r"மின்|ப்படும்|ள்ளன|ள்ளது|வேண்டும்|பணிகள்|ஊழியர்|பராமரிப்|கிழமை|நாளை|இன்று|மாவட்ட|தாலுகா|காரணமாக|இருக்கும்|(?<![" + _T + r"])மணி(?![" + _T + r"])|தெரிவி|அறிவி|உள்ளிட்ட|உட்பட|"
                 r"பகுதிகள|இடங்க|கிராமங்க|ஆகிய|செய்தி|பொறியாளர்|அதிகாரி|:|\d{3}|[A-Za-z]{4}")
TAIL = re.compile(r"\s*(?<![" + _T + r"])(?:ஆகிய|உள்ளிட்ட|போன்ற|மற்றும்\s*(?:அதன்|அதனை|அதை|சுற்று|அருகி|இதன்)|பகுதிகள|பகுதிகளி|சுற்று\s*வட்டார|சுற்றுப்)[" + _T + r"]*.*$")
SCENES = (
    "A Tamil Nadu electricity board lineman in a safety helmet working on an electric pole during a scheduled maintenance shutdown, a small town street with shops whose lights are off.",
    "A South Indian electricity substation with transformers and steel towers, a maintenance crew in safety helmets walking inside, clear daylight, wide shot.",
    "A residential lane in a Tamil Nadu town in daylight, an electricity pole with two workers on a ladder repairing the line, houses on both sides.",
    "Two electricity board workers on a bucket lift repairing overhead lines above a South Indian town road, morning light.",
)
DISTRICTS = ("அரியலூர்", "செங்கல்பட்", "சென்னை", "கோவை", "கோயம்புத்தூர்", "கடலூர்", "தர்மபுரி", "தருமபுரி", "திண்டுக்கல்", "ஈரோடு", "ஈரோட்", "கள்ளக்குறிச்சி", "காஞ்சிபுர", "கன்னியாகுமரி",
             "நாகர்கோவில்", "கரூர்", "கரூரில்", "கிருஷ்ணகிரி", "மதுரை", "மயிலாடுதுறை", "நாகப்பட்டின", "நாகை", "நாமக்கல்", "நீலகிரி", "ஊட்டி", "பெரம்பலூர்", "புதுக்கோட்டை", "ராமநாதபுரம் மா",
             "ராணிப்பேட்டை", "சேலம்", "சேலத்", "சிவகங்கை", "தென்காசி", "தஞ்சாவூர்", "தஞ்சை", "தேனி", "தூத்துக்குடி", "திருச்சி", "நெல்லை", "திருநெல்வேலி", "திருப்பத்தூர்", "திருப்பூர்",
             "திருவள்ளூர்", "திருவண்ணாமலை", "திருவாரூர்", "வேலூர்", "வேலூரில்", "விழுப்புர", "விருதுநகர்", "புதுச்சேரி", "காரைக்கால்")
MODEL = "code, no AI"
LAST_WHY = [""]


def _no(why):
    LAST_WHY[0] = why
    return None


def failed(res):
    """the AI writer gave no usable story"""
    try:
        return isinstance(res, Exception) or not isinstance(res[0], dict) or not res[0].get("tamil_headline") or not res[0].get("scenes") \
            or not res[0].get("caption") or not res[0].get("reel_script") or not isinstance(res[0].get("slides_spec"), dict)
    except Exception:
        return True


def _norm(t):
    t = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", str(t or "")).replace("\u00a0", " ")
    return re.sub(r"ுா", "ூ", re.sub(r"ா்", "ர்", t))      # old print: புதுார், நகா்


def windows(text):
    """{(from, to)} in minutes of every time window the notice prints"""
    out = set()
    for p1, h1, m1, p2, h2, m2 in WINDOW.findall(text):
        a, b = int(h1), int(h2)
        a += 12 if p1 != "காலை" and a < 12 else 0
        b += 12 if b < 12 and p2 != "காலை" and (p2 or b <= a) else 0
        if a < 24 and b < 24:
            out.add((a * 60 + int(m1 or 0), b * 60 + int(m2 or 0)))
    return out


def clock(m):
    h, mi = divmod(m, 60)
    part = "காலை" if h < 12 else "மதியம்" if h == 12 else "பிற்பகல்" if h < 16 else "மாலை" if h < 19 else "இரவு"
    return f"{part} {h - 12 if h > 12 else h}" + (f".{mi:02d}" if mi else "")


def _items(seg):
    """the areas of one list, word for word; None = something in it is not surely an area"""
    seg = re.sub(r"\s+", " ", seg).strip(" .:-–")
    if not seg:
        return []
    if "," not in seg:      # ABP sometimes prints the list without commas: only when every word is a place by itself
        words = seg.split()
        if len(words) > 1:
            return words if all(PLACE.search(w) for w in words) else None
    parts, cur, deep = [], "", 0
    for c in seg:
        deep += (c == "(") - (c == ")")
        if c == "," and deep <= 0:
            parts, cur = parts + [cur], ""
        else:
            cur += c
    parts = [q for p in parts + [cur] for q in re.split(r"\s+மற்றும்\s+(?!அத|சுற்று|அருகி|இத)", p)]
    parts[-1] = TAIL.sub("", parts[-1])
    out = []
    for p in parts:
        p = re.sub(r"\s*\(\s*ஒரு பகுதி\s*\)|\s+ஒரு பகுதி$", " (ஒரு பகுதி)", p.strip(" .;-–"))
        p = re.sub(r"(?<!ஒரு)\s+பகுதி$", "", p)
        if not p:
            continue
        if BAD.search(p) or len(p) > 40 or len(p.split()) > 6 or p.count("(") != p.count(")") or not re.search(r"[" + _T + r"]{2}", p) or ". " in re.sub(r"(?:^|[\s.])[" + _T + r"]{1,3}\. ", " ", p):
            return None
        out.append(p)
    return out


def groups(text):
    """[[areas] of each substation]; None = not read safely (the substations' own names are not used: papers run them into the list)"""
    text = re.sub(r"\s*\*+\s*", ", ", _norm(text))      # '* a * b' is a list too
    text = re.sub(r"(துணை\s*மின்\s*நிலைய[" + _T + r"]*)\s*,", r"\1 ", text)
    for m in [*START.finditer(text), None]:      # 'the areas of the cut will be announced' stands before the real list
        got = _groups(text, m)
        if got:
            return got
    return None


def _groups(text, m):
    subs = list(SUB.finditer(text))
    lists = [s for s in subs if re.match(r"\s*(?:[-–:]+\s*)?[" + _T + r"(][^.]{0,60}?(?:,|\s[" + _T + r"]+(?:பாளையம்|பள்ளி|நகர்))", WINDOW.sub(" ", text[s.end():s.end() + 90]))
             and not re.match(r"[" + _T + r"\s]*(?:பராமரிப்|மாதாந்திர)", text[s.end():s.end() + 40])]
    if m:
        lists = [s for s in lists if s.start() >= m.start()] or lists
    if any(x not in lists and not re.match(r"\s*(?:பராமரிப்|மாதாந்திர|மின்வாரிய)", text[x.end():x.end() + 30]) for x in subs):
        return None      # a substation whose list was not read: never a story with places missing (8 Dec, கவுண்டம்பாளையம்)
    if not lists:
        if not m:
            return None
        body = END.split(WINDOW.sub(" ", text[m.end():]))[0]
        got = _items(re.split(r"(?<=[" + _T + r"]{4})\.(?:\s|$)|\n", body.strip())[0])
        return [got] if got else None
    out = []
    for k, s in enumerate(lists):
        seg = text[s.end():lists[k + 1].start() if k + 1 < len(lists) else len(text)]
        seg = WINDOW.sub(" ", END.split(seg)[0]).strip(" :-–\n")
        if k + 1 < len(lists):      # 'a, b, c <next substation>': cut its name off this list
            tail = re.split(r"(?<=[" + _T + r"]{4})\.\s*|(?<=\))\.?\s*|(?<=\sபகுதி)\s+|\n\s*", seg.rstrip())
            if len(tail) > 1 and "," not in tail[-1] and len(tail[-1].split()) <= 3:
                seg = seg.rstrip()[:-len(tail[-1])]
            else:
                nxt = re.sub(r"^\s*[:\-–]*\s*", "", WINDOW.sub(" ", text[lists[k + 1].end():lists[k + 1].end() + 80])).split(",")[0].split()
                words = seg.split()
                n = next((n for n in (3, 2, 1) if len(words) > n and [cutsame._sound(w) for w in words[-n:]] == [cutsame._sound(w) for w in nxt[:n]]), 0)
                if not n:
                    return None      # where the next substation's name begins is not sure
                seg = " ".join(words[:-n])
        got = _items(seg.strip(" .\n"))
        if not got:
            return None
        out.append(got)
    return out


def _lead(areas):
    """two places people know, else the first two of the list"""
    plain = [a for a in areas if "(" not in a and len(a.split()) <= 2]
    try:
        import allnews
        known = [a for a in plain if allnews.places_in(a)]
    except Exception:
        known = []
    return list(dict.fromkeys(known + plain + areas))[:2]


def build(art, today=None):
    """the story dict the AI writer would give, or None (LAST_WHY)"""
    import validate
    LAST_WHY[0] = ""
    today = today or datetime.datetime.now(IST).date()
    title, text = _norm(art.get("title")), _norm(art.get("text"))
    whole = f"{title}\n{text}"
    import freshness as F
    if not cutsame.is_cut(title) or F.cut_change(f"{title} {text[:600]}"):
        return _no("not a plain power-cut notice")
    import allnews
    own = tuple(getattr(allnews, "OWN_NAMES", ()))
    head_words = re.findall(r"[" + _T + r"]+", title)
    if allnews.other_district(title) or not allnews.has_place(whole) or any(w.startswith(DISTRICTS) and not w.startswith(own) for w in head_words) \
            or re.search(r"(?:" + "|".join(d for d in DISTRICTS if not d.startswith(own)) + r")[" + _T + r"]*\s+(?:மாநகர|மாவட்ட|நகரில்)", whole):
        return _no("another district")
    if len({d for d in re.findall(r"([" + _T + r"]{3,})\s+மாவட்ட(?:ம்|த்தில்)", whole)} - {"இந்த", "அந்த", "பல்வேறு", "அனைத்து"}) > 1 or re.search(r"மாவட்டங்கள", whole):
        return _no("a notice of several districts")
    day, sure = cutsame.day_of(title, text, art.get("published"))
    if not sure:
        return _no("no printed date")
    printed = {x for x in F.dates_in(text[:3000], day.year) + F._num_dates(text[:3000]) if x > today}
    if day <= today or printed - {day}:
        return _no(f"cut day {day} not ahead, or another date in the notice")
    win = windows(whole)
    if len(win) != 1:
        return _no(f"{len(win)} time windows")
    got = groups(text)
    if not got:
        return _no("areas not read safely")
    areas = list(dict.fromkeys(a for g in got for a in g))
    if not 2 <= len(areas) <= 150:
        return _no(f"{len(areas)} areas")
    a, b = next(iter(win))
    if not 0 < b - a <= 12 * 60:
        return _no("time window not clear")
    t1, t2 = clock(a), clock(b)
    date = f"{MONTHS[day.month - 1]} {day.day}"
    when = f"நாளை ({date})" if (day - today).days == 1 else f"{date} அன்று"
    lead = _lead(areas)
    many = "உள்ளிட்ட பகுதிகளில்" if len(areas) > 2 else "பகுதிகளில்"
    head = f"{', '.join(lead)} {many} {when} மின்தடை: {t1} முதல் {t2} மணி வரை"
    say = [f"{', '.join(lead)} {many} {when.replace('(', '').replace(')', '')}, {t1} மணி முதல் {t2} மணி வரை மின்தடை.",
           "பராமரிப்புப் பணிகள் காரணமாக மின்சாரம் நிறுத்தப்படுகிறது." if "பராமரிப்" in whole else ""]
    for i in range(0, len(areas), 10):
        say.append(f"{', '.join(areas[i:i + 10])} பகுதிகளில் மின்சாரம் இருக்காது.")
    cap = [f"🏘️ பகுதிகள்: {', '.join(areas)}"]
    shown = [", ".join(areas[i:i + 2]) for i in range(0, min(len(areas), 6), 2)]
    slides = [{"title": "எப்போது?", "lines": [f"<b>{date}</b> ({DAYS[day.weekday()]})", f"<b>{t1}</b> மணி முதல் <b>{t2}</b> மணி வரை"]},
              {"title": "எந்தப் பகுதிகள்?", "lines": shown}]
    caption = "\n".join([f"⚡ {head}", "", "📰 முழு விவரம்:", f"🗓️ நாள்: {date}, {day.year} ({DAYS[day.weekday()]})", f"🕘 நேரம்: {t1} மணி முதல் {t2} மணி வரை"] + cap
                        + ["🔋 மொபைல் சார்ஜ், குடிநீரை முன்கூட்டியே தயார் செய்துகொள்ளுங்கள்.", "", f"📍 {', '.join(lead)}", "", "உள்ளூர் செய்திகளுக்கு Follow செய்யுங்கள் 🙏", "",
                           f"#{validate.PAGE.replace(' ', '')} #மின்தடை #PowerCut"])
    return {"tamil_headline": head, "english_headline": f"Power cut on {day:%d %B}, {a // 60:02d}:{a % 60:02d} to {b // 60:02d}:{b % 60:02d}: {len(areas)} areas",
            "category": "மின் தடை", "location": ", ".join(lead), "importance": "High", "scope": "district",
            "slides_spec": {"v": 3, "cat": "மின் தடை", "loc": ", ".join(lead), "hl1": f"{lead[0]}: {date} மின்தடை", "hl2": f"{t1} – {t2} மணி", "slides": slides, "carousel": False},
            "reel_script": " ".join([x for x in say if x] + [validate.LAST]), "caption": caption,
            "scenes": [SCENES[zlib.crc32(head.encode()) % len(SCENES)]], "_code_writer": True}


def rescue(art, res, log=print):
    """(result, scenes): the AI's result as it is, or this file's story when the AI gave none for a power-cut notice. Never raises."""
    try:
        if not failed(res) or not cutsame.is_cut(art.get("title")):
            return res, None
        d = build(art)
        if not d:
            log(f"power cut not written by code either: {LAST_WHY[0]} - {str(art.get('title'))[:60]}")
            return res, None
        log(f"power cut written by code (the AI writers gave no story): {d['tamil_headline'][:80]}")
        return (d, MODEL, [], 1), d["scenes"]
    except Exception as e:
        log(f"power cut code writer failed: {str(e)[:120]}")
        return res, None
