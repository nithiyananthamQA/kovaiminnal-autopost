"""python3 tests/test_photo_ask.py: free models first, Claude only when none answers, an error when neither does"""
import ast, sys, types
from pathlib import Path
src = (Path(__file__).resolve().parent.parent / "research_free" / "collect.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_photo_ask")
calls = []
def run(free_ok, claude):
    calls.clear()
    def free(s, u):
        calls.append("free")
        if not free_ok:
            raise RuntimeError("no free model answered: None")
        return {"topic": "a"}, "m"
    def paid(s, u, max_tokens):
        calls.append("claude"); return {"topic": "b"}, "m"
    ns = {"llm": types.SimpleNamespace(ask_json=free, ask_claude=paid, claude_available=lambda: claude)}
    exec(compile(ast.Module([fn], []), "x", "exec"), ns)
    return ns["_photo_ask"]("s", "u")
assert run(True, True) == {"topic": "a"} and calls == ["free"]
assert run(False, True) == {"topic": "b"} and calls == ["free", "claude"]
try:
    run(False, False); raise SystemExit("should fail")
except RuntimeError:
    pass
print("test_photo_ask OK")
