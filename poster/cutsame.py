"""owner 30 Dec 2026 (Kovai RN-815, the 19 Dec cut of Sulur / Gandhipuram / Annur / Mettupalayam, never posted: 'already on Instagram' all day,
because its caption opens with the same 40 words as the 18 Dec cut): two power-cut notices are the same news ONLY when they are for the
same day and every area of the newer one is already in the notices that are out. The reference page judges cuts the same way since 14 Dec
(freshness.same_cut_areas / cut_areas_covered); it knows only its list of towns, this reads the area names from the notice itself.

repeat(new, outs) -> ids the new notice repeats, '' = it is news, None = not a cut or no area could be read (the older checks decide)."""
import difflib
import re

import freshness as F

_T = "\u0B80-\u0BFF"
_HEAD = re.compile(r"மின்\s*தடை|மின்\s*நிறுத்த|மின்\s*வெட்டு|மின்\s*வி?நியோக|power\s*(?:cut|shut|outage)", re.I)
_L = r"[\u0B85-\u0BB9]"      # a Tamil letter (no name starts with a vowel sign)
_PLACE = re.compile(r"(?<![" + _T + r".])(?:" + _L + r"[\u0BBE-\u0BCD]*\.\s?)*" + _L + r"[" + _T + r"]*(?:பாளையம்|புரம்|நகர்|புதூர்|பட்டி|ூர்|மேடு|காலனி|சாவடி|குளம்|பள்ளி|பேட்டை|பாக்கம்|சேரி|வாக்கம்)(?![" + _T + r"])")
_NOT = re.compile(r"மின்|ப்படும்|ள்ளன|ள்ளது|வேண்டும்|பணிகள்|ஊழியர்|பராமரிப்|மரக்கிளை|தேதி|நாளை|இன்று|கிழமை|மாவட்ட|தாலுகா|காரணமாக|இருக்கும்|அடங்கும்|செய்ய|செய்தி|"
                  r"மொபைல்|சார்ஜ்|குடிநீர்|பொதுமக்கள்|மக்கள்|அறிவி|தெரிவி|பகிர|மணி|நேரம்|முதல்|வரை|பாதிக்க|பொறியாளர்|அதிகாரி|பழுது|சாதன|லிஃப்ட்|தகவல்|தொடர்பு|படிங்க|இதனை|இதையும்|தலைவர்|கவுன்சிலர்|சிற்றுண்டி|பெட்டி|கசிவு|சீரமைப்பு|\d")
_BARE = {"ஒரு", "ரோடு", "சாலை", "வீதி", "தெரு", "நகர்", "காலனி", "இடம்", "பல", "சில", "மருத்துவமனை", "விரிவாக்கம்", "புதூர்", "திருமண மண்டபம்", "கல்யாண மண்டபம்"}
_TAIL = re.compile(r"\s*(?<![" + _T + r"])(?:ஆகிய|உள்ளிட்ட|உட்பட|உள்பட|ஒரு(?=\s*பகுதி|\s*$)|போன்ற|முதலிய|பகுதி|இடங்க|கிராமங்க|மற்றும்|சுற்று|சுற்றியுள்ள|அதன்)[" + _T + r"]*.*$")
_LEAD = re.compile(r"^.*(?:துணை\s*மின்\s*நிலைய[" + _T + r"]*|பகுதிகள்|பகுதிகளில்|இதனால்|அதன்படி|மேலும்)\s*[:\-–]?\s+")
_OWN = ("கோவை", "கோயம்புத்தூர்", "சென்னை", "ஊர்", "உள்ளூர்", "தமிழ்நாடு")
# other papers write the same name with other letters: ராமநாதபுரம் / இராமநாதபுரம், குமரபுரம் / குமாரபுரம், ரங்கநாதபுரம் / ரெங்கநாதபுரம்
_SOUND = str.maketrans({"ண": "ந", "ன": "ந", "ற": "ர", "ள": "ல", "ழ": "ல", **{c: "" for c in "\u0BBE\u0BBF\u0BC0\u0BC1\u0BC2\u0BC6\u0BC7\u0BC8\u0BCA\u0BCB\u0BCC\u0BCD\u0BD7"}})


def _sq(t):
    return re.sub(r"[^" + _T + r"A-Za-z]", "", str(t or ""))


def _sound(t):
    t = re.sub(r"ரோடு|சாலை|வீதி|தெரு", "", _sq(t)).translate(_SOUND)      # எம்.ஜி. ரோடு / எம்.ஜி. சாலை
    return re.sub(r"(.)\1+", r"\1", re.sub(r"^[இஎ](?=ர|ல)", "", t))


def is_cut(head):
    return bool(_HEAD.search(str(head or "")))


def areas(text):
    """the area names a notice (caption, script or article) lists"""
    out = []
    for ln in re.split(r"[\n•]|(?<=[" + _T + r"]{3})\.\s", re.sub(r"<[^>]+>", "", str(text or "")).split("#")[0]):
        if "📞" in ln or "🔋" in ln or "ℹ" in ln:      # phone line, advice
            continue
        ln = re.sub(r"[\U0001F000-\U0001FAFF\u2190-\u2BFF\uFE0F]", " ", ln)
        got = _PLACE.findall(ln)
        parts = re.split(r"[,;:()]|\s[-–]\s|\s+மற்றும்\s+", ln)
        if ln.count(",") >= 2:
            got += [re.sub(r"\s+", " ", _TAIL.sub("", _LEAD.sub("", p))).strip(" .") for p in parts]
        for a in got:
            if 3 <= len(_sq(a)) and len(a) <= 34 and len(a.split()) <= 4 and not _NOT.search(a) and re.search(r"[" + _T + r"]", a) \
                    and a not in _OWN and a not in _BARE and a not in out:
                out.append(a)
    return out


def _tokens(text):
    """what an area may be found as in the notices that are out"""
    parts = [p for p in re.split(r"[\n•,;:()–]|\s-\s|\s+மற்றும்\s+|\.\s", str(text or "")) if len(_sq(p)) >= 3]
    words = re.findall(r"[" + _T + r".]{3,}", str(text or ""))
    return {_sound(x) for x in parts + words} - {""}


def new_areas(names, text):
    """the areas of `names` that `text` (everything already out for that day) does not name"""
    whole, toks = _sound(text), _tokens(text)
    out = []
    for a in names:
        s = _sound(a)
        if len(s) >= 3 and s in whole:
            continue
        if any(abs(len(s) - len(t)) <= 3 and difflib.SequenceMatcher(None, s, t).ratio() >= 0.8 for t in toks):
            continue
        out.append(a)
    return out


def enough_new(left, names):
    """one or two odd names in a list of 16 or more are no new notice (RN-102 = RN-97, owner 19 Nov); anything else is"""
    return len(left) > 2 or len(left) * 8 > len(names)


def day_of(head, text, published):
    """(cut day, written as a date?)"""
    d, sure = F.cut_day(str(head or ""), published)
    if sure:
        return d, True
    pub = F.pub_date(published)
    if pub:
        ds = {x for x in F.dates_in(str(text or "")[:500], pub.year) + F._num_dates(str(text or "")[:500]) if 0 <= (x - pub).days <= 7}
        if len(ds) == 1:
            return ds.pop(), True
    return d, False


def same_day(a, b):
    (da, fa), (db, fb) = a, b
    return bool(da and db) and abs((da - db).days) <= (0 if fa and fb else 1)


def repeat(new, outs):
    """new = (headline, full text, published); outs = [(id, headline, full text, time)] of the notices that are out"""
    head, text, pub = new
    if not is_cut(head):
        return None
    names = areas(f"{head}\n{text}")
    if not names or not areas(text):      # the headline alone is no list
        return None
    outs = list(outs)
    day = day_of(head, text, pub)
    hit = [(i, h, t) for i, h, t, w in outs if is_cut(h) and not F.cancel_differs(head, h) and same_day(day_of(h, t, w), day)]
    for i, h, t, w in outs:      # a notice whose text is not known (headline only): same day + same place in the headlines, as before
        if is_cut(h) and not areas(t) and not F.cancel_differs(head, h) and F.same_power_cut(h, w, head, pub):
            return str(i)
    if not hit:
        return ""
    left = new_areas(names, "\n".join(f"{h}\n{t}" for _, h, t in hit))
    if enough_new(left, names):
        return ""
    ids = [i for i, h, t in hit if len(new_areas(names, f"{h}\n{t}")) < len(names)]
    return ", ".join(str(i) for i in ids or [hit[0][0]])
