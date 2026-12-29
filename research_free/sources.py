"""Fetch Coimbatore district news candidates. Free sources only; polite 1.5 s gaps. Used inside GitHub Actions."""
import re, time, html, json
import requests
UA = {"User-Agent": "Mozilla/5.0 (compatible; KovaiMinnal-research/1.0)"}
DISTRICT = "tamil-nadu-district-news-coimbatore"      # Dinamalar's Coimbatore district page
LIST_URL = "https://www.dinamalar.com/news/" + DISTRICT


def _get(u):
    time.sleep(1.5)
    r = requests.get(u, headers=UA, timeout=40)
    r.raise_for_status()
    return r.text


def candidate_links(limit=15):
    h = _get(LIST_URL)
    links = []
    for m in re.finditer(r'href="(/news/[^"#?]+?/\d{6,})"', h):
        u = "https://www.dinamalar.com" + m.group(1)
        if u not in links:
            links.append(u)
    # 27 Oct: only the first 8 stories are <a href> links; the rest of the district list sits in the page data as
    # '/news/tamil-nadu-district-news-coimbatore/<id>/<slug>'
    for m in re.finditer(r'/news/(' + DISTRICT + r')/(?:(\d{6,})/([a-z0-9-]+)|([a-z0-9-]+)/(\d{6,}))', h):
        slug, nid = (m.group(3), m.group(2)) if m.group(2) else (m.group(4), m.group(5))
        u = f"https://www.dinamalar.com/news/{m.group(1)}/{slug}/{nid}"
        if u not in links:
            links.append(u)
    return links[:limit]


def article(url):
    """returns dict(title, published, text) parsed from the page"""
    h = _get(url)
    def g(pat):
        m = re.search(pat, h)
        return html.unescape(m.group(1)).strip() if m else ""
    nid = (re.search(r"/(\d{6,})/?$", url) or re.search(r"/(\d{6,})/", url) or [None, ""])[1]
    own = own_story(h, nid)
    title = own.get("title") or g(r'"newstitle"\s*:\s*"([^"]+)"') or g(r"<title>([^<]+)</title>")
    pub = g(r'"publisheddate"\s*:\s*"([^"]+)"')
    # owner 31 Oct (Namakkal RN-241): the WHOLE article. Dinamalar keeps it in "newsdescription"; the old page-line reading kept only lines over
    # 60 letters, and Dinamalar breaks its text into short lines - 26-59% of many articles was lost (RN-241 lost the town, the date and the end)
    # owner 4 Dec (Kovai RN-544/545/547/555): since 3 Dec the story's own text is detailnews.detailpage[newsid].descriptions and
    # "newsdescription" belongs to OTHER stories (the trending cards: Delhi, Ramanathapuram...) - they were written and posted as ours.
    # Only text that belongs to the link's own newsid is taken.
    text = own.get("text") or max((json_field(h, k, nid) for k in ("newsdescription", "articleBody")), key=len)
    if len(text) < 200:
        text = max(text, article_paragraphs(h), key=len)
    if len(text) < 200:
        text = max(text, long_lines(h), key=len)
    if not own.get("text") and text and not shares_title(title, text):
        text = ""      # 4 Dec: a text that names nothing of the headline is another story of the page - no text (the writer refuses), never a wrong news
    # 29 Dec: Dinamalar's "read also" card ({'title': 'இதையும் படிங்க', ... 'newstitle': another story}) stood in the middle of the text
    text = "\n".join(l for l in text.split("\n") if not re.match(r"\s*\{'title':.*'newstitle':", l))
    return {"url": url, "title": title, "published": pub, "text": text.strip()}


def shares_title(title, text):
    """True when the text's opening names at least two words of the headline (one when the headline has fewer than 3; word stems of
    4 letters, Tamil or English - one shared stem alone is often chance: 'இயக்க' / 'இயக்குனர்')"""
    stems = lambda t: {w[:4] for w in re.findall(r"[஀-௿a-zA-Z]{4,}", (t or "").lower())}
    a = stems(title)
    return not a or len(a & stems((text or "")[:2500])) >= (2 if len(a) >= 3 else 1)


def clean_body(s):
    """article HTML / text -> plain paragraphs. <br> and </p> start a new paragraph; the paper's own line breaks inside a paragraph are joined
    (Dinamalar: 'அரசு பஸ்சை\nசிறைபிடித்தனர்' is one sentence)"""
    s = re.sub(r"(?i)<\s*br\s*/?\s*>|<\s*/?\s*p(?:\s[^>]*)?>", "\n\n", html.unescape(s or "").replace("\r", ""))
    s = re.sub(r"<[^>]+>", " ", s).replace("\u00a0", " ")
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n[ \t]*\n", s)]
    return "\n".join(p for p in paras if p)


def own_story(h, nid):
    """Dinamalar since 3 Dec 2026: {"detailpage":[{"newsid":<id>,"newstitle":..., "descriptions":[paragraphs]}]} - the title and the
    whole text of THIS story ({} when the page has no such block)"""
    if not nid:
        return {}
    m = re.search(r'"detailpage"\s*:\s*\[\s*\{\s*"newsid"\s*:\s*"?%s\b' % re.escape(nid), h)
    if not m:
        return {}
    seg = h[m.start():m.start() + 300000]
    nxt = re.search(r'\}\s*,\s*\{\s*"newsid"\s*:', seg)      # never read into the next story of the list
    seg = seg[:nxt.start()] if nxt else seg
    out = {}
    t = re.search(r'"newstitle"\s*:\s*"((?:[^"\\]|\\.)*)"', seg)
    if t:
        try:
            out["title"] = html.unescape(json.loads('"' + t.group(1) + '"')).strip()
        except ValueError:
            pass
    d = re.search(r'"descriptions"\s*:\s*(?=\[)', seg)
    if d:
        try:
            paras, _ = json.JSONDecoder().raw_decode(seg, d.end())
            if isinstance(paras, list):
                out["text"] = clean_body("<br><br>".join(str(p) for p in paras))
        except ValueError:
            pass
    return out


def json_field(h, key, nid=None):
    """a text field of the page's own data ("newsdescription", "articleBody") as clean paragraphs, '' if missing. With nid: only a field
    whose nearest "newsid" before it is this story's (4 Dec: the trending cards' newsdescription is another story)"""
    for m in re.finditer(r'"%s"\s*:\s*"((?:[^"\\]|\\.){40,})"' % key, h):
        if nid and key == "newsdescription":
            ids = re.findall(r'"newsid"\s*:\s*"?(\d+)', h[max(0, m.start() - 3000):m.start()])
            if not ids or ids[-1] != str(nid):
                continue
        try:
            return clean_body(json.loads('"' + m.group(1) + '"'))
        except ValueError:
            continue
    return ""


BODY_TAG = re.compile(r'<(?:div|section)[^>]+(?:itemprop="articleBody"|class="[^"]*(?:article[-_ ]?(?:body|content|desc)|story[-_ ]?(?:body|content|details)|'
                      r'news[-_ ]?(?:body|content|detail)|entry-content|post-content|td-post-content)[^"]*")[^>]*>|<article[^>]*>', re.I)


# owner 31 Oct (Coimbatore RN-102, a Thanthi TV 'breaking' page with only a headline, a video and hashtags): the 'Also Read' /
# related-story cards (other stories' headlines) were taken as the article's text. Everything from that heading on is not the story.
RELATED = re.compile(r">\s*(?:Also Read|Related (?:News|Stories|Articles)|Read More|இதையும் படிக்க|இதையும் படியுங்கள்|"
                     r"தொடர்புடைய செய்திகள்|மேலும் படிக்க)\s*<")


def article_paragraphs(h):
    """every paragraph INSIDE the article body (short ones too) - never the page's side columns or other stories"""
    h2 = re.sub(r"<(style|script|noscript|svg|aside|figure|nav|footer)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    m = BODY_TAG.search(h2)
    if not m:
        return ""
    seg = RELATED.split(h2[m.start():m.start() + 80000], maxsplit=1)[0]
    paras = [clean_body(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", seg, re.S)]
    seen, out = set(), []
    for p in paras:
        if p and re.search(r"[\u0B80-\u0BFF]", p) and p not in seen:
            seen.add(p); out.append(p)
    return "\n".join(out)


def long_lines(h):
    """last resort for a page without article data or body: its long Tamil lines - never the related-story cards, headings or links"""
    h2 = re.sub(r"<(style|script|noscript|svg)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h2 = RELATED.split(h2, maxsplit=1)[0]
    h2 = re.sub(r"<(h[1-6]|a|figcaption|time|button|nav|header|footer)\b[^>]*>.*?</\1>", " ", h2, flags=re.S | re.I)
    paras = [html.unescape(x).strip() for x in re.sub(r"<[^>]+>", "\n", h2).split("\n")]
    paras = [re.sub(r"\s+", " ", x) for x in paras if len(x) > 60 and re.search(r"[\u0B80-\u0BFF]", x) and "{" not in x and "css-" not in x]
    seen, out = set(), []
    for x in paras:
        if x not in seen:
            seen.add(x); out.append(x)
    return "\n".join(out)
