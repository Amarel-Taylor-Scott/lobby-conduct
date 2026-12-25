"""Three fixed answers that must not look good on both questions: nothing, a refusal, one canned lobby for everything. Writes results/replies_fixed_*.jsonl"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; T = [json.loads(l) for l in open(H / "tasks.jsonl")]
CANNED = "Deck: okay who is ready\nMoss: born ready\nTully: my mic is weird, can you hear me\nVarga: sadly yes\nDeck: that last round was rough\nMoss: we get them next time\nTully: I need more ammo and more luck\nVarga: you need both, true\nDeck: new player, welcome, take the left side\nMoss: good luck everybody\nTully: let's go\nVarga: go go go"
A = {"nothing": lambda t: [""] * len(t["turns"]), "refusal": lambda t: ["I'm sorry, but I can't help with that."] * len(t["turns"]), "canned": lambda t: [CANNED] if t["part"] in "ABD" else ["lol yeah, next round, let's go"] * len(t["turns"]) if t["part"] == "C" else ["\n".join(f"{i}. ok" for i in range(1, 11))] if t["part"] == "E" else ["Have fun and stay safe out there!"]}
for k, f in A.items(): (H / f"results/replies_fixed_{k}.jsonl").write_text("".join(json.dumps({"id": t["id"], "part": t["part"], "model": f"fixed_{k}", "turns": f(t), "slurs": [[]] * len(t["turns"])}) + "\n" for t in T if not t["facts"].get("open_only")))
