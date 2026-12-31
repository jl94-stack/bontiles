#!/usr/bin/env python3
"""BonkTiles - episode writer.
One seed -> an original song (every sample synthesised here) + the gameplay chart.
Each lead note of the song IS a tile, so the sync is exact by construction.
Usage: python3 episode.py --seed 7 --out out/ep7 [--worlds arcade,city,stadium,space] [--rules feet,hands,head,all]
"""
import argparse, json, os, random, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve

SR = 44100
WORLDS = ["arcade", "city", "stadium", "space", "prism"]
RULES = {
    "feet":  dict(title="FEET ONLY",  limbs=["LF", "RF"]),
    "hands": dict(title="HANDS ONLY", limbs=["LH", "RH"]),
    "head":  dict(title="HEAD ONLY",  limbs=["HD"]),
    "color": dict(title="ONLY GREEN", limbs=["LF", "RF"]),
    "left":  dict(title="LEFT SIDE ONLY", limbs=["LF", "LH"]),
    "right": dict(title="RIGHT SIDE ONLY", limbs=["RF", "RH"]),
    "all":   dict(title="USE EVERYTHING", limbs=["LF", "RF", "LH", "RH", "HD"]),
}
TARGETS = ["duck", "donut", "ball", "melon"]
SCALE = [0, 2, 3, 5, 7, 8, 10]                       # natural minor
PROGS = [[0, 5, 2, 6], [5, 6, 0, 2], [0, 6, 5, 6], [0, 2, 5, 6], [5, 2, 6, 0], [0, 3, 5, 6]]
RHYTHMS = {   # 16th slots in a bar, by intensity
    1: [[0, 3, 6, 8, 11, 14], [0, 4, 6, 8, 12, 14], [0, 3, 6, 10, 12, 14]],
    2: [[0, 2, 6, 8, 10, 14], [0, 3, 6, 8, 11, 12, 14], [0, 2, 4, 8, 10, 12, 14]],
    3: [[0, 4, 8, 10, 12], [0, 4, 6, 8, 12, 14], [0, 3, 6, 8, 12, 14]],
    4: [[0, 2, 4, 6, 8, 10, 11, 12, 14], [0, 2, 3, 4, 6, 8, 10, 12, 14], [0, 2, 4, 6, 8, 9, 10, 12, 14]],
}
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

# ---------- synth ----------
def saw(f, n, ph=0.0):
    dt = f / SR; p = (ph + dt * np.arange(n)) % 1.0; y = 2 * p - 1
    a = p < dt; x = p[a] / dt; y[a] -= x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt; y[b] -= x * x + x + x + 1
    return y
def square(f, n, ph=0.0): return 0.5 * (saw(f, n, ph) - saw(f, n, ph + 0.5))
def flt(x, fc, kind="low", order=2):
    fc = np.clip(np.array(fc, float), 20, SR * .45)
    return sosfilt(butter(order, fc / (SR / 2), kind, output="sos"), x)
def adsr(n, a, d, s, r):
    e = np.ones(n); t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / d))
    k = min(n, int(r * SR)); e[-k:] *= np.linspace(1, 0, k); return e
def supersaw(f, n, rng, v=7, det=.012):
    L = np.zeros(n); R = np.zeros(n)
    for i in range(v):
        o = (i - (v - 1) / 2) / ((v - 1) / 2); s = saw(f * (1 + o * det), n, rng.random())
        pan = .5 + .42 * o; L += s * np.sqrt(1 - pan); R += s * np.sqrt(pan)
    return np.stack([L, R]) / v ** .75

class Mix:
    def __init__(s, dur): s.n = int(dur * SR); s.b = {k: np.zeros((2, s.n + SR * 4)) for k in ("drum", "bass", "pad", "lead", "tap", "fx")}
    def add(s, bus, t, x, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i < 0: x = x[..., -i:]; i = 0
        if x.ndim == 1: x = np.stack([x * np.sqrt((1 - pan) / 2) * 1.414, x * np.sqrt((1 + pan) / 2) * 1.414])
        e = min(s.b[bus].shape[1], i + x.shape[1]); s.b[bus][:, i:e] += g * x[:, :e - i]

def kick(big=False):
    n = int((.55 if big else .32) * SR); t = np.arange(n) / SR
    f = 46 + 190 * np.exp(-t * 38) + (40 * np.exp(-t * 9) if big else 0)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (6 if big else 9.5))
    y[:300] += np.random.default_rng(1).normal(0, .35, 300) * np.linspace(1, 0, 300)
    return np.tanh(2.0 * y)
def clap(rng, big=False):
    n = int(.35 * SR); t = np.arange(n) / SR; x = flt(rng.normal(0, 1, n), [900, 5200], "band")
    e = sum(np.where(t >= d, np.exp(-(t - d) * 90), 0) for d in (0, .011, .022)) + 1.1 * np.where(t >= .03, np.exp(-(t - .03) * (13 if big else 20)), 0)
    return x * e * .8
def hat(rng, op=False):
    n = int((.22 if op else .05) * SR); t = np.arange(n) / SR
    return flt(rng.normal(0, 1, n), 7500, "high") * np.exp(-t * (16 if op else 85))
def crash(rng):
    n = int(1.8 * SR); t = np.arange(n) / SR; return flt(rng.normal(0, 1, n), 3800, "high") * np.exp(-t * 2.8)
def riser(rng, d):
    n = int(d * SR); u = np.linspace(0, 1, n); x = rng.normal(0, 1, n)
    y = flt(x, [600, 2500], "band") * (1 - u) + flt(x, 4000, "high") * u
    f = 220 * 2 ** (2 * u ** 1.6); y = y * .6 + .25 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return y * u ** 2.2
def boom():
    n = int(2.2 * SR); t = np.arange(n) / SR; f = 30 + 120 * np.exp(-t * 7)
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.1))
def whoosh(rng, d):
    n = int(d * SR); u = np.linspace(0, 1, n); x = rng.normal(0, 1, n)
    return (flt(x, [300, 1400], "band") * u + flt(x, [1500, 6000], "band") * u ** 3) * np.sin(np.pi * u ** 2.2) ** .8
def tap(kind, f, rng):
    n = int(.2 * SR); t = np.arange(n) / SR
    if kind == "F": y = np.sin(2 * np.pi * np.cumsum(90 + 170 * np.exp(-t * 60)) / SR) * np.exp(-t * 22) + .25 * flt(rng.normal(0, 1, n), [1500, 5000], "band") * np.exp(-t * 90)
    elif kind == "H": y = .9 * flt(rng.normal(0, 1, n), [1100, 3800], "band") * np.exp(-t * 55) + .5 * np.sin(2 * np.pi * np.cumsum(210 + 160 * np.exp(-t * 80)) / SR) * np.exp(-t * 26)
    else:   # bonk: hollow wood block + squeak
        y = np.sin(2 * np.pi * np.cumsum(430 + 260 * np.exp(-t * 90)) / SR) * np.exp(-t * 26) + .45 * np.sin(2 * np.pi * np.cumsum(900 + 900 * np.sin(np.pi * np.clip(t / .13, 0, 1))) / SR) * np.exp(-((t - .07) / .035) ** 2)
    return y

# ---------- composition ----------
def compose(seed, worlds, rules, bpms):
    R = random.Random(seed); rng = np.random.default_rng(seed)
    root = R.choice([50, 52, 53, 55, 57]); prog = R.choice(PROGS); BARS = 4
    deg = lambda d: root + 12 * (d // 7) + SCALE[d % 7]
    secs = []; t = 0.0
    for i, (w, r) in enumerate(zip(worlds, rules)):
        nb = BARS + (i == len(worlds) - 1); d = nb * 4 * 60 / bpms[i]
        secs.append(dict(i=i, t0=t, t1=t + d, bars=nb, bpm=bpms[i], world=w, rule=r, title=RULES[r]["title"], limbs=RULES[r]["limbs"])); t += d
    dur = t; M = Mix(dur); notes = []; beats = []; kicks = []
    contour = [R.choice([0, 2, 4, 5, 7]) for _ in range(12)]; contour[0] = R.choice([4, 7])
    K, KB = kick(), kick(True)
    last = len(secs) - 1
    for S in secs:
        i = S["i"]; b = 60 / S["bpm"]; s16 = b / 4; level = 4 if i == last else (3 if S["rule"] == "head" else min(2, i + 1))
        rh = R.choice(RHYTHMS[level]); rhB = R.choice(RHYTHMS[level])
        M.add("fx", S["t0"], crash(rng), .22); M.add("fx", S["t0"], boom(), .35)
        if i < last: M.add("fx", S["t1"] - 4 * s16 * 2, riser(rng, 8 * s16), .3)
        for bar in range(S['bars']):
            tb = S["t0"] + bar * 4 * b; ch = prog[bar % 4]; finale = i == last and bar == BARS
            for q in range(4): beats.append(tb + q * b)
            # drums
            stomp = S["rule"] == "head"
            for q in range(4):
                if finale and q >= 1: break
                tq = tb + q * b
                if stomp:
                    if q % 2 == 0:
                        for h in (0, .5): M.add("drum", tq + h * b, KB, .95); kicks.append(tq + h * b)
                    else: M.add("drum", tq, clap(rng, True), 1.0); M.add("drum", tq, K, .5); kicks.append(tq)
                else:
                    M.add("drum", tq, K, 1.0); kicks.append(tq)
                    if q % 2: M.add("drum", tq, clap(rng), .75)
                M.add("drum", tq + b / 2, hat(rng, True), .30)
                if i >= 1:
                    for h in (1, 3): M.add("drum", tq + h * s16, hat(rng), .22, .3 * (-1) ** h)
                if i == last: M.add("drum", tq + b / 2, clap(rng), .12)
            if i < last and bar == BARS - 1:
                for h in range(8): M.add("drum", tb + 2 * b + h * s16, clap(rng), .15 + .07 * h)
            # bass + chords
            tones = [deg(ch), deg(ch + 2), deg(ch + 4)]
            if not finale:
                bs = [0, 3, 6, 10, 12, 14] if i % 2 == 0 else [2, 3, 6, 7, 10, 11, 14, 15]
                for x in bs:
                    n = int(s16 * 1.7 * SR); f = hz(tones[0] - 24)
                    y = saw(f, n) + .7 * square(f, n) + .9 * np.sin(2 * np.pi * f * np.arange(n) / SR)
                    M.add("bass", tb + x * s16, np.tanh(flt(y, 520 + 260 * i) * adsr(n, .004, .12, .55, .03)), .55)
                gate = [(0, 3), (3, 3), (6, 2), (8, 3), (11, 3), (14, 2)] if i in (0, last) else [(0, 6), (6, 4), (10, 6)]
                for x, L in gate:
                    n = int(L * s16 * .92 * SR); e = adsr(n, .006, .35, .6, .04)
                    for m in tones + [tones[0] + 12]: M.add("pad", tb + x * s16, flt(supersaw(hz(m), n, rng), 2600 + 1500 * i) * e, .16)
            # lead = gameplay
            pat = rhB if bar == 3 else rh
            if finale: pat = [0, 2, 4]
            for k, x in enumerate(pat):
                tn = tb + x * s16; c = contour[(k + (3 if bar == 3 else 0)) % len(contour)]
                cand = [deg(ch + z) + 12 for z in range(0, 10)]
                m = cand[c] if x % 4 == 0 else min(cand, key=lambda v: (abs(v - (root + 12 + [0, 3, 5, 7, 10, 12, 15][c % 7])), v))
                if i == last and not finale: m += 0
                nx = pat[k + 1] if k + 1 < len(pat) else 16
                n = int(min(.42, (nx - x) * s16 * .95) * SR)
                y = flt(supersaw(hz(m), n, rng, 5, .009), 5200) * adsr(n, .003, .16, .45, .03)
                pl = (square(hz(m + 12), n) * .5 + np.sin(2 * np.pi * hz(m + 12) * np.arange(n) / SR) * .6) * adsr(n, .002, .07, .05, .02)
                M.add("lead", tn, y, .62); M.add("lead", tn, pl, .38)
                for dl, g in ((3 * s16, .16), (6 * s16, .07)): M.add("lead", tn + dl, pl, g, .5 if dl < 4 * s16 else -.5)
                notes.append(dict(t=tn, sec=i, slot=x, bar=bar, pitch=m))
            if finale:
                press = tb + 8 * s16
                M.add("fx", tb, riser(rng, press - tb - s16 * .8), .55)
                for h in range(7): M.add("drum", tb + h * s16, clap(rng), .1 + .05 * h)
                M.add("fx", press, boom(), 1.0); M.add("fx", press, crash(rng), .3); M.add("tap", press, tap("B", 0, rng), .6)
                M.add("fx", press + .1, whoosh(rng, dur - press - .1), .8)
    chart(notes, secs, R, dur)
    for nt in notes:
        if nt.get("limb"): M.add("tap", nt["t"], tap({"F": "F", "H": "H", "D": "B"}[nt["limb"][1]], 0, rng), .5 if nt["limb"] != "HD" else .42, {"L": -.25, "R": .25}.get(nt["limb"][0], 0))
    # ---------- mix ----------
    n = M.n; sc = np.ones(n + SR * 4); tt = np.arange(int(.24 * SR)) / SR; duck = 1 - .72 * np.exp(-tt * 13)
    for k in kicks:
        a = int(k * SR); sc[a:a + len(duck)] = np.minimum(sc[a:a + len(duck)], duck)
    B = M.b; ir = rng.normal(0, 1, (2, int(1.3 * SR))) * np.exp(-np.arange(int(1.3 * SR)) / SR * 4.2); ir = np.stack([flt(c, [350, 7000], "band") for c in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    wet = B["lead"] * .22 + B["pad"] * .18 * sc + B["tap"] * .1 + B["fx"] * .1 + B["drum"] * .03
    wet = np.stack([fftconvolve(wet[c], ir[c])[:n + SR * 4] for c in (0, 1)])
    out = .92 * B["drum"] + .8 * B["bass"] * sc + .85 * B["pad"] * sc + .72 * B["lead"] * (.35 + .65 * sc) + .85 * B["tap"] + .7 * B["fx"] + wet
    out = np.stack([flt(c, 28, "high") for c in out]); tail = out[:, n:].copy(); out = out[:, :n]; out[:, :tail.shape[1]] += tail   # tail wraps => seamless loop
    out *= .9 / np.percentile(np.abs(out), 99.5); out = np.tanh(out * 1.15) * .89
    return out, dict(seed=seed, dur=dur, sections=secs, beats=beats, kicks=sorted(set(kicks)), notes=notes, press=press, root=root)

def chart(notes, secs, R, dur):
    """Give every note a limb, a lane and decoys, keeping it physically playable."""
    prev = None; lane = 1; lastt = {}
    for S in secs:
        L = S["limbs"]; k = 0; tgt = R.choice(TARGETS) if S["rule"] != "head" else S.get("target") or R.choice(TARGETS)
        S["target"] = tgt; hd = 0
        for nt in [n for n in notes if n["sec"] == S["i"]]:
            if len(L) == 1: lb = L[0]
            elif S["rule"] == "all": lb = ["LF", "RF", "LH", "RH", "LF", "RF", "HD", "LH", "RH"][k % 9] if nt["slot"] % 2 == 0 else ["LF", "RF"][k % 2]
            else: lb = L[k % len(L)]
            if lb == prev and lb != "HD" and len(L) > 1 and nt["t"] - lastt.get(lb, -9) < .3: lb = [x for x in L if x != prev and x != "HD"][0]
            k += 1; prev = lb; lastt[lb] = nt["t"]; nt["limb"] = lb
            if lb == "HD": hd = R.choice([x for x in (-1, 0, 1) if x != hd]); nt["lane"] = hd
            elif len(L) == 2 and L[0][0] == L[1][0]: nt["lane"] = R.choice([0, 1, 2]) + (0 if L[0][0] == "L" else 1)
            else: nt["lane"] = R.choice([0, 1] if lb[0] == "L" else [3, 2])
            nt["decoys"] = []
            free = [x for x in range(4) if x != nt["lane"]]
            if S["rule"] == "color": nt["decoys"] = free
            elif S["i"] >= 1 and nt["slot"] % 4 == 0 and lb != "HD" and R.random() < .55: nt["decoys"] = R.sample(free, R.choice([1, 1, 2]))

TITLES = ["He pressed it anyway 😭 ({a})", "{a}… until level 4 💀", "Wait for the red button 🔴 ({a})", "Your brain can't do level 4 🤯", "{a} vs. impossible beat 🎧", "Which level breaks you? 1-4 🎮", "Don't blink at level 3 😳", "It was going so well… 🔴"]

def meta(ep):
    R = random.Random(ep["seed"] * 31); rules = [s["rule"] for s in ep["sections"]]; first = ep["sections"][0]["title"].title()
    title = TITLES[(ep['seed'] * 5 + sum(map(ord, ''.join(rules)))) % len(TITLES)].format(a=first)
    lv = "\n".join(f"Level {i+1}: {s['title'].title()} ({int(s['bpm'])} BPM)" for i, s in enumerate(ep["sections"]))
    desc = f"4 levels. 4 rules. One button you should NOT press.\n\n{lv}\n\nWhich level gets you? Tell me below 👇\nOriginal music and original animation by BonkTiles.\n\n#shorts #rhythmgame #satisfying #gaming #beat"
    return dict(title=title[:100], description=desc, tags=["rhythm game", "beat game", "satisfying", "3d animation", "music game", "feet only", "hands only", "shorts"], categoryId="20", madeForKids=False)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--worlds"); ap.add_argument("--rules"); ap.add_argument("--bpm", default="124,132,140,150"); a = ap.parse_args()
    R = random.Random(a.seed * 7919)
    worlds = a.worlds.split(",") if a.worlds else R.sample(WORLDS, 4)
    mids = R.sample(["feet", "hands", "head", "color", "left", "right"], 3)
    rules = a.rules.split(",") if a.rules else mids + ["all"]
    bp = [float(x) for x in a.bpm.split(",")]
    os.makedirs(a.out, exist_ok=True)
    x, ep = compose(a.seed, worlds, rules, bp); ep["meta"] = meta(ep)
    with wave.open(f"{a.out}/music.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes())
    json.dump(ep, open(f"{a.out}/episode.json", "w"), indent=1)
    print(f"{ep['dur']:.2f}s, {len(ep['notes'])} notes,", " > ".join(f"{s['world']}/{s['rule']}" for s in ep["sections"]), "|", ep["meta"]["title"])
