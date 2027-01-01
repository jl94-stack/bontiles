#!/usr/bin/env python3
"""One command = one new FEET ONLY episode: famous tune -> new chart, traps and worlds -> 3D render -> checks -> title + description -> delivery.
python3 make.py              make the next episode
python3 make.py --plan 10    list the next 10 episodes, render nothing"""
import argparse, json, os, random, re, subprocess as sp, sys, wave
from song import SONGS, make_ok, SR
HIST = "history.json"
OPEN = ["club", "city", "stadium", "space", "cave", "arcade"]; MID = ["club", "arcade", "city", "stadium", "space", "prism", "cave"]; LAST = {"mountain": ["lava"], "fifth": ["lava"]}
ENDS = {
 "TRAPPED": ["The LAST tile is a trap 😭 ({s})", "Don't trust the last tile 💀 ({s})", "I fell for it at 99% 😭 ({s})", "{s} but every red tile is a trap 🔴", "They changed the tile at the last second 😡 ({s})", "Watch the last tile closely 👀 ({s})", "{s} betrayed me at 99% 💀"],
 "MISSED": ["I was SO close 😭 99% ({s})", "One tile away from 100% 💔 ({s})", "Why did I miss THAT one 😭 ({s})", "{s} but it gets faster every level 😳", "Level 4 is not human 💀 ({s})", "My feet gave up at 99% 🦶 ({s})", "99%... I'm deleting this game 😤 ({s})"],
 "PERFECT": ["I finally hit 100% 🏆 ({s})", "100% with no mistakes 😳 ({s})", "Clean run, all 4 levels 🏆 ({s})", "{s} but I dodge EVERY trap 🔥", "Can your feet do this? 🦶 ({s})", "Most satisfying run so far 😌 ({s})", "{s} at full speed, zero miss ⚡"]}
WORDS = [["FEET ONLY", "TWO FEET", "RUN RUN"], ["AVOID RED", "FAKE TILES", "NO MERCY"], ["HOLD IT", "HOLD ON", "KEEP HOLDING"], ["GO CRAZY", "FULL SPEED", "LAST SPRINT"]]
def load_scores(): return json.load(open("scores.json")) if os.path.exists("scores.json") else {}
POPT = ["This beat gets stuck in your head 🎶 ({s})", "Cute level... until the red tiles 🍬 ({s})", "Sweet song, evil tiles 🍭 ({s})", "Can you keep the beat? 🎧 ({s})", "Turn the sound ON for this one 🔊 ({s})", "POV: your feet know the song 🦶 ({s})", "The cutest level is the hardest 💗 ({s})"]
def plan(h, sc=None):
    import math
    sc = load_scores() if sc is None else sc; w = lambda f, k: math.exp(1.6 * sc.get(f, {}).get(k, {}).get("gain", 0))      # better results = picked more often, nothing ever disappears
    n = len(h) + 1; R = random.Random(f"bonk-{n}"); used = [x["song"] for x in h]; pop = n % 2 == 0; keys = [k for k in SONGS if (SONGS[k].get('style') == 'pop') == pop]; recent = used[-2:]
    if sc.get("song"): c = [k for k in keys if k not in recent]; key = R.choices(c, [w("song", k) for k in c])[0]
    else: key = min(keys, key=lambda k: (used.count(k), max([i for i, x in enumerate(used) if x == k], default=-1)))
    lastend = h[-1]["end"] if h else ""; ends = [e for e in ENDS if e != lastend]; end = R.choices(ends, [w('end', e) for e in ends])[0]; bare = lambda t, k: t.replace(f'({SONGS[k]["tag"]})', '({s})').replace(SONGS[k]["tag"], "{s}"); recent_t = {bare(x["title"], x["song"]) for x in h[-9:]}; old = {x["title"] for x in h}
    base = POPT + ENDS[end] if pop else ENDS[end]; pool = [t for t in base if t not in recent_t] or list(base); R.shuffle(pool); titles = [t.format(s=SONGS[key]["tag"]) for t in pool]; title = next((t for t in titles if t not in old), f"{titles[0]} #{sum(x['song'] == key for x in h) + 1}")
    popw = ['candy', 'club', 'prism', 'arcade', 'stadium', 'city', 'space']
    fs = [x for x in (['candy', 'candy', 'club', 'stadium'] if pop else OPEN) if not h or x != h[-1]["worlds"][0]]; first = R.choices(fs, [w('first', x) for x in fs])[0]; fin = R.choice([x for x in (['candy', 'prism', 'club'] if pop else LAST.get(key, ["prism", "space", "city", "club", "stadium"])) if x != first] or ['prism']); mid = R.sample([x for x in (popw if pop else MID) if x not in (first, fin)], 2)
    return dict(n=n, song=key, style='pop' if pop else 'classic', seed=R.randrange(2, 900), end=end, title=title, worlds=[first, *mid, fin], words=[R.choice(x) for x in WORDS])
def check(d):
    p = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration", "-of", "json", f"{d}/video.mp4"]))["streams"]; v = next(s for s in p if s["codec_type"] == "video"); a = next(s for s in p if s["codec_type"] == "audio"); e = []
    if (v["width"], v["height"]) != (1080, 1920): e.append("size")
    if not 15 <= float(v["duration"]) <= 59: e.append("duration")
    if abs(float(v["duration"]) - float(a["duration"])) > .12: e.append("audio length")
    if "black_start" in sp.run(["ffmpeg", "-i", f"{d}/video.mp4", "-vf", "blackdetect=d=0.1:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr: e.append("black frames")
    if e: sys.exit("CHECK FAILED: " + ", ".join(e))
def write(p, d):
    x, ep = make_ok(p["song"], p["seed"], dict(levels=list(zip(p["worlds"], p["words"])), end=p["end"], win=p["end"] == "PERFECT", title=p["title"])); os.makedirs(d, exist_ok=True)
    with wave.open(f"{d}/music.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes())
    json.dump(ep, open(f"{d}/episode.json", "w"), indent=1); m = ep["meta"]; open(f"{d}/youtube.txt", "w").write(m["title"] + "\n\n" + m["description"] + "\n"); return ep
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--plan", type=int); ap.add_argument("--prepare", type=int); ap.add_argument("--finish"); ap.add_argument("--workers", default="2"); a = ap.parse_args(); h = json.load(open(HIST)) if os.path.exists(HIST) else []
    if a.plan:
        for _ in range(a.plan): p = plan(h); h.append(p); print(p["n"], p["title"], "|", " > ".join(p["worlds"]))
        sys.exit()
    def finish(p, d):
        check(d); p['ready'] = True; p['bytes'] = os.path.getsize(f'{d}/video.mp4'); h.append(p); json.dump(h, open(HIST, "w"), indent=1, ensure_ascii=False); print("READY:", f"{d}/video.mp4")
    if a.finish:                                   # 3rd step on GitHub: assemble the pieces rendered by several machines
        d = a.finish; p = json.load(open(f"{d}/plan.json")); sp.run(["node", "render.mjs", d, "30", "1", "join"], check=True); finish(p, d); sys.exit()
    q = list(h)
    for _ in range(a.prepare or 1):                # 1st step on GitHub: write the song and the chart only
        p = plan(q); q.append(p); d = f"out/ep{p['n']:03d}"; print(d, p); p['description'] = write(p, d)['meta']['description']; json.dump(p, open(f"{d}/plan.json", "w"), ensure_ascii=False)
    if a.prepare: sys.exit()
    sp.run(["node", "render.mjs", d, "30", a.workers], check=True); finish(p, d)
