"""owner 29 Dec 2026 (the reference's 22 Dec power-cut rules): a power-cut reel is about 45 s, not 88 s.

  voice:   the first line as written (place, day, date, time), why, the first areas of the notice, 'the full list is on the screen'
  screen:  EVERY area, page by page, in a yellow-headed panel (PANEL_JS)
  caption: unchanged, the full list

compose() returns None when the areas cannot be read safely from the script: the reel is then made exactly as before."""
import re

_T = "\u0B80-\u0BFF"
POWER = re.compile(r"மின்\s?(?:தடை|நிறுத்த|வெட்டு)|மின்சாரம்\s*(?:இருக்காது|நிறுத்த|தடை)|மின்\s?வி?நியோகம்\s*(?:இருக்காது|நிறுத்த)")
CANCEL = re.compile(r"ரத்து|ஒத்திவை|தள்ளிவை|மாற்றம்|மாற்றப்பட்ட|இல்லை என")
CLOCK = re.compile(r"\d[\d.:]*\s*(?:மணி|[-–])|மணி\s*நேரம்")
LIST_END = re.compile(r"பகுதி|இடங்க|கிராம|ஊர்கள|ஆகிய|பாதிக்க|மின்\s?தடை|மின்சாரம்|வி?நியோக|அடங்க")
PRE = re.compile(r"^.*(?:துணை\s*மின்\s?நிலைய[" + _T + r"]*(?:\s*(?:கீழ்|மூலம்))?(?:\s*(?:வரும்|உள்ள|மின்\s*விநியோகம்\s*பெறும்|பகுதி[" + _T + r"]*))*|மின்\s*பாதையில்|"
                 r"(?:மின்தடை|பாதிப்பு)\s*(?:ஏற்படும்|இருக்கும்)?\s*பகுதிகள(?:ில்|ாக|்)?|இதனால்|அதன்படி|மேலும்)[,:]?\s+")
TAIL = re.compile(r"\s*(?:(?<![" + _T + r"])(?:ஆகிய[" + _T + r"]*|உள்ளிட்ட|போன்ற|முதலிய|மற்றும்\s*(?:அதன்\s*)?சுற்று[" + _T + r"]*|மற்றும்\s*(?:அதனை|அதை|அருகி)[" + _T + r"]*|மின்\s*பாதை[" + _T + r"]*)(?![" + _T + r"])|(?<![" + _T + r"])பகுதி(?:களி|கள|யி|யும்)[" + _T + r"]*|(?<![" + _T + r"])பகுதிகள்|(?<![" + _T + r"])இடங்க[" + _T + r"]*|(?<![" + _T + r"])கிராமங்க[" + _T + r"]*).*$")
NOT_AREA = re.compile(r"மின்|ப்படும்|ள்ளன|ள்ளது|வேண்டும்|பணிகள்|ஊழியர்|பராமரிப்|மரக்கிளை|தேதி|நாளை|இன்று|கிழமை|டிசம்பர்|ஜனவரி|மாவட்ட|தாலுகா|காரணமாக|இருக்கும்|அடங்கும்|செய்ய|\d{4}")
SUB = re.compile(r"((?:[" + _T + r".]+\s+){1,3}?)(?:\d+/\d+\s*(?:கே\s*வி\s*)?)?துணை\s*மின்\s?நிலைய")
PLACE = re.compile(r"[" + _T + r"]+(?:பாளையம்|புரம்|நகர்|புதூர்|பட்டி|ூர்|மேடு|காலனி|வீதி|சாவடி|குளம்|பள்ளி)(?![" + _T + r"])")
SHORT = {"டிசம்பர்": "டிச.", "ஜனவரி": "ஜன.", "பிப்ரவரி": "பிப்.", "மார்ச்": "மார்ச்", "ஏப்ரல்": "ஏப்.", "மே": "மே", "ஜூன்": "ஜூன்", "ஜூலை": "ஜூலை",
         "ஆகஸ்ட்": "ஆக.", "செப்டம்பர்": "செப்.", "அக்டோபர்": "அக்.", "நவம்பர்": "நவ."}
OUT = re.compile(r"மின்\s?தடை|மின்சாரம்|வி?நியோக|பாதிக்க|தடைக்குள்")
PAGE = 10


def is_cut(spec):
    t = " ".join([str(spec.get("cat") or ""), str(spec.get("mini") or "")] + [str(x) for x in spec.get("hook") or []])
    return bool(re.search(r"மின்\s?(?:தடை|நிறுத்த|வெட்டு)", t)) and not CANCEL.search(t)


def _clause(s):
    few = s.count(",") + s.count(" மற்றும் ") < 2      # one or two places: only with a word that looks like a place and 'the current is off'
    s = PRE.sub("", s)
    s = re.sub(r"\s+ஒரு\s+(?:பகுதி|மண்டல)[" + _T + r"]*", " (ஒரு பகுதி) ", s)
    parts = [p for x in s.split(",") for p in re.split(r"\s+மற்றும்\s+(?!சுற்று|அத|அருகி)", x)]
    parts[-1] = TAIL.sub("", parts[-1])
    out = []
    for k, p in enumerate(parts):
        p = re.sub(r"^(?:மேலும்|அதேபோல்|இதேபோல்)\s+", "", re.sub(r"\s+", " ", p).strip(" .;:"))
        if k == len(parts) - 1 and ")" in p:
            p = p[:p.index(")") + 1]
        if len(re.sub(r"[\s.]", "", p)) >= 3 and len(p) <= 34 and len(p.split()) <= 6 and not NOT_AREA.search(p):
            out.append(p)
        elif p:
            return []      # something that is no area inside the list: not read safely
    return [] if few and not all(PLACE.search(a) for a in out) else out


def items_of(say):
    """the areas named in one sentence of the voice; [] when it is no list of areas (or not read safely)"""
    s = re.sub(r"\s+", " ", str(say or "")).strip().rstrip(".")
    if CLOCK.search(s) or not LIST_END.search(s) or not (OUT.search(s) or s.count(",") >= 2):
        return []
    out = []
    for c in re.split(r"(?<=பகுதிகளிலும்),\s*", s):
        got = _clause(c)
        if not got:
            return []
        out += got
    return out


def areas_of(sents):
    seen = []
    for x in sents:
        for a in items_of(x.get("say")):
            if a not in seen:
                seen.append(a)
    return seen


MONTH = {"நவ": 11, "டிச": 12, "ஜன": 1, "பிப்": 2, "மார்": 3, "ஏப்": 4, "மே": 5, "ஜூன்": 6, "ஜூலை": 7, "ஆக": 8, "செப்": 9, "அக்": 10}
_M = "(" + "|".join(MONTH) + ")"


def days_in(text):
    """{(month, day)} of the dates written in a text"""
    s = re.sub(r"<[^>]+>", "", str(text or ""))
    out = {(MONTH[m], int(d)) for m, d in re.findall(r"(?<![" + _T + r"])" + _M + r"[" + _T + r"]*\.?\s*(\d{1,2})(?!\d)", s)}
    out |= {(MONTH[m], int(d)) for d, m in re.findall(r"(?<!\d)(\d{1,2})\s+" + _M, s)}
    return out | {(int(m), int(d)) for d, m in re.findall(r"(?<!\d)(\d{1,2})[-./](\d{1,2})[-./]20\d\d", s)}


def caption_only(caption, known):
    """places the caption lists that the reel would not show"""
    sq = lambda t: re.sub(r"[\s.()]", "", t)
    have, out = sq(known), []
    for ln in str(caption or "").split("#")[0].splitlines():
        ln = re.sub(r"[" + _T + r". ]+துணை\s*மின்\s?நிலைய[" + _T + r"]*", " ", ln)
        names = PLACE.findall(ln)
        if ln.count(",") >= 3 and not re.search(r"பணிகள்|பழுது|மரக்கிளை", ln):      # a list line: every name of it
            for x in re.split(r"[,:;–]|\s-\s|\s+மற்றும்\s+", ln):
                x = TAIL.sub("", re.sub(r"\([^)]*\)", "", x)).strip(" .📍⚡•")
                if 3 <= len(sq(x)) and len(x) <= 30 and len(x.split()) <= 4 and not NOT_AREA.search(x) and not re.search(r"\d|பகுதி|செய்தி|கோவை|கோயம்புத்தூர்|சென்னை", x):
                    names.append(x)
        out += [n for n in names if sq(n) not in have and n not in ("கோயம்புத்தூர்", "ஊர்", "உள்ளூர்")]
    return list(dict.fromkeys(out))


_EMO = re.compile(r"[\U0001F000-\U0001FAFF\u2190-\u2BFF\uFE0F\u200d•]")


def _split(t):
    """at the commas outside brackets"""
    out, cur, deep = [], "", 0
    for c in t:
        deep += (c == "(") - (c == ")")
        if c == "," and deep <= 0:
            out.append(cur)
            cur = ""
        else:
            cur += c
    return out + [cur]


def caption_areas(caption):
    """every area of the caption's list lines (the caption holds the full notice), in order; None = one item is not surely an area"""
    out = []
    for ln in str(caption or "").split("#")[0].splitlines():
        ln = re.sub(r"\s+", " ", _EMO.sub(" ", re.sub(r"<[^>]+>", "", ln))).strip().rstrip(".")
        if len(_split(ln)) < 3 or re.search(r"பணிகள்|பழுது|மரக்கிளை|லிஃப்ட்|மொபைல்", ln):
            continue
        if CLOCK.search(ln) or not re.search(r"[" + _T + r"]", ln):
            if len(PLACE.findall(ln)) >= 2:
                return None      # a list mixed with the time: not read safely
            continue
        head = re.match(r"^[^,]*?(?::|\s[-–]\s)\s*(.+)$", ln)      # 'X துணை மின் நிலையம் - a, b' / 'பகுதிகள்: a, b'
        body = PRE.sub("", head[1] if head else ln)
        if re.search(r":|\s[-–]\s", body):
            m = re.match(r"^[^,]*?(?::|\s[-–]\s)\s*(.+)$", body)
            body = m[1] if m else body
        if re.search(r":|;|\s[-–]\s", body):
            return None
        parts = [q for x in _split(body) for q in re.split(r"\s+மற்றும்\s+(?!சுற்று|அத|அருகி)", x)]
        parts[-1] = TAIL.sub("", parts[-1])
        for q in parts:
            q = re.sub(r"\s+ஒரு\s+பகுதி$", " (ஒரு பகுதி)", q.strip(" .;-–"))
            if not q:
                continue
            if len(q) > 36 or len(q.split()) > 6 or q.count("(") != q.count(")") or len(re.sub(r"[\s.()]", "", q)) < 3 or NOT_AREA.search(q) \
                    or re.search(r"உட்பட|உள்ளிட்ட|பகுதிகள்|மக்கள்|செய்தி|\||கவனத்|பொறியாளர்|அதிகாரி|தெரிவி|அறிவி|இடம்$|சில$|^மேலும்|வரை$", q):
                return None
            if q not in out:
                out.append(q)
    return out or None


def _near(name, areas):
    import difflib
    sq = lambda t: re.sub(r"[\s.()\u0BCD-]|ஒரு பகுதி", "", t)
    n = sq(name)
    return any(n in sq(a) or sq(a) in n or difflib.SequenceMatcher(None, n, sq(a)).ratio() >= 0.8 for a in areas)


def compose(spec, sents):
    """(short sentences, all areas) or None"""
    if not is_cut(spec) or len(sents) < 3:
        return None
    lists = [i for i, x in enumerate(sents) if items_of(x.get("say"))]
    areas = areas_of(sents)
    full = caption_areas(spec.get("full_text"))
    if full and len(full) >= len(areas) and all(_near(a, full) for a in areas):      # the caption's list is the full one: the screen shows that
        areas = full
    if len(areas) < 4 or not lists or 0 in lists:
        return None
    for i, x in enumerate(sents):      # a comma list about areas that could not be read: nothing may be lost, the old way
        s = str(x.get("say") or "")
        if i and i not in lists and s.count(",") >= 2 and re.search(r"பகுதிக|ஆகிய இடங்|பாதிக்கப்படும்", s) and not CLOCK.search(s) and not re.search(r"பணிகள்|பழுது|மரக்கிளை", s):
            return None
    script = " ".join(str(x.get("say") or "") for x in sents)
    if not spec.get("full_text") or caption_only(spec["full_text"], " ".join(areas) + " " + script):
        return None      # owner 29 Dec ("data correct"): the caption lists a place this script left out - the count on the screen would be wrong
    if len(days_in(" ".join(str(h) for h in spec.get("hook") or []) + " . " + str(spec.get("mini")) + " . " + script)) > 1:
        return None      # headline and voice name different days
    shown = " ".join(areas) + " " + str(sents[0].get("say"))
    for i, x in enumerate(sents):      # EVERY place the script names is on the panel; one missing = the reel is made the old, full way
        s = re.sub(r"(?:[" + _T + r".]+\s+){1,3}(?:\d+/\d+\s*(?:கே\s*வி\s*)?)?துணை\s*மின்\s?நிலைய", " ", str(x.get("say") or ""))
        if i and any(w not in shown and not _near(w, areas) for w in PLACE.findall(s) if w not in ("கோயம்புத்தூர்", "ஊர்")):
            return None
        if i in lists and re.search(r"(?:[A-Za-z]|(?<![" + _T + r"])[" + _T + r"]{1,2})\.$", s.strip()):      # 'எச்.எஸ்.' cut the list in two
            return None
    spot = leads(spec, areas)
    first = dict(sents[0])
    bare = re.match(r"^\s*(?:கோவை|கோயம்புத்தூர்|சென்னை)(?:\s+மாவட்டத்தில்|யில்|ில்)\s+(?=நாளை|இன்று|டிசம்பர்|ஜனவரி|\d)", first["say"].replace("கோயம்புத்தூரில்", "கோயம்புத்தூர் மாவட்டத்தில்"))
    if bare and not re.search(r"பகுதிகளில்|சுற்றுப்|துணை", first["say"]):      # the first line names known places, not only the district
        rest = first["say"].replace("கோயம்புத்தூரில்", "கோயம்புத்தூர் மாவட்டத்தில்")[bare.end():]
        first["say"] = ", ".join(spot[:2]) + " உள்ளிட்ட பகுதிகளில் " + rest
    times = set(re.findall(r"\d+(?=[\d.:]*\s*மணி)", first["say"]))
    keep = [first]
    if not times:      # the first line has no clock time: the first later sentence that has it follows
        t = next((x for x in sents[1:] if CLOCK.search(str(x.get("say")))), None)
        if t is None:
            return None
        keep.append(dict(t))
        times = set(re.findall(r"\d+(?=[\d.:]*\s*மணி)", t["say"]))
    for x in sents[1:]:      # another time for some areas must be heard
        n = set(re.findall(r"\d+(?=[\d.:]*\s*மணி)", str(x.get("say"))))
        if n - times and not any(x.get("say") == k.get("say") for k in keep):
            keep.append(dict(x))
            times |= n
    if any("பராமரிப்" in str(x.get("say")) for x in sents) and not any("பராமரிப்" in k["say"] for k in keep):
        keep.append({"say": "பராமரிப்புப் பணிகள் காரணமாக மின்சாரம் நிறுத்தப்படுகிறது."})
    said = sum(len(k["say"].split()) for k in keep)
    lead = spot[:max(3, min(8, (54 - said) // 2))]      # about 45 s in all
    if len(lead) < len(areas):
        keep.append({"say": ", ".join(lead) + f" உள்ளிட்ட {len(areas)} பகுதிகளில் மின்சாரம் இருக்காது."})
        keep.append({"say": "முழுப் பட்டியல் திரையில் உள்ளது."})
    else:
        keep.append({"say": ", ".join(areas[:-1]) + f" மற்றும் {areas[-1]} பகுதிகளில் மின்சாரம் இருக்காது."})
    return [dict(k, caption=k["say"], fact="", card=None) for k in keep], areas


def leads(spec, areas):
    """the places to name first: those the news itself chose as its place (location), then the notice's order"""
    loc = [x.strip() for x in str(spec.get("location") or "").split(",")]
    short = [a for a in areas if len(a) <= 20 and "(" not in a] or list(areas)
    return [a for a in loc if a in short] + [a for a in short if a not in loc]


def heading(spec, sents, areas):
    """(hook lines, the yellow line under the panel): places on the cover, day and time always on the screen; unchanged when the
    date or the time is not plain"""
    old = [str(x) for x in (spec.get("hook") or ["", ""])][:2]
    first = str(sents[0].get("say"))
    d = re.search(r"(டிசம்பர்|ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்)\s+(\d{1,2})(?!\d)", first) or None
    clock = re.sub(r"<[^>]+>", "", old[1]) if len(old) > 1 else ""
    if not d or len(clock) > 34 or not re.fullmatch(r"\s*(?:காலை|மதியம்|பிற்பகல்|மாலை|இரவு)\s+[\d.:]+\D+\d[\d.:]*(?:\s*மணி)?(?:\s*வரை)?\s*", clock):
        return old, spec.get("mini")
    when = f"{SHORT[d[1]]} {d[2]} • " + re.sub(r"\s+முதல்\s+", " – ", clock.strip())
    if not re.search(r"பல(?:்வேறு)?\s*(?:பகுதி|இடங்)|\d+\s*(?:பகுதி|இடங்|துணை)|மாவட்ட", old[0]):      # it already names its place
        return old, when
    spot = leads(spec, areas)[:2]
    if len(spot[-1]) + len(spot[0]) > 27:
        spot = spot[:1]
    return [", ".join(spot) + " மின்தடை", when], when


def pages(areas):
    slot = lambda a: 2 if len(a) > 14 else 1
    out, cur, used = [], [], 0
    for a in areas:
        if cur and used + slot(a) > PAGE:
            out.append(cur)
            cur, used = [], 0
        cur.append(a)
        used += slot(a)
    if cur:
        out.append(cur)
    if len(out) > 1 and len(out[-1]) <= 2:      # no nearly empty last page
        out[-1] = out[-2][-3:] + out[-1]
        out[-2] = out[-2][:-3]
    return out


CSS = """
#cutp{position:absolute;left:70px;width:870px;top:470px;opacity:0;z-index:95;border-radius:28px;overflow:hidden;background:rgba(11,27,77,.95);border:4px solid #FFD21F;box-shadow:0 18px 50px rgba(0,0,0,.5)}
#cutp .hd{display:flex;justify-content:space-between;align-items:center;background:#FFD21F;color:#0B1B4D;padding:20px 30px 12px;font:900 48px 'NST','CT'}
#cutp .ls{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px 18px;padding:24px 30px 22px}
#cutp .it{color:#fff;font:800 38px/1.25 'NST','CT';padding:8px 0 4px 14px;white-space:nowrap;border-left:7px solid #E3151B}
#cutp .it.w{grid-column:1/3}
#mini{text-align:center}
.card,#sum{display:none!important}
"""
PANEL_JS = """<script>(function(){const old=window.renderAt,P=__PAGES__,N=__N__;
const E=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');const box=document.createElement('div');box.id='cutp';
box.innerHTML=P.map((p,i)=>'<div class="pp"><div class="hd"><span>மின்தடை: '+N+' பகுதிகள்</span><span>'+(P.length>1?(i+1)+' / '+P.length:'')+'</span></div><div class="ls">'
 +p.map(a=>'<div class="it'+(a.length>14?' w':'')+'">'+E(a)+'</div>').join('')+'</div></div>').join('');
document.body.appendChild(box);const pp=[...box.querySelectorAll('.pp')];let fit=false;
window.renderAt=function(t){old(t);if(!fit&&document.fonts.status==='loaded'){fit=true;pp.forEach(p=>{p.style.display='block';p.querySelectorAll('.it').forEach(e=>{
 let f=38;while(e.scrollWidth>e.clientWidth&&f>28){f--;e.style.fontSize=f+'px';}});p.style.display='none';});
 const m=document.getElementById('mini');if(m){let f=40;m.style.setProperty('font-size',f+'px','important');while(m.scrollWidth>m.clientWidth&&f>26){f--;m.style.setProperty('font-size',f+'px','important');}}}const a=D.hook_end,b=D.end_t-0.2,on=t>=a&&t<b;box.style.opacity=on?Math.min(1,(t-a)/0.3):0;
 if(on){const k=Math.min(P.length-1,Math.floor((t-a)/((b-a)/P.length)));pp.forEach((p,i)=>{p.style.display=i===k?'block':'none';});}};})();</script>"""


def panel(html, areas):
    import json
    if html.count("</body>") != 1:
        return html
    js = PANEL_JS.replace("__PAGES__", json.dumps(pages(areas), ensure_ascii=False)).replace("__N__", str(len(areas)))
    return html.replace("</style>", CSS + "</style>", 1).replace("</body>", js + "</body>", 1)
