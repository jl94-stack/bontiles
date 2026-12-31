#!/usr/bin/env python3
"""BonkTiles, FEET ONLY format: two soles, two lanes, every tile is a click.
python3 solo.py --bpm 115 --out out/feet01 --worlds club,city,arcade
Writes music.wav (original funk + clicks), steps.wav (clicks only, to lay a licensed song on top in the YouTube app) and episode.json."""
import argparse, json, os, random, wave
import numpy as np
from episode import SR, Mix, kick, clap, hat, crash, riser, boom, whoosh, saw, square, supersaw, flt, adsr, hz
from scipy.signal import fftconvolve
LEVELS = [("feet", "FEET ONLY"), ("double", "DOUBLE TAP"), ("both", "BOTH FEET")]
PAT = {  # (16th slot, foot) per bar; B = both feet
    "feet": [[(0, "L"), (4, "R"), (8, "L"), (10, "R"), (12, "L")], [(0, "R"), (4, "L"), (6, "R"), (8, "L"), (12, "R")], [(0, "L"), (2, "R"), (4, "L"), (8, "R"), (10, "L"), (12, "R")], [(0, "L"), (4, "R"), (8, "L"), (10, "R"), (12, "L"), (14, "R")]],
    "double": [[(0, "L"), (2, "L"), (4, "R"), (6, "R"), (8, "L"), (10, "L"), (12, "R"), (14, "R")], [(0, "L"), (2, "L"), (4, "R"), (7, "R"), (8, "L"), (10, "R"), (12, "L"), (14, "L")], [(0, "R"), (2, "R"), (4, "L"), (6, "L"), (8, "R"), (10, "R"), (12, "L"), (14, "L")], [(0, "R"), (2, "L"), (3, "L"), (4, "R"), (6, "L"), (8, "R"), (10, "R"), (12, "L"), (14, "R")]],
    "both": [[(0, "B"), (4, "L"), (6, "R"), (8, "B"), (12, "L"), (14, "R")], [(0, "B"), (3, "L"), (4, "R"), (6, "L"), (8, "B"), (10, "R"), (12, "L"), (14, "R"), (15, "L")], [(0, "B"), (2, "R"), (4, "B"), (6, "L"), (8, "B"), (10, "R"), (12, "L"), (13, "R"), (14, "L")], [(0, "B"), (2, "L"), (3, "R"), (4, "L"), (6, "R"), (8, "B"), (10, "L"), (11, "R"), (12, "B"), (14, "B")]],
}
def click(rng, both=False):
    n = int(.16 * SR); t = np.arange(n) / SR
    y = .95 * np.sin(2 * np.pi * np.cumsum(85 + 190 * np.exp(-t * 70)) / SR) * np.exp(-t * 26) + .75 * flt(rng.normal(0, 1, n), [1800, 6500], "band") * np.exp(-t * 130) + .4 * np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 95)
    return y * (1.25 if both else 1)
def make(seed, bpm, worlds):
    R = random.Random(seed); rng = np.random.default_rng(seed); b = 60 / bpm; s16 = b / 4; bar = 4 * b
    secs = []; t = 0
    for i, (r, title) in enumerate(LEVELS):
        nb = 4 + (i == 2); secs.append(dict(i=i, t0=t, t1=t + nb * bar, bars=nb, bpm=bpm, world=worlds[i], rule=r, title=title, limbs=["LF", "RF"])); t += nb * bar
    dur = t; M = Mix(dur); T = Mix(dur); root = 52; notes = []; kicks = []; K = kick()
    chords = [[0, 3, 7, 10, 14], [0, 3, 7, 10, 14], [8, 12, 15, 19], [10, 14, 17, 20]]; mel = [12, 15, 10, 12, 17, 15, 12, 10, 7, 10]
    press = secs[-1]["t1"] - bar + 8 * s16
    def step(tn, foot, sec, **k):
        for f in ("LR" if foot == "B" else foot):
            notes.append(dict(t=tn, sec=sec, limb=f + "F", lane="LR".index(f), wide=foot == "B", dup=foot == "B" and f == "R", decoys=[], **k))
        if not k.get("miss"): T.add("tap", tn, click(rng, foot == "B"), 1.0, {"L": -.3, "R": .3, "B": 0}[foot])
    for S in secs:
        i = S["i"]; M.add("fx", S["t0"], crash(rng), .25); M.add("fx", S["t0"], boom(), .3)
        if i < 2: M.add("fx", S["t1"] - 2 * b, riser(rng, 2 * b), .25)
        for q in range(S["bars"]):
            tb = S["t0"] + q * bar; fin = q == 4; ch = chords[q % 4]
            pat = [(0, "L"), (2, "R"), (4, "L"), (6, "R")] if fin else PAT[S["rule"]][q]
            for j, (x, f) in enumerate(pat):
                tn = tb + x * s16; step(tn, f, i); m = root + 12 + mel[(j + 3 * q) % len(mel)]; n = int(.2 * SR)
                y = flt(supersaw(hz(m), n, rng, 5, .008), 4200) * adsr(n, .004, .08, .35, .04) + .5 * square(hz(m + 12), n) * adsr(n, .002, .05, .05, .02); M.add("lead", tn, y, .55)
            if fin:
                for h in range(4): M.add("drum", tb + h * b / 2, clap(rng), .35 + .1 * h)
                M.add("fx", tb, riser(rng, 2 * b - .06), .6); continue
            for x in ([0, 6, 8, 11] if i == 0 else [0, 4, 7, 8, 10, 12] if i == 1 else [0, 4, 8, 12]): M.add("drum", tb + x * s16, K, 1.0); kicks.append(tb + x * s16)
            for x in (4, 12): M.add("drum", tb + x * s16, clap(rng, True), .9)
            for x in range(16): M.add("drum", tb + x * s16, hat(rng, x % 8 == 6), (.3 if x % 4 == 2 else .17) * (1 if i or x % 2 == 0 else .4), .25)
            for x, iv in [(0, 0), (3, 0), (4, 12), (6, 10), (7, 12), (10, 0), (11, 3), (14, 5), (15, 7)]:   # slap bass
                n = int(s16 * 1.25 * SR); f = hz(root - 12 + ch[0] % 12 - (12 if ch[0] >= 8 else 0) + iv); u = np.arange(n) / SR
                y = flt(saw(f, n) + .6 * square(f, n), 900 + (900 if iv >= 10 else 0)) * adsr(n, .002, .09, .4, .02) + .9 * np.sin(2 * np.pi * f * u) * adsr(n, .003, .2, .5, .02); y[:160] += rng.normal(0, .3, 160); M.add("bass", tb + x * s16, np.tanh(1.3 * y), .6)
            for x in (2, 5, 6, 9, 10, 13, 14):   # muted chop
                n = int(.07 * SR); M.add("pad", tb + x * s16, sum(flt(supersaw(hz(root + 12 + c), n, rng, 3, .006), [500, 4500], "band") for c in ch[:4]) * adsr(n, .002, .03, .1, .01), .3)
            for x, L in ([(0, 2), (7, 1)] if i == 0 else [(0, 2), (3, 1), (10, 2), (13, 1)]):   # brass
                n = int(L * s16 * 1.3 * SR); M.add("pad", tb + x * s16, sum(flt(supersaw(hz(root + 12 + c), n, rng, 5, .01), 3400 + 900 * i) for c in ch) * adsr(n, .012, .12, .6, .04), .17)
    notes.append(dict(t=press, sec=2, limb="RF", lane=1, wide=True, dup=False, miss=True, decoys=[]))
    for X in (M, T):
        X.add("fx", press, boom(), .9); n = int(.45 * SR); X.add("fx", press, np.tanh(3 * flt(saw(98, n) + saw(104, n), 1500)) * adsr(n, .003, 1, .9, .08), .5); X.add("fx", press + .12, whoosh(rng, dur - press - .12), .8)
    n = M.n; sc = np.ones(n + SR * 4); tt = np.arange(int(.2 * SR)) / SR; dk = 1 - .55 * np.exp(-tt * 16)
    for k in kicks: a = int(k * SR); sc[a:a + len(dk)] = np.minimum(sc[a:a + len(dk)], dk)
    B = M.b; L = int(.8 * SR); ir = rng.normal(0, 1, (2, L)) * np.exp(-np.arange(L) / SR * 6); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    wet = B["lead"] * .16 + B["pad"] * .14 + B["fx"] * .1 + B["drum"] * .04; wet = np.stack([flt(fftconvolve(wet[c], ir[c])[:n + SR * 4], [300, 7000], "band") for c in (0, 1)])
    mus = .9 * B["drum"] + .85 * B["bass"] * sc + .9 * B["pad"] * sc + .6 * B["lead"] + .7 * B["fx"] + .8 * T.b["tap"] + wet; stp = T.b["tap"] + .6 * T.b["fx"]
    def fin_(x, g):
        x = np.stack([flt(c, 28, "high") for c in x]); tail = x[:, n:].copy(); x = x[:, :n]; x[:, :tail.shape[1]] += tail; return np.tanh(x * g / np.percentile(np.abs(x), 99.6)) * .89
    notes.sort(key=lambda k: k["t"])
    meta = dict(title="I missed the LAST tile 😭 (99%)", description="Feet only. 3 levels. One last tile.\n\nHow far would you get? Drop your % below 👇\nOriginal game and animation by BonkTiles.\n\n#shorts #rhythmgame #satisfying #gaming #feetonly", tags=["rhythm game", "feet only", "tiles", "satisfying", "music game", "shorts"], categoryId="20", madeForKids=False)
    beats = [k * b for k in range(int(dur / b) + 1)]
    return fin_(mus, 1.1), fin_(stp, .9), dict(mode="soles", seed=seed, dur=dur, press=press, sections=secs, notes=notes, kicks=[x for x in beats if x < press], beats=beats, meta=meta)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--bpm", type=float, default=115); ap.add_argument("--worlds", default="club,city,arcade"); ap.add_argument("--out", required=True); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    m, s, ep = make(a.seed, a.bpm, a.worlds.split(","))
    for nme, x in (("music", m), ("steps", s)):
        with wave.open(f"{a.out}/{nme}.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes())
    json.dump(ep, open(f"{a.out}/episode.json", "w"), indent=1); print(f"{ep['dur']:.2f}s, {len(ep['notes'])} steps, miss at {ep['press']:.2f}s")
