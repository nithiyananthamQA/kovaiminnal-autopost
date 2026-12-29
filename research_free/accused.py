"""owner 29 Dec 2026: nobody is 'குற்றவாளி' (guilty) before the court says so, and what an arrested person did is told as what the
police say (Kovai RN-1030: 'குற்றவாளி சஞ்சய்', 'சஞ்சய் ... கொலை செய்தார்').

  குற்றவாளியின் பெற்றோர்        ->  குற்றம் சாட்டப்பட்டவரின் பெற்றோர்
  சஞ்சய் சுவாதியை கொலை செய்தார்.  ->  சஞ்சய் சுவாதியை கொலை செய்ததாக போலீசார் தெரிவித்தனர்.

A story that reports a verdict is left alone, and so is 'குற்றவாளிகள்' in general (no arrested person in that sentence)."""
import re

VERDICT = re.compile(r"தீர்ப்பளி|தீர்ப்பை?\s*(?:அளித்|வழங்கி|கூறி)|தண்டனை\s*(?:விதித்|விதிக்கப்|வழங்கிய|வழங்கின|வழங்கப்|அளித்|பெற்ற)|"
                     r"குற்றவாளி(?:கள்)?\s*(?:என்று|என)\s*(?:[\u0B80-\u0BFF]+\s+){0,2}(?:தீர்ப்ப|அறிவித்|அறிவிக்கப்|உறுதி)")
POLICE = re.compile(r"போலீ|காவல்\s*(?:துறை|நிலைய)|காவல்துறை")
_L, _R = r"(?<![\u0B80-\u0BFF])", r"(?![\u0B80-\u0BFF])"
ONE = {"": "", "யின்": "ின்", "யை": "ை", "யைப்": "ைப்", "யைக்": "ைக்", "யைத்": "ைத்", "க்கு": "ுக்கு", "யாக": "ாக", "யான": "ான", "யும்": "ும்",
       "யிடம்": "ிடம்", "யால்": "ால்"}
_ONE = re.compile(_L + r"குற்றவாளி(" + "|".join(sorted(filter(None, ONE), key=len, reverse=True)) + r"|)" + _R)
_MANY = re.compile(_L + r"குற்றவாளிகள்" + _R)
_KEEP = re.compile(r"(?:பதிவேடு|பதிவேட்டில்|பதிவேட்டில்\s*இல்லாத|பிடிவாரண்ட்|பழைய)\s*$")      # police terms: history sheet, warrant
_UNKNOWN = re.compile(r"\s*(?:கண்டறிய|கண்டுபிடி|அடையாளம்)")      # nobody is named yet
_PARTY = re.compile(r"தி\s?மு\s?க|ம\s?மு\s?க|காங்கிரஸ்|பா\s?ஜ\s?க|த\s?வெ\s?க|கட்சி")      # a party clash: not every word is from the police
_HELD = re.compile(r"கைது|சரண்|பிடிபட்|சிக்கின")
# what a person did, at the END of a sentence -> 'செய்ததாக' (past participle + ஆக)
ACTS = {"கொலை செய்தார்": "கொலை செய்ததாக", "கொலை செய்தனர்": "கொலை செய்ததாக", "கொன்றார்": "கொன்றதாக", "கொன்றனர்": "கொன்றதாக",
        "கொள்ளையடித்தார்": "கொள்ளையடித்ததாக", "கொள்ளையடித்தனர்": "கொள்ளையடித்ததாக", "திருடினார்": "திருடியதாக", "திருடினர்": "திருடியதாக",
        "மோசடி செய்தார்": "மோசடி செய்ததாக", "மோசடி செய்தனர்": "மோசடி செய்ததாக", "வெட்டினார்": "வெட்டியதாக", "வெட்டினர்": "வெட்டியதாக",
        "தாக்கினார்": "தாக்கியதாக", "தாக்கினர்": "தாக்கியதாக", "பறித்தார்": "பறித்ததாக", "பறித்தனர்": "பறித்ததாக",
        "பலாத்காரம் செய்தார்": "பலாத்காரம் செய்ததாக", "பாலியல் வன்கொடுமை செய்தார்": "பாலியல் வன்கொடுமை செய்ததாக"}
_ACT = re.compile("(" + "|".join(sorted(ACTS, key=len, reverse=True)) + r")(\s*[.!])")


def _word(text, short):
    """short: a screen line has no room for the long word"""
    base = "கைதானவர" if short else "குற்றம் சாட்டப்பட்டவர"
    text = _ONE.sub(lambda m: m.group(0) if _KEEP.search(text[:m.start()]) or _UNKNOWN.match(text, m.end()) else base + (ONE[m.group(1)] or "்"), text)
    text = re.sub(r"(\d+)\s*குற்றவாளிகள்(?=\s*(?:கைது|சிக்கின|பிடிபட்))", r"\1 பேர்", text)      # '3 குற்றவாளிகள் கைது' -> '3 பேர் கைது'

    def many(m):
        if _KEEP.search(text[:m.start()]):
            return m.group(0)
        a = max(text.rfind(c, 0, m.start()) for c in ".!?\n") + 1
        b = min([i for i in (text.find(c, m.end()) for c in ".!?\n") if i >= 0] or [len(text)])
        return ("கைதானவர்கள்" if short else "குற்றம் சாட்டப்பட்டவர்கள்") if _HELD.search(text[a:b]) else m.group(0)
    return _MANY.sub(many, text)


def _acts(text, n):
    def said(m):
        n[0] += 1
        return ACTS[m.group(1)] + (" போலீசார் தெரிவித்தனர்" if n[0] == 1 and not _PARTY.search(text[text.rfind(". ", 0, m.start()) + 1:m.start()]) else "க் கூறப்படுகிறது") + m.group(2)
    return _ACT.sub(said, text)


def fix(d, article=""):
    """the finished draft with careful words; unchanged for a verdict or a story without police"""
    script = str(d.get("reel_script") or "")
    every = " ".join([str(d.get("tamil_headline") or ""), script, str(article or "")])
    if VERDICT.search(every):
        return d
    held = bool(_HELD.search(every))
    police = bool(POLICE.search(every)) and bool(re.search(r"கைது|வழக்கு|புகார்|சரண்|தேடி", every))
    for k in ("tamil_headline", "reel_script", "caption"):
        if d.get(k):
            d[k] = _word(str(d[k]), False)
            if police and k != "tamil_headline":
                d[k] = _acts(d[k], [0])
    sp = d.get("slides_spec")
    if isinstance(sp, dict):
        for k in ("hl1", "hl2"):
            if sp.get(k):
                sp[k] = _word(str(sp[k]), held)
        for x in sp.get("slides") or []:
            if isinstance(x, dict):
                if x.get("title"):
                    x["title"] = _word(str(x["title"]), held)
                x["lines"] = [_word(str(l), held) for l in (x.get("lines") or [])]
    return d
