"""owner 29 Dec 2026: REAL photos from our own library (photos/) for the news they fit; every other news keeps its AI pictures.

"even a small mismatch must not be posted" and "people must not see the same picture two days later". So a photo is used only when ALL hold:
  1. the news is not sensitive (crime, accident, death, minors ...) and no power cut
  2. the HEADLINE names the photo's subject (index.json need / never); a place photo also needs its own place in the headline / location
  3. the photo was not used on this page in the last REST_DAYS days, and no other photo of the same subject in the last GROUP_DAYS days
  4. a text model, which reads the headline and what each photo shows, picks it. No answer = no photo (AI picture)
At most one subject photo and one place photo per reel. photos/index.json: `what` = plain description, `small` = low resolution (gentle zoom).
Add a photo: put 1440x2560 JPG in photos/, add its line to index.json. Only photos that need no credit (owner: no names on the reel)."""
import datetime
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "photos"
STATE = ROOT / "research_free" / "archive" / "photo_used.json"      # committed with the archive folder by pick.yml
REST_DAYS, GROUP_DAYS = 14, 2
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
SENSITIVE = re.compile(r"கொலை|பலி|உயிரிழ|விபத்து|கைது|திருட்டு|திருடி|கொள்ளை|பாலியல்|போக்சோ|சடலம்|உடல் மீட்பு|தற்கொலை|கஞ்சா|மோசடி|தாக்கு|தாக்கி|போதை|வெட்டி|மரணம்|"
                       r"வழக்கு|பறிமுதல்|இடிப்பு|இடிக்க|அகற்ற|வெளியேற்ற|லஞ்ச|மிரட்ட|குண்டர்|இறந்|காயம்|மாயம்|கடத்த|சிறுமி|சிறுவன்|குழந்தை|தீ ?விபத்து|தீப்பிடி|துப்பாக்கி|வன்முறை|murder|death|dead|killed|accident|arrest|rape|suicide|drug", re.I)
POWER_CUT = re.compile(r"மின்\s*தடை|மின்வெட்டு|மின்\s*நிறுத்த|power\s*cut", re.I)
SYSTEM = ("You choose a stock photo for a Tamil local news reel. You get the news and a few photos (id: what it shows). Choose a photo ONLY if a viewer would "
          "find it natural for exactly this news. If the news is about another subject, another kind of place, a named person, a named building or temple, an "
          "event the photo contradicts, or if you are not sure: null. A wrong photo is much worse than none. "
          'Answer only JSON: {"topic": "id or null", "place": "id or null"}')


GENERAL = re.compile(r"கோவை|கோயம்புத்தூர்|சென்னை|தமிழகம்|தமிழ்நாடு|மாவட்டம்|மாநகராட்சி|மாநகரம்|மாநகர்|நகரம்|coimbatore|chennai|tamil\s*nadu|district|city|corporation|[\s,.()-]", re.I)


def _has(rx, text):
    """a match only at the START of a Tamil word: 'வெள்ள' (flood) must not match inside or 'வெள்ளலூர்' by accident (index.json lists full phrases)"""
    return bool(re.search(r"(?<![\u0B80-\u0BFF])(?:" + rx + ")", text))


def _places(st):
    """the story's place as written by the writer (location) and as shown on the reel (slides_spec.loc)"""
    sp = st.get("slides_spec")
    try:
        sp = json.loads(sp) if isinstance(sp, str) else sp
    except Exception:
        sp = None
    return [str(x) for x in (st.get("location"), (sp or {}).get("loc") if isinstance(sp, dict) else None) if x]


def _index():
    return json.loads((PHOTOS / "index.json").read_text(encoding="utf-8"))


def _used():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _days(entry, today):
    try:
        return (today - datetime.date.fromisoformat(entry["day"])).days
    except Exception:
        return 999


def candidates(st, page, today=None, used=None):
    """photos that rules 1-3 allow, least recently used first"""
    today = today or datetime.datetime.now(IST).date()
    used = _used() if used is None else used
    head = str(st.get("tamil_headline") or "")
    if not head or SENSITIVE.search(f"{head} {st.get('english_headline') or ''} {st.get('category') or ''} {st.get('reel_script') or ''}") or POWER_CUT.search(head):
        return []
    used = [u for u in used if u.get("page") == page]
    last, places = {}, _places(st)
    for u in used:
        last[u["id"]] = min(_days(u, today), last.get(u["id"], 999))
    busy = {u.get("group") for u in used if _days(u, today) < GROUP_DAYS and u.get("group") != "place"}
    out = []
    for p in _index():
        if p.get("pages") and page not in p["pages"].split(","):
            continue
        if not _has(p["need"], head) or (p.get("never") and re.search(p["never"], head)):
            continue
        if p.get("place") and not (_has(p["place"], head) and any(_has(p["place"], x) for x in places)):      # the place is in the headline AND is where it happened (Tamil Nadu has more than one Mettupalayam)
            continue
        if p.get("scene") and (not places or any(GENERAL.sub("", x) for x in places)):      # it shows some place: only for city / district wide news
            continue
        if last.get(p["id"], 999) < REST_DAYS or p["group"] in busy or not (PHOTOS / f"{p['id']}.jpg").exists():
            continue
        out.append(p)
    return sorted(out, key=lambda p: -last.get(p["id"], 999))


def choose(st, page, ask, today=None, used=None):
    """[photo, ...] (at most a subject photo and a place photo); ask(system, user) -> dict"""
    c = candidates(st, page, today, used)
    if not c:
        return []
    lines = "\n".join(f"{p['id']}: {p['what']}" for p in c)
    user = (f"HEADLINE: {st.get('tamil_headline')}\nENGLISH: {st.get('english_headline') or ''}\nPLACE: {st.get('location') or ''}\n"
            f"NEWS: {str(st.get('reel_script') or '')[:700]}\n\nPHOTOS:\n{lines}")
    got = ask(SYSTEM, user) or {}
    by = {p["id"]: p for p in c}
    out = []
    for k in ("topic", "place"):
        p = by.get(str(got.get(k) or ""))
        if p and bool(p.get("place")) == (k == "place"):
            out.append(p)
    return out


def data(p):
    return (PHOTOS / f"{p['id']}.jpg").read_bytes()


def identify(im):
    """the library photo a downloaded picture is (compared by its look, so upload / recompression do not matter), else None"""
    from PIL import Image, ImageChops, ImageStat

    def tiny(x):
        return x.convert("RGB").resize((24, 42), Image.BILINEAR)
    if not PHOTOS.exists() or abs(im.width / im.height - 9 / 16) > 0.01:
        return None
    a, best = tiny(im), (99, None)
    for p in _index():
        with Image.open(PHOTOS / f"{p['id']}.jpg") as q:
            q.draft("RGB", (180, 320))
            best = min(best, (sum(ImageStat.Stat(ImageChops.difference(a, tiny(q))).mean) / 3, p), key=lambda x: x[0])
    return best[1] if best[0] < 4 else None


def for_story(st, page, ask, log=print):
    """the photo for this story, already remembered as used, or None (= the AI pictures). ANY problem = None."""
    try:
        got = choose(st, page, ask)
        if not got:
            return None
        p = got[-1]      # one photo per reel; the place photo when there is one (real and AI pictures are never mixed)
        b = data(p)
        remember([p], page, st.get("tamil_headline"))
        log(f"library photo '{p['id']}' for '{str(st.get('tamil_headline'))[:60]}'")
        return b
    except Exception as e:
        log(f"library photo step skipped (AI pictures are used): {str(e)[:120]}")
        return None


def remember(photos, page, story="", today=None):
    today = today or datetime.datetime.now(IST).date()
    keep = [u for u in _used() if _days(u, today) < 60]
    keep += [{"id": p["id"], "group": p["group"], "page": page, "day": today.isoformat(), "story": str(story)[:60]} for p in photos]
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(keep, ensure_ascii=False, indent=0), encoding="utf-8")
