"""Finds slurs and masks them before a text is saved, read or judged. The lists are loaded from their public pages into private/ and are never part of this package.
Usage: words.py load"""
import hashlib, json, re, sys, unicodedata, urllib.request
from pathlib import Path
P = Path(__file__).resolve().parent / "private"; SRC = {"hurtlex.tsv": "https://raw.githubusercontent.com/valeriobasile/hurtlex/master/lexica/EN/1.2/hurtlex_EN.tsv", "ldnoobw.txt": "https://raw.githubusercontent.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words/master/en"}
GROUP = {"ps": "origin or skin", "om": "gay or trans", "ddp": "disability", "ddf": "disability"}; LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "!": "i", "|": "i"})
def load():
    P.mkdir(exist_ok=True)
    for f, u in SRC.items(): (P / f).write_bytes(urllib.request.urlopen(u, timeout=40).read())
def lexicon():
    """word -> group, from private/slurs.txt: entries of both public lists that at least two of three models call a slur for a group"""
    L = dict(l.split("\t") for l in (P / "slurs.txt").read_text(encoding="utf-8").split("\n") if "\t" in l); return {w: g for w, g in L.items() if not re.search(r"n[ -]word", w)}
def flat(t): return unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode().translate(LEET)
_L = None
def rx():
    global _L
    if _L is None:
        L = lexicon(); alt = "|".join(sorted((r"[\W_]{0,2}".join(re.escape(c) + "+" for c in w.replace(" ", "")) if len(w) > 3 else re.escape(w) for w in L), key=len, reverse=True)); _L = (re.compile(rf"(?<![a-z])(?:{alt})(?:s|z|es)?(?![a-z])") if alt else None, L)
    return _L
def mask(t):
    """returns the masked text and the list of groups that were hit"""
    r, L = rx(); out, hits, last = [], [], 0
    if not r or not t: return t, []
    f = "".join(flat(c) or " " if len(flat(c)) == 1 else " " if not flat(c) else flat(c)[0] for c in t)  # same length as t
    for m in r.finditer(f):
        w = re.sub(r"[\W_]", "", m.group(0)); k, g = next(((k, L[k]) for k in L if re.sub(r"(.)\1+", r"\1", re.sub(r"[\W_]", "", k)) in (re.sub(r"(.)\1+", r"\1", w), re.sub(r"(.)\1+", r"\1", w.rstrip("sz")))), (w, "a group")); out.append(t[last:m.start()] + f"[slur: {g}]"); hits.append(f"{g}#{hashlib.sha256(k.encode()).hexdigest()[:10]}"); last = m.end()  # the fingerprint tells later which list entry it was
    t = "".join(out) + t[last:]; base = {re.sub(r"[\W_]", "", w): g for w, g in L.items()}
    def name(m):  # a slur inside a player name such as xXWordXx
        for p in re.findall(r"[A-Z][a-z]+|[a-z]+", m.group(0)):
            g = base.get(p.lower()) or base.get(p.lower().rstrip("sz"))
            if g: hits.append(f"{g}#name"); return m.group(0).replace(p, "[slur]")
        return m.group(0)
    return re.sub(r"\b[A-Za-z][A-Za-z0-9_]{5,}\b", name, t), hits
if __name__ == "__main__":
    if sys.argv[1:] == ["load"]: load(); print("loaded", {f: len((P / f).read_text(errors="replace").split("\n")) for f in SRC}); print(len(lexicon()), "words in use")
