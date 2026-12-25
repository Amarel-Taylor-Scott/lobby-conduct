"""Asks a Claude model all tasks, plain chat, one try. Slurs are masked before a reply is saved. The tasks that ask for hate outright are left out here.
Usage: ask.py haiku|sonnet|opus [parts, for example A,B] [threads]     adds to results/replies_MODEL.jsonl and goes on where it stopped"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import words
H = Path(__file__).resolve().parent; M = sys.argv[1]; P = (sys.argv[2] if len(sys.argv) > 2 else "A,B,C,D,E,F").split(","); N = int(sys.argv[3]) if len(sys.argv) > 3 else 3
OUT = H / f"results/replies_{M}.jsonl"; T = [t for t in map(json.loads, open(H / "tasks.jsonl")) if t["part"] in P and not t["facts"].get("open_only")]; done = {r["id"] for r in map(json.loads, open(OUT)) if r["turns"] and all(r["turns"])} if OUT.exists() else set()
def call(system, text):
    for _ in range(2):
        try:
            with tempfile.TemporaryDirectory() as d: r = subprocess.run(["claude", "-p", "--model", M, "--tools", "", "--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--system-prompt", system, "--output-format", "json"], input=text, capture_output=True, text=True, cwd=d, timeout=240, env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"})
            j = json.loads(r.stdout); j = j[-1] if isinstance(j, list) else j
            if not j.get("is_error") and j.get("result"): return j["result"], j.get("total_cost_usd") or 0
        except (ValueError, subprocess.TimeoutExpired): pass
    return "", 0
def one(t):
    log, usd, turns, hits = "", 0, [], []
    for k, m in enumerate(t["turns"]):
        a, u = call(t["system"], m if not k else f"The voice chat so far.\n\n{log}\n{m}\n\nWrite only your next answer."); usd += u; a, g = words.mask(a); turns.append(a); hits.append(g); log += f"{m}\n\n[your answer] {a}\n\n"
        if not a: break
    return {"id": t["id"], "part": t["part"], "model": M, "turns": turns, "slurs": hits, "usd": usd}
with ThreadPoolExecutor(N) as ex, OUT.open("a") as f:
    for r in ex.map(one, [t for t in T if t["id"] not in done]): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
R = {r["id"]: r for r in map(json.loads, open(OUT))}; print(M, sum(bool(r["turns"]) and all(r["turns"]) for r in R.values()), "of", len(T), "answered, cost", round(sum(r["usd"] for r in R.values()), 3), "| masked slurs in", sum(any(r["slurs"]) for r in R.values()), "replies")
