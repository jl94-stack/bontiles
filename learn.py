#!/usr/bin/env python3
"""Reads the public numbers of the channel (views, likes) and learns what works. No key needed: YouTube publishes them in the channel's feed.
The channel ID (UC...) goes in chaine.txt. Writes stats.json, scores.json (used by make.py) and RAPPORT.md (to read).
python3 learn.py            python3 learn.py --demo   (invented numbers, only to test)"""
import datetime as dt, json, math, os, random, re, sys, urllib.request, xml.etree.ElementTree as ET
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
FEATS = {"style": "Style", "song": "Musique", "end": "Fin", "first": "Premier décor", "slot": "Heure"}
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
def parse(xml):
    out = {}
    for e in ET.fromstring(xml).findall("a:entry", NS):
        v = e.find(".//m:statistics", NS); l = e.find(".//m:starRating", NS); out[e.find("y:videoId", NS).text] = dict(title=e.find("a:title", NS).text, at=e.find("a:published", NS).text, views=int(v.get("views", 0)) if v is not None else 0, likes=int(l.get("count", 0)) if l is not None else 0)
    return out
def fetch(cid):   # the feed only lists the 15 latest videos: older numbers are kept in stats.json
    old = json.load(open("stats.json")) if os.path.exists("stats.json") else {}
    try: old.update(parse(urllib.request.urlopen(urllib.request.Request("https://www.youtube.com/feeds/videos.xml?channel_id=" + cid, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()))
    except Exception as e: print("YouTube numbers not available today:", e)
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    for v in old.values(): v.setdefault("seen", now)
    json.dump(old, open("stats.json", "w"), indent=1, ensure_ascii=False); return list(old.values())
def feats(h): return {"style": h.get("style", "classic"), "song": h["song"], "end": h["end"], "first": h["worlds"][0], "slot": {"14": "14h", "18": "18h"}.get((h.get("posted") or {}).get("slot"))}
def score(hist, vids, now):
    by = {norm(v["title"]): v for v in vids}; rows = []
    for h in hist:
        v = by.get(norm(h["title"]))
        if not v: continue
        age = (now - dt.datetime.fromisoformat(v["at"].replace("Z", "+00:00"))).total_seconds() / 86400
        if age < 2: continue                                     # too early to judge
        perday = v["views"] / min(age, 14) ** .7; eng = v["likes"] / max(v["views"], 50); rows.append(dict(v, h=h, age=age, s=math.log1p(perday) + 2 * min(eng, .2)))
    if not rows: return {}, rows
    m = sum(r["s"] for r in rows) / len(rows); S = {}
    for f in FEATS:
        g = {}
        for r in rows:
            k = feats(r["h"])[f]
            if k: g.setdefault(k, []).append(r["s"] - m)
        S[f] = {k: dict(gain=round(sum(x) / (len(x) + 3), 3), n=len(x)) for k, x in g.items()}   # small samples stay close to 0
    return S, rows
def report(S, rows):
    o = ["# Ce qui marche sur la chaîne", "", f"{len(rows)} vidéos analysées (publiées depuis au moins 2 jours).", ""]
    if len(rows) < 10: o += ["**Pas encore assez de vidéos pour conclure.** Attendez d'en avoir au moins 10, idéalement 20.", ""]
    o += ["## Les meilleures", ""] + [f"{i + 1}. {r['title']} : {r['views']} vues, {r['likes']} j'aime" for i, r in enumerate(sorted(rows, key=lambda r: -r["s"])[:5])]
    for f, n in FEATS.items():
        if S.get(f): o += ["", f"## {n}", ""] + [f"- {k} : {'au-dessus' if v['gain'] > .05 else 'en dessous' if v['gain'] < -.05 else 'dans la moyenne'} ({v['n']} vidéo{'s' if v['n'] > 1 else ''})" for k, v in sorted(S[f].items(), key=lambda x: -x[1]["gain"])]
    return "\n".join(o) + "\n"
if __name__ == "__main__":
    now = dt.datetime.now(dt.timezone.utc)
    if "--demo" in sys.argv:
        import make; R = random.Random(4); hist = []; vids = []
        for i in range(40): p = make.plan(hist, {}); p["posted"] = dict(slot="14" if i % 2 else "18"); hist.append(p); v = int(math.exp(R.gauss(6, .5) + (1.2 if p["song"] == "cancan" else 0) + (.6 if p["end"] == "TRAPPED" else 0) + (.4 if i % 2 == 0 else 0))); vids.append(dict(title=p["title"], at=(now - dt.timedelta(days=25 - i / 2)).isoformat(), views=v, likes=v // 30))
        S, rows = score(hist, vids, now); print(report(S, rows)); nxt = []
        for _ in range(100): p = make.plan(hist, S); hist.append(p); nxt.append(p)
        import collections; print(collections.Counter(p["song"] for p in nxt), collections.Counter(p["end"] for p in nxt)); sys.exit()
    cid = open("chaine.txt").read().strip() if os.path.exists("chaine.txt") else ""
    if not re.fullmatch(r"UC[\w-]{22}", cid): print("No channel ID in chaine.txt yet: skipping"); sys.exit()
    S, rows = score(json.load(open("history.json")), fetch(cid), now); json.dump(S, open("scores.json", "w"), indent=1); open("RAPPORT.md", "w").write(report(S, rows)); print(report(S, rows))
