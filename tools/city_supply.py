"""Which city is worth a power-cut page? (owner 30 Nov: "correct ah compare pannanum, chinna chinna oorum")

    python3 tools/city_supply.py          # last 35 days, every district (about 5 minutes, no key, no AI, nothing written)
    python3 tools/city_supply.py 14       # last 14 days

Reads the day-by-day article lists (sitemaps) of Dinamani and Dinamalar, so EVERY small town's notice is counted, opens each power-cut notice and
counts the different cut days that were printed BEFORE the day (only those can be posted). District = the paper's own address.
The state-wide lists (Samayam / ABP / News18) come on top. A Google search by district name is NOT a measure (30 Nov: it said Tiruvallur 0,
the papers had 4 postable days)."""
import collections, datetime, re, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
CUT = re.compile(r"மின்-?\s*தடை|மின்-?நிறுத்த|மின்வெட்டு|power-?(cut|outage|shut|supply|off|suspen|interrupt)|electricity-(cut|outage|shut|suspen)")
NOT = re.compile(r"disconnect|misus|uninterrupted|cyclone|fire|protest|block|demand|suffer|affect|impact|damage|pole|theft|bill|connection|siege|petition"
                 r"|complain|frequent|continu|unannounced|agitation|minister|issues|darkness|plung|relaxed|bank|transformer|patient|hospital|student|exam"
                 r"|பாதிப்ப|அவதி|மறியல்|போராட்ட|புகாா்|அடிக்கடி")
ALIAS = {"tanjore": "thanjavur", "tuticorin": "thoothukudi", "pudukottai": "pudukkottai", "thirupattur": "tirupathur", "thiruvarur": "tiruvarur",
         "thiruvallur": "tiruvallur", "villupuram": "viluppuram", "thirunelveli": "tirunelveli", "tirupur": "tiruppur", "trichirappalli": "trichy",
         "kanniyakumari": "kanyakumari", "kancheepuram": "kanchipuram", "edition-thirunelveli": "tirunelveli", "edition-vellore": "vellore"}


def district_of(u):
    """-> (district key, the address part that names the story) or (None, '')"""
    u = urllib.parse.unquote(u)
    m = re.search(r"dinamani\.com/(?:all-editions/)?(?:(edition-[a-z]+)/)?([a-z-]+)?/?20\d\d/\w+/\d+/(.*)", u)
    k, s = ((m[2] or m[1] or ""), m[3]) if m else (None, "")
    if not m:
        m = re.search(r"dinamalar\.com/(?:amp/)?news/tamil-nadu-district-news-([a-z-]+?)/(.*)", u)
        k, s = (m[1], m[2]) if m else (None, "")
    return (ALIAS.get(k, k), s)


def is_notice(slug):
    return bool(CUT.search(slug)) and not NOT.search(slug)


def main(days):
    sys.path[:0] = [str(ROOT / "research_free"), str(ROOT / "poster")]
    import allnews, powercut
    F, s, todo = powercut.fr(), requests.Session(), []
    s.headers["User-Agent"] = "Mozilla/5.0"
    for i in range(days):
        d = datetime.date.today() - datetime.timedelta(days=i)
        for u in (f"https://www.dinamani.com/sitemap/sitemap-daily-{d}.xml", f"https://www.dinamalar.com/sitemapxml/sitemap_{d:%d-%m-%Y}.xml"):
            try:
                t = s.get(u, timeout=60).text
            except Exception as e:
                print("not read:", u, str(e)[:60])
                continue
            for x in re.findall(r"<loc>(https?://[^<]+)</loc>", t):
                k, slug = district_of(x)
                if k and is_notice(slug):
                    todo.append((k, str(d), x))
            time.sleep(0.5)

    def one(x):
        k, fd, u = x
        try:
            a = allnews.article_any(u)
        except Exception:
            return None
        if not F.is_power_cut(a.get("title") or ""):
            return None
        pub = a.get("published") or fd
        day = F.cut_day(a["title"], pub)[0] or F.cut_day((a.get("text") or "")[:260], pub)[0]
        return k, str(day or ""), (pub[:10] if re.match(r"20\d\d", pub) else fd), a["title"]
    with ThreadPoolExecutor(4) as ex:
        rows = [r for r in ex.map(one, todo) if r]
    post, same, names = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(list)
    for k, day, pub, title in rows:
        (post if day and day > pub else same)[k].add(day)
        if day and day > pub:
            names[k].append(re.sub(r"\s+", " ", title)[:40])
    print(f"last {days} days | district | days that could be posted | notices | same-day only | some titles")
    for k in sorted(set(post) | set(same), key=lambda k: -len(post[k])):
        print(f"{k:16} {len(post[k]):3} {len(names[k]):4} {len(same[k] - post[k]):3}   {'; '.join(names[k][:3])}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 35)
