"""owner 22 Nov (a viewer's comment): never 'நாளை' alone - people watch the reel later, so the date goes with it.

  voice (reel_script):        நாளை காலை 9 மணி   ->  நாளை, நவம்பர் 23ஆம் தேதி, காலை 9 மணி
  caption / headline:         நாளை மின்தடை       ->  நாளை (நவம்பர் 23) மின்தடை
  short screen text (hl1/2):  நாளை (நவ.23), or only நவ.23 when the line has no room

'நாளை மறுநாள்' / 'நாளை மறுதினம்' get the day after tomorrow. A நாளை that already has a date next to it is left alone.
The date is counted from the day the story is written (the writer's rule: இன்று / நாளை as from TODAY), and a story whose
நாளை has come is never posted (poster/freshness.tomorrow_is_late)."""
import datetime
import re

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
SHORT = ["ஜன.", "பிப்.", "மார்ச்", "ஏப்.", "மே", "ஜூன்", "ஜூலை", "ஆக.", "செப்.", "அக்.", "நவ.", "டிச."]
_MONTH_WORDS = "|".join(re.escape(m) for m in MONTHS + SHORT)
# நாளை as its own word (not நாளைய / நாளைக்கு / நாளையும்), optionally followed by மறுநாள் / மறுதினம்
DAY = re.compile(r"(?<![஀-௿])நாளை(\s*(?:மறுநாள்|மறுதினம்))?(?![஀-௿])")
HAS_DATE = re.compile(r"\d{1,2}\s*(?:ஆம்|ம்)?\s*தேதி|\d{1,2}[./-]\d{1,2}|" + _MONTH_WORDS)      # a clock time (9 மணி) is not a date


def _dated(text, m):
    """a date already sits right after (or just before) this நாளை"""
    after = text[m.end():m.end() + 22]
    before = text[max(0, m.start() - 14):m.start()]
    return bool(HAS_DATE.search(after) or HAS_DATE.search(before))


def _sub(text, make):
    out, pos = [], 0
    for m in DAY.finditer(text):
        out.append(text[pos:m.end()])
        if not _dated(text, m):
            out.append(make(m))
        pos = m.end()
    out.append(text[pos:])
    return "".join(out)


def spoken(text, today):
    def make(m):
        d = today + datetime.timedelta(days=2 if m.group(1) else 1)
        return f", {MONTHS[d.month - 1]} {d.day}ஆம் தேதி,"
    s = _sub(text, make)
    return re.sub(r",\s*([.?!,])", r"\1", s)        # no comma right before a full stop


def written(text, today, short=False):
    def make(m):
        d = today + datetime.timedelta(days=2 if m.group(1) else 1)
        return f" ({SHORT[d.month - 1]}{d.day})" if short else f" ({MONTHS[d.month - 1]} {d.day})"
    return _sub(text, make)


def screen(text, today, limit):
    """on-screen line with a length limit: 'நாளை (நவ.23)' when it fits, else the date in place of நாளை, else as it was"""
    t = written(text, today, short=True)
    if len(t) <= limit:
        return t
    def only_date(m):
        if _dated(text, m):
            return m.group(0)
        d = today + datetime.timedelta(days=2 if m.group(1) else 1)
        return f"{SHORT[d.month - 1]}{d.day}"
    t = DAY.sub(only_date, text)
    return t if len(t) <= limit else text


# 30 Nov (Salem RN-3 hl2 'நாலை காலை 9 – மாலை 4 வரை'): the writer misspelled நாளை, so it also got no date. Only before a time word,
# மின்..., மறுநாள் or a bracket: நாலை is a real word too (நாலு = four).
MISSPELT = re.compile(r"(?<![஀-௿])நாலை(?=\s*(?:காலை|மாலை|மதிய|பிற்பகல்|முற்பகல்|இரவு|அதிகாலை|மின்|மறுநாள்|மறுதினம்|\())")


def _spelled(x):
    """the same JSON with a misspelt நாளை put right (every text in it)"""
    if isinstance(x, str):
        return MISSPELT.sub("நாளை", x)
    if isinstance(x, list):
        return [_spelled(i) for i in x]
    if isinstance(x, dict):
        for k in x:
            x[k] = _spelled(x[k])
    return x


def announced_day(art):
    """the ONE coming day the newspaper's notice is about, None when it is not certain: a date printed in the TITLE, else the title's
    நாளை மறுநாள் / மறுதினம் or நாளை counted from the day it was PRINTED. Never a date of the text: Chennai RN-329 (27 Nov) printed only
    today's date there ("இன்று (27.11.2026) பறவைகள் உயிரிழந்தன ... நாளை முதல் 30-ம் தேதி வரை மூடல்") and its right நாளை would have become இன்று"""
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "poster"))
    import freshness as F
    title, pub = str((art or {}).get("title") or ""), F.pub_date((art or {}).get("published"))
    ref = pub or datetime.datetime.now(IST).date()
    def dates(t):
        return {x for x in list(F.dates_in(t, ref.year)) + list(F._num_dates(t)) if ref <= x <= ref + datetime.timedelta(days=20)}
    ds = dates(title)
    if not ds and pub:
        m = DAY.search(title)
        ds = {pub + datetime.timedelta(days=2 if m.group(1) else 1)} if m else set()
    return next(iter(ds)) if len(ds) == 1 else None


def right_words(x, day, today):
    """1 Dec (Kovai RN-476, Chennai RN-375, the Madurai sample): the writer copied நாளை மறுதினம் from a notice printed YESTERDAY, so today it
    meant the wrong day and got the wrong date. A day word that does not mean the notice's one day becomes the word that does; a word with another
    date next to it is left alone (it speaks of something else)."""
    if isinstance(x, list):
        return [right_words(i, day, today) for i in x]
    if isinstance(x, dict):
        return {k: right_words(v, day, today) for k, v in x.items()}
    if not isinstance(x, str):
        return x
    word = {0: "இன்று", 1: "நாளை", 2: "நாளை மறுதினம்"}.get((day - today).days)
    out, pos = [], 0
    for m in DAY.finditer(x):
        out.append(x[pos:m.start()])
        means, w = today + datetime.timedelta(days=2 if m.group(1) else 1), m.group(0)
        if means != day and word:
            near = x[m.end():m.end() + 22] + " " + x[max(0, m.start() - 14):m.start()]
            if not _dated(x, m) or re.search(rf"(?<!\d){day.day}(?!\d)", near):
                w = word
        out.append(w)
        pos = m.end()
    out.append(x[pos:])
    return "".join(out)


def add_dates(d, today=None, art=None):
    """the finished draft (writer JSON): every நாளை gets its date - voice, headline, screen lines and caption"""
    if not isinstance(d, dict):
        return d
    d = _spelled(d)
    today = today or datetime.datetime.now(IST).date()
    try:
        day = announced_day(art) if art else None
        if day and day >= today:
            for k in ("reel_script", "tamil_headline", "caption", "slides_spec"):
                if d.get(k):
                    d[k] = right_words(d[k], day, today)
    except Exception as e:
        print("day words not checked:", str(e)[:120])
    if d.get("reel_script"):
        d["reel_script"] = spoken(str(d["reel_script"]), today)
    for k in ("tamil_headline", "caption"):
        if d.get(k):
            d[k] = written(str(d[k]), today)
    sp = d.get("slides_spec")
    if isinstance(sp, dict):
        if sp.get("hl1"):
            sp["hl1"] = screen(str(sp["hl1"]), today, 40)
        if sp.get("hl2"):
            sp["hl2"] = screen(str(sp["hl2"]), today, 28)
        for x in sp.get("slides") or []:
            if isinstance(x, dict):
                if x.get("title"):
                    x["title"] = screen(str(x["title"]), today, 18)
                x["lines"] = [screen(str(l), today, 60) for l in (x.get("lines") or [])]
    if not _power_cut(d):
        plain_days(d, today, art)
    return d


# owner 29 Dec ("you post yesterday's news as today"): a news written in the evening posts the next morning, so 'இன்று (டிசம்பர் 16)' was
# read out on the 17th (Kovai 17, 19 and 28 Dec, Chennai 17 Dec). The voice, caption and screen now say the plain date, right on any day.
# The headline keeps its word: poster/freshness.stale_reason holds a headline with இன்று when its day is over.
PAST = re.compile(r"(?<![\u0B80-\u0BFF])(இன்று|நேற்று)(?!\s*முன்\s*தின)(?![\u0B80-\u0BFF])")
_DATE_NEXT = re.compile(r"\s*(?:,\s*)?(?:\(\s*((?:" + _MONTH_WORDS + r")\s*\d{1,2})\s*\)|(?=(?:" + _MONTH_WORDS + r")\s*\d{1,2}))")
_TIME_NEXT = re.compile(r"\s*(?:அதிகாலை|காலை|மதிய|பிற்பகல்|முற்பகல்|மாலை|இரவு|நள்ளிரவு|முதல்|வரை|அன்று|\d)")


def _power_cut(d):
    """a power cut posts at once and its day word is checked by its own rules"""
    return bool(re.search(r"மின்\s?(?:தடை|நிறுத்த|வெட்டு)", str(d.get("tamil_headline") or "")))


def _says(text, word):
    return any(m.group(1) == word for m in PAST.finditer(str(text or "")))


def day_of(word, today, art=None):
    """the date இன்று / நேற்று means: from the day the paper printed it when the article uses the word itself, else from the day of writing"""
    import os
    import sys
    base = today
    if art and _says(f"{art.get('title') or ''} {art.get('text') or ''}", word):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "poster"))
        import freshness
        base = freshness.pub_date(art.get("published")) or today
    return base - datetime.timedelta(days=word == "நேற்று")


def plain(text, today, art=None, limit=None):
    """'இன்று (டிசம்பர் 16) நடந்தது' -> 'டிசம்பர் 16 அன்று நடந்தது'"""
    text, out, pos = str(text), [], 0
    for m in PAST.finditer(text):
        if m.start() < pos:
            continue
        out.append(text[pos:m.start()])
        nx = _DATE_NEXT.match(text, m.end())
        if nx and not nx.group(1):      # 'இன்று டிசம்பர் 27ஆம் தேதி': the date itself follows
            pos = nx.end()
            continue
        end = nx.end() if nx else m.end()
        day = day_of(m.group(1), today, art)
        date = nx.group(1) if nx else (f"{SHORT[day.month - 1]}{day.day}" if limit else f"{MONTHS[day.month - 1]} {day.day}")
        out.append(date + ("" if limit or _TIME_NEXT.match(text, end) else " அன்று"))
        pos = end
    out.append(text[pos:])
    new = "".join(out)
    if limit and len(new) > limit >= len(text):      # no room for the date: the line without a day word is still right
        new = re.sub(r"\s{2,}", " ", PAST.sub("", text)).strip()
    return new


def plain_days(d, today, art=None):
    for k in ("reel_script", "caption"):
        if d.get(k):
            d[k] = plain(d[k], today, art)
    sp = d.get("slides_spec")
    if isinstance(sp, dict):
        for k, n in (("hl1", 40), ("hl2", 28)):
            if sp.get(k):
                sp[k] = plain(sp[k], today, art, n)
        for x in sp.get("slides") or []:
            if isinstance(x, dict):
                if x.get("title"):
                    x["title"] = plain(x["title"], today, art, 18)
                x["lines"] = [plain(l, today, art, 60) for l in (x.get("lines") or [])]
    return d


def past_day_wrong(d, art):
    """'' or why: the article speaks only of நேற்று, the draft calls it இன்று (28 Dec, Thondamuthur)"""
    if _power_cut(d):
        return ""
    src = re.sub("[\u200b-\u200d\u2060\ufeff\u00ad]", "", f"{art.get('title') or ''} {art.get('text') or ''}")      # hidden characters inside words
    if not _says(src, "நேற்று") or re.search(r"இன்ற|today", src, re.I):
        return ""
    sp = d.get("slides_spec") if isinstance(d.get("slides_spec"), dict) else {}
    lines = [str(l) for x in (sp.get("slides") or []) if isinstance(x, dict) for l in (x.get("lines") or [])]
    if not _says(" ".join([str(d.get("tamil_headline") or ""), str(d.get("reel_script") or ""), str(d.get("caption") or ""), str(sp.get("hl1") or ""), str(sp.get("hl2") or "")] + lines), "இன்று"):
        return ""
    day = day_of("நேற்று", datetime.datetime.now(IST).date(), art)
    return f"the article says நேற்று ({MONTHS[day.month - 1]} {day.day}), the draft says இன்று - write {MONTHS[day.month - 1]} {day.day}, never இன்று"
