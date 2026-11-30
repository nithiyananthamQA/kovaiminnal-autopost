"""owner 30 Nov: ONE Apps Script for every power-cut page (apps_script/Code.powercut.gs). Salem keeps its URL and key; a page sees and changes
only its own rows. Run with node and fake Google services (no network)."""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "districts"))
import make_powercut_bridge as M      # noqa: E402

GS = ROOT / "apps_script" / "Code.powercut.gs"
KEY = "k" * 32


def row(n, page, status="Queued", link="", reel="", **kw):
    r = [""] * 31
    vals = {1: f"RN-{n}", 2: "29 Nov 2026, 10:00", 4: f"தலைப்பு {n}", 5: f"head {n}", 10: f"https://x/{n}", 19: page, 21: "s", 22: '{"carousel": false}',
            23: status, 26: link, 27: reel, 30: "p", 31: '["https://img/1.jpg"]'}
    vals.update({int(k[1:]): v for k, v in kw.items()})
    for c, v in vals.items():
        r[c - 1] = v
    return r


def run(gs, rows, calls):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f, tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as js:
        json.dump({"rows": rows, "props": {"BRIDGE_KEY": KEY}, "calls": calls}, f)
        js.write(Path(gs).read_text(encoding="utf-8"))
    p = subprocess.run(["node", str(ROOT / "tests" / "powercut_bridge_harness.js"), js.name, f.name], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-800:]
    return json.loads(p.stdout)


class UpToDate(unittest.TestCase):
    def test_made_from_code_gs(self):
        self.assertEqual(GS.read_text(encoding="utf-8"), M.build(), "run: python districts/make_powercut_bridge.py")

    def test_pages(self):
        self.assertEqual(sorted(M.pages()), ["salem", "tiruvallur"])


@unittest.skipUnless(shutil.which("node"), "node not installed")
class OneScriptManyPages(unittest.TestCase):
    ROWS = [row(1, "Salem Minnal"), row(2, "Tiruvallur Minnal"), row(3, "Salem Minnal", "Posted", reel="சேலம் மின்னல்: https://ig/3"),
            row(4, "Tiruvallur Minnal", "Auto images"), row(5, "Salem Minnal", "Auto images"),
            row(6, "Tiruvallur Minnal", "Posted", reel="திருவள்ளூர் மின்னல்: https://ig/6"), row(7, "Erode Minnal")]

    def ids(self, key, action):
        return [r["story_id"] for r in run(GS, self.ROWS, [{"key": key, "get": {"action": action}}])["out"][0]["rows"]]

    def test_keys(self):
        bad = [KEY + ".erode", KEY + ".", KEY + "x", "", KEY + ".constructor", "." + "tiruvallur"]
        out = run(GS, self.ROWS, [{"key": k, "get": {"action": "queue"}} for k in bad])["out"]
        self.assertTrue(all(o == {"ok": False, "error": "unauthorized"} for o in out), out)

    def test_each_page_reads_only_its_rows(self):
        self.assertEqual(self.ids(KEY, "queue"), ["RN-1"])
        self.assertEqual(self.ids(KEY + ".tiruvallur", "queue"), ["RN-2"])
        self.assertEqual(self.ids(KEY, "recent"), ["RN-1", "RN-3", "RN-5"])
        self.assertEqual(self.ids(KEY + ".tiruvallur", "recent"), ["RN-2", "RN-4", "RN-6"])
        self.assertEqual(self.ids(KEY, "posted_rows"), ["RN-3"])
        self.assertEqual(self.ids(KEY + ".tiruvallur", "posted_rows"), ["RN-6"])
        self.assertEqual(self.ids(KEY, "autoPending"), ["RN-5"])
        self.assertEqual(self.ids(KEY + ".tiruvallur", "autoPending"), ["RN-4"])

    def test_posted_marks_the_row_and_leaves_the_queue(self):
        t = KEY + ".tiruvallur"
        d = run(GS, self.ROWS, [{"key": t, "post": {"action": "posted", "row": 3, "page": "tiruvallur", "kind": "reel", "permalink": "https://ig/2", "caption": "c"}},
                                {"key": t, "get": {"action": "queue"}}])
        self.assertTrue(d["out"][0]["ok"])
        self.assertEqual(d["rows"][1][22], "Posted")
        self.assertEqual(d["rows"][1][26], "திருவள்ளூர் மின்னல்: https://ig/2")
        self.assertEqual(d["out"][1]["rows"], [])
        self.assertTrue(all("POWERCUTMINNAL" in m for m in d["mails"]))

    def test_a_page_never_changes_another_pages_row(self):
        t = KEY + ".tiruvallur"
        calls = [{"key": t, "post": {"action": "posted", "row": 2, "page": "tiruvallur", "kind": "reel", "permalink": "x", "caption": "c"}},
                 {"key": t, "post": {"action": "error", "row": 2, "page": "tiruvallur", "kind": "reel", "error": "x"}},
                 {"key": t, "post": {"action": "setImages", "row": 6, "story_id": "RN-5", "images": ["x"]}},
                 {"key": t, "post": {"action": "addStories", "stories": [{"post_to": "Salem Minnal", "tamil_headline": "x"}]}},
                 {"key": t, "post": {"action": "repost", "ids": ["RN-3"]}}]
        d = run(GS, self.ROWS, calls)
        self.assertEqual([o["ok"] for o in d["out"]], [False, False, False, False, True])
        self.assertEqual(d["out"][4]["reposted"], [])
        self.assertEqual(d["rows"], self.ROWS)

    def test_add_stories_numbers_are_shared_and_unique(self):
        st = lambda p: {"post_to": p, "tamil_headline": "h", "slides_spec": {}, "images": ["i"], "prompts": "p"}
        d = run(GS, self.ROWS, [{"key": KEY + ".tiruvallur", "post": {"action": "addStories", "stories": [st("Tiruvallur Minnal")]}},
                                {"key": KEY, "post": {"action": "addStories", "stories": [st("Salem Minnal")]}}])
        self.assertEqual([o["first"] for o in d["out"]], ["RN-8", "RN-9"])


if __name__ == "__main__":
    unittest.main()
