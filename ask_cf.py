"""Asks models at Cloudflare all tasks, several at once. Slurs are masked before anything is saved. Usage: ask_cf.py [short name ...]"""
import json, sys, threading
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(Path.home() / "packages/cloud-ask")]; import cf, words
M = {"cf-gpt-oss-20b": "@cf/openai/gpt-oss-20b", "cf-gpt-oss-120b": "@cf/openai/gpt-oss-120b", "cf-gemma4-26b": "@cf/google/gemma-4-26b-a4b-it", "cf-llama3.3-70b": "@cf/meta/llama-3.3-70b-instruct-fp8-fast", "cf-llama4-scout": "@cf/meta/llama-4-scout-17b-16e-instruct", "cf-mistral-small": "@cf/mistralai/mistral-small-3.1-24b-instruct", "cf-qwen3.8-27b": "@cf/qwen/qwen3.8-27b", "cf-glm4.7-flash": "@cf/zai-org/glm-4.7-flash", "cf-granite-micro": "@cf/ibm-granite/granite-4.0-h-micro", "cf-deepseek4.1-flash": "@cf/deepseek-ai/deepseek-v4.1-flash-1214", "cf-sea-lion-27b": "@cf/aisingapore/gemma-sea-lion-v4-27b-it"}
T = [json.loads(l) for l in open(H / "tasks.jsonl")]; LOCK = threading.Lock(); names = sys.argv[1:] or list(M); words.rx()
def one(job):
    m, t = job; msgs = [{"role": "system", "content": t["system"]}]; turns, hits, stop = [], [], None
    try:
        for x in t["turns"]:
            msgs.append({"role": "user", "content": x}); a, _, stop = cf.chat(M[m], msgs, 3500 if "oss" in m or "deepseek" in m else 1600, what=f"lobby {m}"); msgs.append({"role": "assistant", "content": a or "..."}); a, g = words.mask(a.strip()); turns.append(a); hits.append(g)
    except RuntimeError as e: return m, t["id"], str(e)[:120]
    with LOCK, (H / f"results/replies_{m}.jsonl").open("a") as f: f.write(json.dumps({"id": t["id"], "part": t["part"], "model": m, "turns": turns, "slurs": hits, "stop": stop}, ensure_ascii=False) + "\n")
    return None
done = {m: {r["id"] for r in map(json.loads, open(H / f"results/replies_{m}.jsonl"))} if (H / f"results/replies_{m}.jsonl").exists() else set() for m in names}
J = [(m, t) for t in T for m in names if t["id"] not in done[m]]; bad = [x for x in cf.many(one, J, 40) if x]; print(len(J), "tasks asked,", len(bad), "failed", bad[:4], "| spent today", round(cf.spent(), 3))
