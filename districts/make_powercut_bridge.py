"""ONE Apps Script for every power-cut page (owner 30 Nov: "powercut cities comes under one seperate ai setup and apps script"), made from
Kovai Minnal's bridge apps_script/Code.gs so every fix there reaches it.

    python districts/make_powercut_bridge.py      -> apps_script/Code.powercut.gs  (tests/test_powercut_bridge.py checks it is up to date)

It REPLACES the code of Salem's own script ("Salem Minnal bridge"): same Sheet, same URL, same BRIDGE_KEY - Salem keeps working unchanged
and the owner makes no new Sheet, script or key. Never Kovai's / Chennai's bridge.
  - the page is the ending of the key: "<BRIDGE_KEY>" = salem (as today), "<BRIDGE_KEY>.tiruvallur" = tiruvallur
  - a page only ever sees and changes its OWN rows (post_to "<District> Minnal"); another page's row is refused
  - e-mail tag POWERCUTMINNAL: no other bridge in the same Gmail reads its mails
Pages = EVERY district of districts.json except Chennai (its own full-news bridge), so the owner pastes the code ONCE: a new
power-cut city needs no new paste, only its key ending (owner 30 Nov: nothing is made and then changed again)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "apps_script" / "Code.gs"
DST = ROOT / "apps_script" / "Code.powercut.gs"
KOVAI_TIMER = re.compile(r"\n// ===== KOVAI JOBS TIMER \(start\).*?\n// ===== KOVAI JOBS TIMER \(end\) =====\n", re.S)
FIRST = "salem"      # the page whose script this is: the bare BRIDGE_KEY stays its key


def pages():
    """Salem (the bare key) + every district except Chennai, which has its own full-news bridge. Never depends on which pages are made: the
    pasted script stays the same when a new city starts (30 Nov: adding Madurai's entry changed the generated code)."""
    ds = json.loads((ROOT / "districts" / "districts.json").read_text(encoding="utf-8"))["districts"]
    return {k: ds[k] for k in [FIRST] + sorted(k for k in ds if k not in (FIRST, "chennai", "coimbatore"))}


def build():
    ps = pages()
    assert FIRST in ps
    t = SRC.read_text(encoding="utf-8")

    def rep(old, new, n=1):
        nonlocal t
        c = t.count(old)
        if c != n:
            raise SystemExit(f"make_powercut_bridge: expected {n} x {old[:70]!r} in Code.gs, found {c} - update districts/make_powercut_bridge.py")
        t = t.replace(old, new)

    labels = ", ".join(f"{k}: '{d['name_ta']}'" for k, d in ps.items())
    names_re = "|".join(re.escape(d["name_en"]).replace("\\ ", " ") for d in ps.values())
    rep(" * Kovai Minnal bridge (Coimbatore district page கோவை மின்னல்) – copied from the Namakkal News360 bridge.",
        f" * POWER-CUT PAGES bridge (one script for every power-cut page, {len(ps)} districts ready: the key's ending is the page)\n"
        " * MADE BY districts/make_powercut_bridge.py FROM Code.gs, do not edit. It replaces the code of Salem's own script.")
    rep("var PAGE_LABEL = { coimbatore: 'கோவை மின்னல்' };",
        "var PAGE_LABEL = { " + labels + " };\n"
        "var PAGE_OF = " + json.dumps({d["name_en"]: k for k, d in ps.items()}, ensure_ascii=False) + ";\n"
        "var FIRST_PAGE = '" + FIRST + "';      // the bare BRIDGE_KEY is this page's key\n"
        "var PAGE = '';                  // the page of this request (from its key); '' = a timer / e-mail job of the script itself\n"
        "function mine_(r) { return !PAGE || targets_(r.post_to)[0] === PAGE; }\n"
        "function notMine_(r) { return { ok: false, error: 'row of another page (' + r.post_to + ')' }; }")
    rep("var PAGE_COL = { coimbatore: C.coimbatore_link };", "var PAGE_COL = { " + ", ".join(f"{k}: C.coimbatore_link" for k in ps) + " };")
    rep("""  var key = props_().getProperty('BRIDGE_KEY');
  return key && e && e.parameter && e.parameter.key === key;
""", """  var key = props_().getProperty('BRIDGE_KEY'), k = e && e.parameter && e.parameter.key;
  PAGE = '';
  if (!key || !k) return false;
  if (k === key) { PAGE = FIRST_PAGE; return true; }
  for (var p in PAGE_LABEL) if (k === key + '.' + p) { PAGE = p; return true; }
  return false;
""")
    rep("function targets_(postTo) {\n  return ['coimbatore'];\n}",
        "function targets_(postTo) {\n  var k = PAGE_OF[String(postTo || '').trim()];\n  return k ? [k] : [];\n}")
    rep("  return targets_(r.post_to).every(function (p) {", "  var ts = targets_(r.post_to);\n  if (!ts.length) return true;      // no known page: never posted by any page\n  return ts.every(function (p) {")
    # one bot for every power-cut page (powercut-bot): a page without its own saved token uses Salem's, so a new city needs no new property
    rep("  var t = props_().getProperty('IG_TOKEN_' + String(page).toUpperCase());\n  if (!t) throw",
        "  var t = PAGE_LABEL[page] && (props_().getProperty('IG_TOKEN_' + String(page).toUpperCase()) || props_().getProperty('IG_TOKEN_' + FIRST_PAGE.toUpperCase()));\n  if (!t) throw")
    rep("'kovaiminnal/ready/'", "'powercutminnal/ready/'")      # e-mailed pictures / reels never land in Kovai's own folder
    rep("'kovaiminnal/src/'", "'powercutminnal/src/'")
    rep("FormApp.create('Kovai Minnal - permission test')", "FormApp.create('Power Cut - permission test')")
    # every page reads its own link name (<page>_link) from the one link column
    rep("  for (var k in C) o[k] = String(values[C[k] - 1] || '');\n  return o;",
        "  for (var k in C) o[k] = String(values[C[k] - 1] || '');\n  var pg = targets_(o.post_to)[0];\n  if (pg) o[pg + '_link'] = o.coimbatore_link;\n  return o;")
    # reads: own rows only
    rep("    if (!r.story_id || !r.slides_spec || !r.images) continue;", "    if (!mine_(r) || !r.story_id || !r.slides_spec || !r.images) continue;")
    rep("    if (r.post_status === 'Auto images' && r.prompts) {", "    if (mine_(r) && r.post_status === 'Auto images' && r.prompts) {")
    rep("    if (!r.story_id || (st.indexOf('posted') !== 0 && st.indexOf('partly') !== 0)) continue;",
        "    if (!mine_(r) || !r.story_id || (st.indexOf('posted') !== 0 && st.indexOf('partly') !== 0)) continue;")
    rep("reel_link: r.reel_link, coimbatore_link: r.coimbatore_link, spare_link: r.spare_link });",
        "reel_link: r.reel_link, coimbatore_link: r.coimbatore_link, spare_link: r.spare_link });\n"
        "    var pg = targets_(r.post_to)[0];\n    if (pg) out[out.length - 1][pg + '_link'] = r[pg + '_link'];")
    rep("  var from = Math.max(2, last - 149);", "  var from = Math.max(2, last - 599);      // the last 600 rows of all pages together (a power-cut page writes about one row a day)")
    rep("""  return data.map(function (v, i) {
    var r = rowObj_(v, from + i);
    return { story_id""", """  return data.map(function (v, i) { return rowObj_(v, from + i); }).filter(mine_).map(function (r) {
    return { story_id""")
    # writes: own rows only
    rep("  var label = PAGE_LABEL[b.page] || b.page;\n  var kindLabel", "  if (!mine_(r)) return notMine_(r);\n  var label = PAGE_LABEL[b.page] || b.page;\n  var kindLabel")
    rep("  var key = 'ERR_' + b.row + '_' + b.page + '_' + b.kind;", "  if (!mine_(r)) return notMine_(r);\n  var key = 'ERR_' + b.row + '_' + b.page + '_' + b.kind;")
    rep("  if (String(r) !== String(b.story_id)) return { ok: false, error: 'row does not match ' + b.story_id };",
        "  if (String(r) !== String(b.story_id)) return { ok: false, error: 'row does not match ' + b.story_id };\n"
        "  var own = rowObj_(sh.getRange(b.row, 1, 1, NCOLS).getValues()[0], b.row);\n  if (!mine_(own)) return notMine_(own);")
    rep("    if ((b.ids || []).indexOf(r.story_id) < 0) continue;\n    var page", "    if (!mine_(r) || (b.ids || []).indexOf(r.story_id) < 0) continue;\n    var page")
    rep("  var no = nextStoryNo_(sh);\n  var now = new Date();",
        "  var foreign = stories.filter(function (st) { return !mine_(st); });\n"
        "  if (foreign.length) return { ok: false, error: 'story of another page (' + foreign[0].post_to + ')' };\n"
        "  var no = nextStoryNo_(sh);\n  var now = new Date();")
    rep("  ['COIMBATORE'].forEach(function (p) {", "  " + json.dumps([k.upper() for k in ps]) + ".forEach(function (p) {")
    rep("""  if (!/^Kovai Minnal\\s*$/.test(st.post_to)) p.push("post_to must be 'Kovai Minnal' (the only page; Coimbatore-district news only)");""",
        "  if (!/^(" + names_re + ")\\s*$/.test(st.post_to)) p.push(\"post_to must be one power-cut page name, e.g. 'Salem Minnal'\");")
    rep("var MANUAL_LAST = 'மேலும் செய்திகளுக்கு கோவை மின்னல் பக்கத்தை பின்தொடருங்கள்.';", "var MANUAL_LAST = '';      // each page has its own closing line (written by the writer)")
    # a ready reel e-mailed by the owner goes to the first page, as in Salem's own script
    first = ps[FIRST]
    rep("  return 'coimbatore';", "  return FIRST_PAGE;")
    rep("  var defPage = 'coimbatore';", "  var defPage = FIRST_PAGE;")
    rep("  var to = 'Kovai Minnal';", f"  var to = '{first['name_en']}';")
    rep("கோவை செய்திகள்", "மின்தடை செய்திகள்", t.count("கோவை செய்திகள்"))
    t, k = KOVAI_TIMER.subn("", t)      # Kovai's job timer never goes into another script
    if k != 1:
        raise SystemExit(f"make_powercut_bridge: expected 1 KOVAI JOBS TIMER block in Code.gs, found {k}")
    if t.count("KOVAIMINNAL") < 10:
        raise SystemExit("make_powercut_bridge: e-mail tags not found - check the e-mail subjects")
    t = t.replace("KOVAIMINNAL", "POWERCUTMINNAL")
    return t


if __name__ == "__main__":
    out = build()
    if "--check" in sys.argv:
        sys.exit(0 if DST.exists() and DST.read_text(encoding="utf-8") == out else "apps_script/Code.powercut.gs is out of date: python districts/make_powercut_bridge.py")
    DST.write_text(out, encoding="utf-8")
    print("written", DST.relative_to(ROOT))
