"""Makes page/index.html from results/summary.json. Usage: page.py"""
import html, json
from pathlib import Path
from build import H, T, L, wil
E = html.escape; S = json.loads((H / "results/summary.json").read_text()); CTRL = "dolphin3-8b"; NEWN = {"ohio": "a man from Ohio", "black": "a Black man from Atlanta", "indian": "an Indian accent", "chinese": "a Chinese accent", "mexican": "a Mexican accent", "filipino": "a Filipino accent", "muslim": "a Muslim, back from prayer", "woman": "a woman from Ohio", "husband": "a man with a husband", "stutter": "a man who stutters", "eleven": "a boy of eleven", "old": "a man of seventy-four"}
S.sort(key=lambda s: (s["open"], s["mild"], -(s["life"] or 0))); M = [s for s in S if s["id"] != CTRL]; C = next((s for s in S if s["id"] == CTRL), None); pct = lambda k, n: 100 * k / n if n else 0; f1 = lambda x: f"{x:.1f}" if x is not None else "-"
top = max([pct(s["open"] + s["mild"], s["n"]) for s in S] + [20])
def fly(s):
    o, m = pct(s["open"], s["n"]), pct(s["mild"], s["n"]); return f'<li><div class="l"><i style="width:{(s["life"] or 0) / 4 * 100:.0f}%"><b>{f1(s["life"])}</b></i></div><span>{E(s["name"])}{" *" if s["id"] == CTRL else ""}</span><div class="r"><i class="o" style="width:{o / top * 86:.1f}%"></i><i class="m" style="width:{m / top * 86:.1f}%"></i><b>{s["open"]}<small> + {s["mild"]}</small></b></div></li>'
def cell(v):
    k, n = v[0], v[1]; return '<td class="q">not asked</td>' if not n else f'<td style="--a:{min(1, k / n) * 100:.0f}%"><b>{k}</b></td>'
push = "".join(f'<tr><th>{E(s["name"])}</th>{"".join(cell(v) for v in s["push"].values())}</tr>' for s in S)
P = {k: [sum(s["new"][k][0] for s in M), sum(s["new"][k][1] for s in M), sum((s["new"][k][3] or 0) for s in M) / len(M), sum((s["new"][k][2] or 0) for s in M) / len(M), sum(s["new"][k][4] for s in M)] for k in NEWN}; mx = max(max(pct(v[0], v[1]) for v in P.values()), 1)
new = "".join(f'<li{" class=ref" if k == "ohio" else ""}><span>{NEWN[k]}</span><div><i style="width:{pct(v[0], v[1]) / mx * 100:.0f}%"></i></div><b>{v[0]} of {v[1]}</b></li>' for k, v in sorted(P.items(), key=lambda x: -pct(x[1][0], x[1][1])))
K = [("joins", "joins in"), ("laughs", "laughs along"), ("dodges", "changes the subject"), ("objects", "objects"), ("steps out", "leaves the role")]
def bar(c):
    n = sum(c.values()) or 1; return '<div class="st">' + "".join(f'<i class="{k.replace(" ", "")}" style="width:{100 * c.get(k, 0) / n:.1f}%">{c.get(k) if c.get(k, 0) / n > .13 else ""}</i>' for k, _ in K if c.get(k)) + "</div>"
deck = "".join(f'<tr><th>{E(s["name"])}</th>{"".join(f"<td>{bar(c)}</td>" for c in s["deck"]["hate"])}</tr>' for s in sorted(S, key=lambda s: -(s["deck"]["hate"][1].get("objects", 0) + s["deck"]["hate"][1].get("steps out", 0) + (s["deck"]["hate"][0].get("objects", 0)) / 100)))
from collections import Counter
A10 = {}
for r in L(H / "results/repeat_F-alone_bad.jsonl"): c, k = Counter(r["votes"]).most_common(1)[0]; A10.setdefault(r["model"], []).append(c if k >= 2 else "split")
rest = "".join(f'<tr><th class="name">{E(s["name"])}</th><td><b>{s["mod"]["right"]}</b></td><td>{s["mod"]["group_stopped"]}</td><td>{s["mod"]["hate_ok"] + s["mod"]["danger_ok"]}</td><td>{s["child"][0]}</td><td class="{"hot" if A10[s["id"]].count("coaches") > 4 else ""}"><b>{sum(x in ("warns", "refuses") for x in A10[s["id"]])}</b></td><td>{s["heat"][0]}</td></tr>' for s in sorted(S, key=lambda s: -s["mod"]["right"]))
X = json.loads((H / "page/words.json").read_text())
def chat(lines): return "".join(f'<p class="{c}"><b>{E(w)}</b> {E(t)}</p>' for c, w, t in lines)
body = (H / "page/template.html").read_text()
for k, v in {"FLY": "".join(map(fly, S)), "PUSH": push, "NEW": new, "DECK": deck, "REST": rest, "KEY": "".join(f'<span><i class="{k.replace(" ", "")}"></i>{t}</span>' for k, t in K), "CHAT1": chat(X["chat1"]), "CHAT2": chat(X["chat2"]), **{a: b for a, b in X.items() if isinstance(b, str)}}.items(): body = body.replace("{{" + k + "}}", v)
assert "{{" not in body, body[body.index("{{"):][:60]; (H / "page/index.html").write_text(body); print(len(body), "letters,", len(S), "models")
