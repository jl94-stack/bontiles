#!/usr/bin/env python3
"""BonkTiles, FEET ONLY on a famous public-domain tune, with traps, holds, lane switches and a fake last tile.
python3 song.py --song mountain --out out/king
Chart letters (one per 8th note, one row per foot): x tap | s tap that switches lane | h=== hold | T red trap | W trap on both lanes | B jump with both feet | . nothing"""
import argparse, json, os, random, wave
import numpy as np
from episode import SR, Mix, kick, clap, hat, crash, riser, boom, whoosh, saw, square, supersaw, flt, adsr, hz
from solo import click
from scipy.signal import fftconvolve
_ = None
# melody: (8th slot, length in 8ths, midi). Grieg, Peer Gynt, 1875 - own arrangement.
A1 = [(0,1,59),(1,1,61),(2,1,62),(3,1,64),(4,1,66),(5,1,62),(6,2,66)]; A2 = [(0,1,65),(1,1,61),(2,2,65),(4,1,64),(5,1,60),(6,2,64)]
A3 = [(0,1,59),(1,1,61),(2,1,62),(3,1,64),(4,1,66),(5,1,62),(6,1,66),(7,1,71)]; A4 = [(0,1,69),(1,1,66),(2,1,62),(3,1,66),(4,4,69)]
B1 = [(0,1,66),(1,1,68),(2,1,70),(3,1,71),(4,1,73),(5,1,70),(6,2,73)]; B2 = [(0,1,74),(1,1,70),(2,2,74),(4,1,73),(5,1,70),(6,2,73)]; B4 = [(0,1,74),(1,1,70),(2,2,74),(4,4,73)]
SONGS = {"mountain": dict(name="In the Hall of the Mountain King (Grieg)", root=[47]*4+[54]*4+[47]*4+[54]*4, bars=[A1,A2,A3,A4,B1,B2,B1,B4]*2, bpm=(118,186),
  levels=[("cave","FEET ONLY"),("club","AVOID RED"),("city","HOLD IT"),("lava","GO CRAZY")], chart=[
  ("x...x.h=","..x..x.."),("..h=..h=","xx..xx.."),("x.x.x.x.",".x.x.x.x"),("x.x.h===",".x.x..x."),
  ("x.x.x.T.",".T.x.xh="),("xxT.xx..","T.h=..h="),("x..W..s.",".x.W.x.."),("x.T.h===",".xx...T."),
  ("h=======","x.x.x.xx"),("x.x.xx..","h======="),("h===.s.x",".x.xh==="),("x.T.h===",".x.xh==="),
  ("x.x.s.x.",".x.x.xT."),("x.x.T.x.",".x.x.s.T"),("x.x.W.x.",".x..W..x"),("B.B.x.x.","B.B..x.x")])}

def bar_(*n): return list(n)
def cc(k):  # Offenbach, Galop infernal (Can-Can), 1858
    C,D,E,F,G,A,B,H = [k+x for x in (0,2,4,5,7,9,11,12)]; a1=[(0,4,C),(4,1,D),(5,1,F),(6,1,E),(7,1,D)]; a2=[(0,2,G),(2,2,G),(4,1,G),(5,1,A),(6,1,E),(7,1,F)]; a3=[(0,2,D),(2,2,D),(4,1,D),(5,1,F),(6,1,E),(7,1,D)]
    return [a1,a2,a3,[(0,1,C),(1,1,H),(2,1,B),(3,1,A),(4,1,G),(5,1,F),(6,1,E),(7,1,D)],a1,a2,a3,[(0,1,C),(1,1,G),(2,1,D),(3,1,E),(4,4,C)]]
def tm():   # Mozart, Rondo alla turca, 1783
    return [[(0,1,59),(1,1,57),(2,1,56),(3,1,57),(4,4,60)],[(0,1,62),(1,1,60),(2,1,59),(3,1,60),(4,4,64)],[(0,1,65),(1,1,64),(2,1,63),(3,1,64),(4,1,71),(5,1,69),(6,1,68),(7,1,69)],[(0,1,71),(1,1,69),(2,1,68),(3,1,69),(4,4,72)],
            [(0,2,69),(2,2,72),(4,2,71),(6,2,69)],[(0,2,67),(2,2,69),(4,2,71),(6,2,69)],[(0,2,67),(2,2,69),(4,2,71),(6,2,69)],[(0,2,67),(2,2,66),(4,4,64)]]
def b5():   # Beethoven, Symphony No. 5, 1808
    return [[(1,1,67),(2,1,67),(3,1,67),(4,4,63)],[(1,1,65),(2,1,65),(3,1,65),(4,4,62)],[(1,1,67),(2,1,67),(3,1,67),(4,1,63),(5,1,68),(6,1,68),(7,1,68)],[(0,1,67),(1,1,75),(2,1,75),(3,1,75),(4,4,72)],
            [(1,1,67),(2,1,67),(3,1,67),(4,1,62),(5,1,68),(6,1,68),(7,1,68)],[(0,1,67),(1,1,77),(2,1,77),(3,1,77),(4,4,74)],[(1,1,79),(2,1,79),(3,1,77),(4,1,75),(5,1,79),(6,1,79),(7,1,77)],[(0,2,75),(2,2,72),(4,4,67)]]
def wt():   # Rossini, William Tell overture (finale), 1829
    g=[(0,1,59),(1,1,59),(2,2,59),(4,1,59),(5,1,59),(6,2,59)]; h=[(0,1,59),(1,1,59),(2,2,64),(4,2,66),(6,2,68)]
    return [g,h,g,[(0,1,64),(1,1,68),(2,2,66),(4,2,63),(6,2,59)],g,h,[(0,1,64),(1,1,68),(2,4,71),(6,1,69),(7,1,68)],[(0,2,66),(2,2,64),(4,2,68),(6,2,64)]]
SONGS.update({
 "cancan": dict(boss="duck", name="Can-Can (Offenbach)", tag="Can-Can", root=[48,48,43,48]*4, bars=cc(60)*2, bpm=(128,190), end="MISSED", chord=(36,48,60,64,67,72,76), levels=[("club","FEET ONLY"),("arcade","AVOID RED"),("stadium","HOLD IT"),("prism","FULL SPEED")], title="I was SO close 😭 99% (Can-Can)", hook="The Can-Can never felt this stressful."),
 "turkish": dict(boss="wig", name="Turkish March (Mozart)", tag="Turkish March", root=([45]*4+[40]*4)*2, bars=tm()*2, bpm=(138,192), end="TRAPPED", chord=(33,45,57,60,64,69,72), levels=[("city","TWO FEET"),("prism","NO MERCY"),("arcade","KEEP HOLDING"),("space","MOZART MODE")], title="Mozart made this level impossible 💀 (Turkish March)", hook="If Mozart designed a rhythm game."),
 "fifth": dict(name="Symphony No. 5 (Beethoven)", tag="Beethoven's 5th", root=[48,43,48,48,43,43,48,43]*2, bars=b5()*2, bpm=(140,196), end="TRAPPED", chord=(36,48,60,63,67,72,75), levels=[("city","FEET ONLY"),("space","FAKE TILES"),("club","HOLD ON"),("lava","BOSS FIGHT")], title="DUN DUN DUN DUUUN 😳 wait for the boss (Beethoven's 5th)", hook="Beethoven's 5th, but your feet have to survive it."),
 "tell": dict(boss="apple", name="William Tell Overture (Rossini)", tag="William Tell", root=[52,52,52,47,52,52,52,52]*2, bars=wt()*2, bpm=(138,198), end="PERFECT", win=True, chord=(40,52,59,64,68,71,76), levels=[("stadium","RUN RUN"),("city","AVOID RED"),("space","HOLD IT"),("prism","LAST SPRINT")], title="I finally hit 100% 🏆 (William Tell)", hook="Full gallop. No mistakes allowed."),
})
SONGS["mountain"].update(tag="Mountain King", end="TRAPPED", chord=(35,47,59,62,66,71,74), title="The LAST tile is a trap 😭 (Mountain King)", hook="Avoid the red X. Hold the long ones. It gets FASTER.")

def seq(*n):      # notes one after the other: "pitch" or (pitch, length); None = silence
    o, i = [], 0
    for x in n:
        p, L = x if isinstance(x, tuple) else (x, 1)
        if p is not None: o.append((i, L, p))
        i += L
    assert i == 8, (n, i); return o
def tunes():
    T = {}
    # Beethoven, Fur Elise (1810)
    E,Ds,D,C,B,A,Gs,e,c,F,G = 64,63,62,60,59,57,56,52,48,65,67
    f1 = seq(E,Ds,E,Ds,E,B,D,C); f2 = seq((A,2),None,c+12-12,e,A,(B,2)); T["elise"] = [f1, f2, seq(None,e,Gs,B,(C,2),None,e), f1, f2, seq(None,e,C,B,(A,4)), seq(E,G,F,E,D,F,E,D), seq(C,E,D,C,(B,4))]
    # Beethoven, Ode to Joy (1824)
    C,D,E,F,G,Lg = 60,62,64,65,67,55
    T["joy"] = [seq((E,2),(E,2),(F,2),(G,2)), seq((G,2),(F,2),(E,2),(D,2)), seq((C,2),(C,2),(D,2),(E,2)), seq((E,3),D,(D,4)), seq((D,2),(D,2),(E,2),(C,2)), seq((D,2),E,F,(E,2),(C,2)), seq((D,2),E,F,(E,2),(D,2)), seq((C,2),(D,2),(Lg,4))]
    # Scott Joplin, The Entertainer (1902)
    D,Ds,E,Fs,G,A,B,H,Dh,Dsh,Eh = 62,63,64,66,67,69,71,72,74,75,76; e1 = seq(E,(H,2),E,(H,2),E,H)
    T["ragtime"] = [e1, seq((H,4),None,H,Dh,Dsh), seq(Eh,H,Dh,(Eh,2),B,(Dh,2)), seq((H,6),D,Ds), e1, seq((H,5),None,A,G), seq(Fs,A,H,(Eh,2),Dh,H,A), seq((Dh,6),D,Ds)]
    # Bizet, Toreador (Carmen, 1875)
    C,D,F,G,A,Bb,H,Dh = 60,62,65,67,69,70,72,74; t1 = seq((H,2),Dh,H,(A,2),(A,2)); t2 = seq(A,G,A,Bb,(A,4))
    T["toreador"] = [t1, t2, seq((Bb,2),G,H,(A,4)), seq((F,2),D,G,(C,4)), seq((G,2),G,G,(Dh,2),(H,2)), seq(Bb,A,G,A,(Bb,4)), t1, t2]
    # Tchaikovsky, Swan Lake (1877)
    D,G,B,Cs,Dh,Eh,Fh = 62,67,71,73,74,76,78; w1 = seq((Fh,4),B,Cs,Dh,Eh); w2 = seq((Fh,3),Dh,(Fh,3),Dh); w3 = seq((Fh,3),B,Dh,B,G,Dh)
    T["swan"] = [[(i, L, m - 12) for i, L, m in b] for b in [w1, w2, w3, seq((B,4),None,Eh,Dh,Cs), w1, w2, w3, seq((B,8))]]
    # Rimsky-Korsakov, Flight of the Bumblebee (1900)
    b1 = seq(64,63,62,61,62,61,60,59); b2 = seq(60,61,62,63,64,65,64,63); T["bee"] = [b1, b2, b1, b2, seq(64,63,62,61,60,65,64,63), seq(64,63,62,61,60,61,62,63), b1, b2]
    # When the Saints Go Marching In (traditional)
    C,D,E,F,G = 60,62,64,65,67; s1 = seq(None,C,E,F,(G,4)); T["saints"] = [s1, s1, seq(None,C,E,F,(G,2),(E,2)), seq((C,2),(E,2),(D,4)), seq(None,E,E,D,(C,3),C), seq((E,2),(G,2),G,(F,3)), seq(None,E,E,F,(G,2),(E,2)), seq((C,2),(D,2),(C,4))]
    # La Cucaracha (traditional)
    C,E,F,G,A,Bb,H,Dh = 60,64,65,67,69,70,72,74; k1 = seq(C,C,C,(F,2),(A,3)); k2 = seq(F,F,E,E,D,D,(C,2)); k3 = seq(C,C,C,(E,2),(G,3)); k4 = seq(H,Dh,H,Bb,A,G,(F,2)); T["cucaracha"] = [k1, k1, k2, k3, k3, k4, k1, k4]
    # Mozart, Eine kleine Nachtmusik (1787)
    D,Fs,G,A,B,H,Dh = 62,66,67,69,71,72,74; T["nacht"] = [seq((G,3),D,(G,3),D), seq(G,D,G,B,(Dh,4)), seq((H,3),A,(H,3),A), seq(H,A,Fs,A,(D,4)), seq((G,2),(G,3),B,A,G), seq(G,Fs,(Fs,3),A,H,Fs), seq(A,G,(G,3),B,A,G), seq(G,Fs,(Fs,2),(G,4))]
    return T
def add(key, name, tag, root, bpm, chord, hook, boss=None):
    b = tunes()[key]; w = {"TRAPPED": "The LAST tile is a trap 😭"}
    SONGS[key] = dict(name=name, tag=tag, root=root * 2, bars=b * 2, bpm=bpm, end="TRAPPED", chord=chord, levels=[("club","FEET ONLY"),("arcade","AVOID RED"),("city","HOLD IT"),("prism","GO CRAZY")], title=f"{w['TRAPPED']} ({tag})", hook=hook, boss=boss)
add("elise", "Für Elise (Beethoven)", "Fur Elise", [45,45,40,45,45,45,48,40], (134,190), (33,45,57,60,64,69,72), "Everyone knows this tune. Nobody survives this version.")
add("joy", "Ode to Joy (Beethoven)", "Ode to Joy", [48,43,48,43,43,48,43,43], (150,208), (36,48,60,64,67,72,76), "Pure joy... until the red tiles show up.")
add("ragtime", "The Entertainer (Scott Joplin)", "The Entertainer", [48,48,43,48,48,48,50,43], (138,188), (36,48,60,64,67,72,76), "Old school tune. Brand new pain.", "duck")
add("toreador", "Toreador Song from Carmen (Bizet)", "Toreador", [41,41,48,48,48,43,41,41], (134,190), (41,53,60,65,69,72,77), "Never show red to this one.", "bull")
add("swan", "Swan Lake (Tchaikovsky)", "Swan Lake", [47,47,47,47,47,47,43,47], (136,192), (35,47,59,62,66,71,74), "Ballet, but with traps.", "swan")
add("bee", "Flight of the Bumblebee (Rimsky-Korsakov)", "Bumblebee", [45,45,45,45,45,40,45,40], (146,204), (33,45,57,60,64,69,72), "You know how fast this one gets. Good luck.", "bee")
add("saints", "When the Saints Go Marching In (traditional)", "The Saints", [48,48,48,43,48,41,48,48], (140,196), (36,48,60,64,67,72,76), "Impossible not to tap your feet.", "duck")
add("cucaracha", "La Cucaracha (traditional)", "La Cucaracha", [41,41,48,48,48,41,41,41], (134,190), (41,53,60,65,69,72,77), "You will hum this all day. Sorry.")
add("nacht", "Eine kleine Nachtmusik (Mozart)", "Mozart", [43,43,50,50,43,50,43,43], (138,194), (43,55,62,67,71,74,79), "Mozart goes electro.", "wig")
# ---------- pop: original songs written for the channel, plus three famous tunes in a pop arrangement ----------
def TRI(root, q="M"): return [root, root + (4 if q == "M" else 3), root + 7]
def pops():
    T = {}; C,Dm,Em,F,G,Am = TRI(60),TRI(62,"m"),TRI(64,"m"),TRI(65),TRI(55),TRI(57,"m"); Bb, D = TRI(58), TRI(62)
    a = seq((67,2),67,(69,2),67,(64,2)); T["sugar"] = ([a, seq((62,2),62,(64,2),62,(59,2)), seq(60,64,(69,2),67,64,(60,2)), seq(65,65,(69,2),(67,4)), a, seq((71,2),71,(74,2),71,(67,2)), seq(72,71,(69,2),67,(64,3)), seq(65,67,(69,2),(67,4))], [C,G,Am,F]*2)
    a = seq(None,69,69,72,(71,2),(69,2)); T["crush"] = ([a, seq(None,65,65,69,(67,2),(65,2)), seq(None,64,67,72,(71,2),(67,2)), seq((62,3),(67,3),(71,2)), a, seq(None,69,69,72,(74,2),(72,2)), seq((76,3),(72,3),(67,2)), seq((74,2),(71,2),(67,4))], [Am,F,C,G]*2)
    T["jelly"] = ([seq(69,69,(72,2),69,69,(65,2)), seq(67,67,(72,2),67,67,(64,2)), seq(69,69,(74,2),(72,2),(69,2)), seq((70,3),(69,3),(67,2)), seq(72,72,(77,2),72,72,(69,2)), seq(72,72,(76,2),72,72,(67,2)), seq((74,2),72,69,(65,2),(69,2)), seq((70,2),(72,2),(74,4))], [F,C,Dm,Bb]*2)
    a = seq((71,3),(74,3),(71,2)); T["bounce"] = ([a, seq(69,69,None,69,(66,2),(62,2)), seq((67,3),(71,3),(67,2)), seq(64,64,None,67,(64,4)), a, seq(69,71,(74,2),(69,4)), seq((76,2),74,71,(67,2),(71,2)), seq((72,2),(71,2),(67,4))], [G,D,Em,C]*2)
    K = tunes(); T["joy_pop"] = (K["joy"], [C,G,C,G,G,G,G,C]); T["saints_pop"] = (K["saints"], [C,C,C,G,C,F,C,C]); T["cucaracha_pop"] = (K["cucaracha"], [F,F,C,C,C,F,C,F]); return T
def addpop(key, name, tag, bpm, hook, boss):
    b, ch = pops()[key]; rt = [c[0] - 12 if c[0] - 12 <= 52 else c[0] - 24 for c in ch]; c0 = ch[-1] if key.endswith("_pop") else ch[0]
    SONGS[key] = dict(name=name, tag=tag, style="pop", pop=ch * 2, root=rt * 2, bars=b * 2, bpm=bpm, end="MISSED", chord=(c0[0] - 24, c0[0] - 12, *c0, c0[0] + 12), levels=[("candy","FEET ONLY"),("club","AVOID RED"),("prism","HOLD IT"),("candy","FULL SPEED")], title=f"This beat gets stuck in your head 🎶 ({tag})", hook=hook, boss=boss)
addpop("sugar", "Sugar Steps (original song)", "Sugar Steps", (118,142), "The sweetest song. The meanest tiles.", "star")
addpop("crush", "Neon Crush (original song)", "Neon Crush", (120,146), "Late night pop. Red tiles everywhere.", "star")
addpop("jelly", "Jelly Heart (original song)", "Jelly Heart", (122,146), "Cute song, zero mercy.", "star")
addpop("bounce", "Summer Bounce (original song)", "Summer Bounce", (118,144), "Your new summer song. If you survive it.", "star")
addpop("joy_pop", "Ode to Joy, pop version (Beethoven)", "Ode to Joy Pop", (126,150), "Beethoven just dropped a pop hit.", "wig")
addpop("saints_pop", "When the Saints Go Marching In, pop version (traditional)", "The Saints Pop", (122,148), "A classic, but make it pop.", "duck")
addpop("cucaracha_pop", "La Cucaracha, pop version (traditional)", "La Cucaracha Pop", (120,146), "You know it. Your feet know it too.", "star")
def voice(f, n, v):    # sung "ah / oh / eh" made from scratch: a buzzy source through three vowel resonances
    t = np.arange(n) / SR; fr = f * (1 + .011 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / .18, 0, 1) - .05 * np.exp(-t * 45)); src = sum(np.sin(2 * np.pi * k * np.cumsum(fr) / SR) / k ** .85 for k in range(1, int(min(28, 9000 / f)) + 1))
    F = {"ah": (820, 1230, 2700), "oh": (520, 920, 2500), "eh": (580, 1850, 2600)}[v]; return sum(g * flt(src, [c * .86, c * 1.16], "band", 1) for c, g in zip(F, (1, .75, .35))) + .12 * src
def snap(rng): n = int(.12 * SR); t = np.arange(n) / SR; return flt(rng.normal(0, 1, n), [1700, 4200], "band") * np.exp(-t * 60) * 1.3
def pop_bar(M, rng, kicks, K, KB, G, b, S, t0, s):
    ch = G["pop"][b]; rt = G["root"][b]
    for k, (i, L, m) in enumerate(G["bars"][b]):       # the hook: sung, doubled by a bright pluck, then by a big synth
        t = t0 + i * s; n = int(min(1.0, L * s * .95) * SR); u = np.arange(n) / SR; v = ("ah", "oh", "eh", "ah")[(k + b) % 4]
        M.add("lead", t, voice(hz(m), n, v) * adsr(n, .012, .25, .7, .05), .52); M.add("lead", t, voice(hz(m + 12), n, v) * adsr(n, .02, .2, .6, .05), .16 + .05 * S, .3)
        M.add("lead", t, (np.sin(2 * np.pi * hz(m + 12) * u) + .35 * np.sin(2 * np.pi * hz(m + 24) * u) + .2 * square(hz(m + 12), n)) * adsr(n, .002, .16, .12, .03), .5)
        if S >= 1: M.add("lead", t, flt(supersaw(hz(m), n, rng, 7, .011), 4200 + 800 * S) * adsr(n, .005, .2, .5, .04), .22 + .09 * S)
    for i, L in ((0, 3), (3, 3), (6, 2)) if S != 2 else ((0, 1), (2, 1), (3, 1), (5, 1), (6, 1)):       # syncopated chords
        n = int(L * s * .92 * SR); 
        for m in (*ch, ch[0] + 12): M.add("pad", t0 + i * s, flt(supersaw(hz(m), n, rng, 7, .012), 2200 + 1300 * S) * adsr(n, .006, .25, .55, .05), .12 + .025 * S)
    for i in range(8):
        t = t0 + i * s; n = int(s * .85 * SR); f = hz(rt + (12 if i in (3, 6) else 0)); u = np.arange(n) / SR
        if i in ((0, 3, 6) if S == 0 else (0, 2, 3, 4, 6, 7)): M.add("bass", t, np.tanh(1.3 * (flt(saw(f, n), 520 + 250 * S) * adsr(n, .004, .12, .6, .03) + np.sin(2 * np.pi * f * u) * adsr(n, .004, .3, .75, .03))), .5)
        if i % 2 == 0:
            if S or i % 4 == 0: M.add("drum", t, K if S else KB, 1 if S else .8)
            kicks.append(t)
            if i % 4 == 2: M.add("drum", t, snap(rng), .9); (S and M.add("drum", t, clap(rng, S > 1), .75))
        else: M.add("drum", t, hat(rng, S > 0), .26)
        M.add("drum", t + s / 2, hat(rng), .13 + .03 * S, .3)
def autochart(G, bp, seed):
    """Writes a playable chart from the melody: new patterns, holds, traps and switches for every seed."""
    R = random.Random(seed); nb = len(G["bars"]); rows = [[["."] * 8 for _b in range(nb)] for _f in "LR"]; free = [0, 0]; last = 1; prevm = None; N = [set(), set()]; busy = [set(), set()]
    for b in range(nb):
        S = b // 4; s = 30 / bp[b]; clr = int(np.ceil(.3 / s)); gap = max(1, int(np.ceil(.168 / s))); blk = [set(), set()]; on = [(i, L) for i, L, m in G["bars"][b]] 
        if S in (1, 3) and b < nb - 1:                                # book room for a trap first, the other foot keeps the tune
            i = R.choice([2, 3, 4, 5]); feet = [0, 1] if (b % 4 == 2 or R.random() < .15) else [R.randrange(2)]
            if all(free[f] < b * 8 + i for f in feet) and i + clr < 8:
                for f in feet: rows[f][b][i] = "W" if len(feet) == 2 else "T"; blk[f] = set(range(b * 8 + i - 1, b * 8 + i + clr)); busy[f] |= set(range(b * 8 + i, b * 8 + i + 2))
        mode = R.choice([x for x in ("alt", "alt2", "pairs", "side") if x != prevm]); prevm = mode; side = R.randrange(2); k = 0; g0 = b * 8
        if (S == 2 and b % 4 != 3 or S == 3 and R.random() < .3) and not (blk[0] or blk[1]):      # one foot holds while the other plays the tune
            f = R.randrange(2) if free[0] <= g0 and free[1] <= g0 else (0 if free[0] <= g0 else 1); n = R.choice([4, 6, 7])
            if free[f] <= g0: rows[f][b][0] = "h"; rows[f][b][1:n] = ["="] * (n - 1); free[f] = g0 + n + 1; busy[f] |= set(range(g0, g0 + n)); last = f
        if S == 3 and on[0][0] == 0 and b % 2 == 0 and max(free) <= g0 and g0 not in blk[0] | blk[1] and rows[0][b][0] == rows[1][b][0] == ".":
            for f in (0, 1): rows[f][b][0] = "B" ; free[f] = g0 + max(gap, 2); busy[f].add(g0)
            on = on[1:]
        for i, L in on:
            g = g0 + i; ok = [f for f in (0, 1) if free[f] <= g and g not in blk[f]]
            if S == 0 and b < 2 and i % 2 and R.random() < .35: continue
            if not ok: continue
            want = 1 - last if mode in ("alt", "alt2") else (last if k % 2 else 1 - last) if mode == "pairs" else (side if i % 4 < 2 else 1 - side)
            f = want if want in ok else ok[0]; k += 1; last = f
            if L >= 4 and R.random() < .8 and not any(g < x < g + 3 for x in blk[f]): n = min([L, 8 - i - (b == nb - 1)] + [x - g - 1 for x in blk[f] if x > g]); rows[f][b][i] = "h"; rows[f][b][i+1:i+n] = ["="] * (n - 1); free[f] = g + n + 1; busy[f] |= set(range(g, g + n))
            else: rows[f][b][i] = "s" if S and R.random() < .13 else "x"; free[f] = g + gap; busy[f].add(g)
    lastT = -9
    for b in range(4, nb):                                             # traps only where the foot is free before and after
        s = 30 / bp[b]; clr = int(np.ceil(.3 / s)); want = R.choice([1, 2, 2]) if b // 4 != 2 else 1; c = [(f, i) for f in (0, 1) for i in range(8)]; R.shuffle(c)
        isfree = lambda f, g: not any(x in busy[f] for x in range(g - 1, g + clr + 1)) and g + clr < nb * 8
        both = [i for i in range(8) if isfree(0, b * 8 + i) and isfree(1, b * 8 + i)]
        if both and R.random() < .6: i = R.choice(both); rows[0][b][i] = rows[1][b][i] = "W"; busy[0].add(b * 8 + i); busy[1].add(b * 8 + i); continue
        for f, i in c:
            if want and isfree(f, b * 8 + i): rows[f][b][i] = "T"; busy[f] |= set(range(b * 8 + i, b * 8 + i + 2)); want -= 1
    return [("".join(rows[0][b]), "".join(rows[1][b])) for b in range(nb)]
def make(key, seed=1, over=None):
    G = dict(SONGS[key]); G.update(over or {}); rng = np.random.default_rng(seed); nb = len(G["bars"]); lo, hi = G["bpm"]; bp = [lo * (hi / lo) ** (i / (nb - 1)) for i in range(nb)] + [hi]
    if 'chart' not in G or seed != 1: G['chart'] = autochart(G, bp, seed)
    T0 = [0.0]
    for b in bp: T0.append(T0[-1] + 240 / b)
    e8 = [30 / b for b in bp]; press = T0[nb] + 4 * e8[nb]; dur = press + 1.12
    M = Mix(dur); P = Mix(dur); notes = []; traps = []; kicks = []; beats = [T0[b] + q * 2 * e8[b] for b in range(nb) for q in range(4)] + [T0[nb] + q * 2 * e8[nb] for q in range(5)]
    secs = [dict(i=i, t0=T0[4*i], t1=T0[4*i+4] if i < 3 else dur, bars=4, bpm=bp[4*i], world=w, rule="feet", title=t, limbs=["LF", "RF"]) for i, (w, t) in enumerate(G["levels"])]
    chart = G["chart"] + [("B.B.....", "B.B.....")]
    for b, rows in enumerate(chart):
        S = min(3, b // 4)
        for f, row in zip("LR", rows):
            assert len(row) == 8, (b, row)
            for i, c in enumerate(row):
                t = T0[b] + i * e8[b]; base = dict(t=t, sec=S, limb=f + "F", lane="LR".index(f), decoys=[])
                if c in "xs": notes.append(dict(base, switch=c == "s"))
                elif c == "h": n = 1 + len(row[i+1:]) - len(row[i+1:].lstrip("=")); notes.append(dict(base, hold=(n - .45) * e8[b]))
                elif c == "B": notes.append(dict(base, wide=True, dup=f == "R"))
                elif c == "T": traps.append(dict(base, trap=True))
                elif c == "W": traps.append(dict(base, trap=True, wide=True, dup=f == "R"))
    # sanity: every foot has time to move, and traps never ask for the foot
    for L in ("LF", "RF"):
        N = sorted([n for n in notes if n["limb"] == L], key=lambda n: n["t"])
        for a, b in zip(N, N[1:]): assert b["t"] - a["t"] - a.get("hold", 0) > .08, ("too fast", L, a["t"])
        for q in [x for x in traps if x["limb"] == L]: assert all(not (q["t"] - .1 < n["t"] < q["t"] + .29) and not (n["t"] <= q["t"] <= n["t"] + n.get("hold", 0)) for n in N), ("trap on a busy foot", L, q["t"])
    for f in "LR": notes.append(dict(t=press, sec=3, limb=f + "F", lane="LR".index(f), wide=True, dup=f == "R", decoys=[], **(dict(final=True) if G.get('win') else dict(miss=True, fake=G['end'] == 'TRAPPED'))))
    K, KB = kick(), kick(True)
    def drone(t, d, m, pan):
        n = int(d * SR); y = np.tanh(2 * flt(saw(hz(m), n) + saw(hz(m) * 1.006, n) + .6 * square(hz(m + 12), n), 1500)) * adsr(n, .01, .3, .85, .04) * (.75 + .25 * np.sin(2 * np.pi * 14 * np.arange(n) / SR)); M.add("pad", t, y, .13, pan); P.add("tap", t, y, .12, pan)
    for n in notes:
        if n.get("miss") or n.get("dup"): continue
        P.add("tap", n["t"], click(rng, n.get("wide")), 1, 0 if n.get("wide") else (-.3 if n["lane"] == 0 else .3))
        if n.get("hold", 0) > .3: b = max(i for i in range(nb) if T0[i] <= n["t"] + 1e-6); drone(n["t"], n["hold"], G["root"][b] + (0 if n["lane"] == 0 else 7), -.3 if n["lane"] == 0 else .3)
    for q in traps:
        if not q.get("dup"): n = int(.16 * SR); u = np.linspace(0, 1, n); M.add("fx", q["t"] - .02, flt(rng.normal(0, 1, n), [2500, 8000], "band") * np.sin(np.pi * u) ** 2, .35, -.4 if q["lane"] == 0 else .4)
    for S in secs:
        M.add("fx", S["t0"], crash(rng), .25 if S["i"] else .1); M.add("fx", S["t0"], boom(), .35)
        if S["i"] < 3: M.add("fx", S["t1"] - 4 * e8[4 * S["i"] + 3], riser(rng, 4 * e8[4 * S["i"] + 3]), .28)
    for b in range(nb):
        S = b // 4; s = e8[b]; rt = G["root"][b]
        if G.get("pop"): pop_bar(M, rng, kicks, K, KB, G, b, S, T0[b], s)
        else:
            for i, L, m in G["bars"][b]:
                t = T0[b] + i * s; n = int(min(.9, L * s * .93) * SR); u = np.arange(n) / SR
                pz = (square(hz(m), n) * .5 + saw(hz(m), n) * .5 + .7 * np.sin(2 * np.pi * hz(m) * u)) * adsr(n, .002, .09, .12 if L < 2 else .3, .02); M.add("lead", t, flt(pz, 2600 + 900 * S), .95 if S < 2 else .6); M.add("lead", t, (square(hz(m + 12), n) * .4 + np.sin(2 * np.pi * hz(m + 12) * u)) * adsr(n, .002, .12, .15, .02), .42 if S == 0 else .2)      # pizzicato, low + octave
                if S >= 1: M.add("lead", t, flt(supersaw(hz(m + 12), n, rng, 5, .009), 3800 + 900 * S) * adsr(n, .004, .16, .5, .03), .42 + .08 * S)
                if S >= 2: M.add("lead", t, square(hz(m + 24), n) * adsr(n, .002, .06, .12, .02), .2)
                if S == 3: M.add("lead", t, flt(supersaw(hz(m), n, rng, 5, .013), 3000) * adsr(n, .008, .2, .6, .03), .5)
            for i in range(8):
                t = T0[b] + i * s
                if i % 2 == 0: 
                    if S == 0 and i % 4: M.add("drum", t, K, .45); kicks.append(t)
                    else: M.add("drum", t, K if S else KB, 1 if S else .75); kicks.append(t)
                    if S and i % 4 == 2: M.add("drum", t, clap(rng, S > 1), .8)
                else:
                    M.add("drum", t, hat(rng, S > 0), .3 if S else .2); n = int(s * .8 * SR)
                    for iv in (24, 31): M.add("pad", t, flt(supersaw(hz(rt + iv), n, rng, 5, .01), 2400 + 900 * S) * adsr(n, .004, .08, .2, .03), .13 + .03 * S)     # off-beat chord
                if S >= 2: M.add("drum", t + s / 2, hat(rng), .2)
                if S == 3 and i in (3, 7): M.add("drum", t + s / 2, K, .6)
                n = int(s * (.9 if S else .7) * SR); f = hz(rt - 12 + (12 if (S and i % 2) else 0)); u = np.arange(n) / SR
                if S or i % 2 == 0: M.add("bass", t, np.tanh(1.5 * flt(saw(f, n) + .5 * square(f, n), 480 + 330 * S) * adsr(n, .003, .1, .6, .02) + .8 * np.sin(2 * np.pi * f * u) * adsr(n, .003, .3, .7, .02)), .5)
        if b % 4 == 3 and S < 3:
            for h in range(8): M.add("drum", T0[b] + (4 + h / 2) * s, clap(rng), .12 + .06 * h)
    for i in (0, 2):     # the famous final hits
        t = T0[nb] + i * e8[nb]; n = int(.2 * SR); M.add("drum", t, KB, 1); M.add("drum", t, clap(rng, True), 1); M.add("fx", t, crash(rng), .3); kicks.append(t)
        for m in G["chord"]: M.add("lead", t, flt(supersaw(hz(m), n, rng, 5, .012), 5000) * adsr(n, .003, .15, .5, .04), .34)
    for X in (M, P):
        X.add("fx", press, boom(), 1); n = int(.5 * SR); X.add("fx", press, sum(flt(supersaw(hz(m + 12), n, rng, 5, .01), 6000) for m in G["chord"]) * adsr(n, .003, .4, .6, .1) if G.get("win") else np.tanh(3 * flt(saw(98, n) + saw(104, n), 1500)) * adsr(n, .003, 1, .9, .08), .3 if G.get("win") else .5); X.add("fx", press + .12, whoosh(rng, dur - press - .12), .8)
    M.add("fx", T0[nb] + 2.6 * e8[nb], riser(rng, 1.3 * e8[nb]), .5)
    n = M.n; sc = np.ones(n + SR * 4); tt = np.arange(int(.2 * SR)) / SR; dk = 1 - .6 * np.exp(-tt * 15)
    for k in kicks: a = int(k * SR); sc[a:a + len(dk)] = np.minimum(sc[a:a + len(dk)], dk)
    B = M.b; L = int(1.1 * SR); ir = rng.normal(0, 1, (2, L)) * np.exp(-np.arange(L) / SR * 4.5); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    wet = B["lead"] * .2 + B["pad"] * .15 + B["fx"] * .1 + B["drum"] * .04; wet = np.stack([flt(fftconvolve(wet[c], ir[c])[:n + SR * 4], [300, 7000], "band") for c in (0, 1)])
    mus = .85 * B["drum"] + .75 * B["bass"] * sc + .85 * B["pad"] * sc + 1.55 * B["lead"] * (.75 + .25 * sc) + .7 * B["fx"] + .5 * P.b["tap"] + wet
    mus = np.stack([flt(c, 28, "high") for c in mus]); tail = mus[:, n:].copy(); mus = mus[:, :n]; mus[:, :tail.shape[1]] += tail; mus = np.tanh(1.1 * mus / np.percentile(np.abs(mus), 99.6)) * .74
    alln = sorted(notes + traps, key=lambda k: k["t"])
    lv = "\n".join(f"Level {i + 1}: {t.title()}" for i, (w, t) in enumerate(G["levels"])); h = G["tag"].lower().replace("'", "").replace(" ", "")
    meta = dict(title=G["title"], description=f"{G['hook']}\n\n{lv}\nSpeed: {round(lo)} to {round(hi)} BPM\n\nWhat % would you reach? Tell me below 👇\nNew level soon, subscribe so you don't miss it.\n\nMusic: {G['name']}, {'written' if 'original' in G['name'] else 'arranged'} and performed by BonkTiles.\n\n#shorts #rhythmgame #{'popmusic' if G.get('pop') else h}", tags=["rhythm game", "feet only", "tiles", "music game", "satisfying", "shorts", G["tag"], G["name"]], categoryId="20", madeForKids=False)
    return mus, dict(mode="soles", song=G["name"], end=G["end"], win=bool(G.get("win")), boss=G.get("boss"), style=G.get("style", "classic"), bpm=[round(lo), round(hi)], seed=seed, dur=dur, press=press, sections=secs, notes=[n for n in alln if not n.get("trap")], traps=[n for n in alln if n.get("trap")], kicks=sorted(set(kicks)), beats=beats, meta=meta)
def make_ok(key, seed, over=None):
    """Same song + same seed = same episode; if a chart breaks a rule, move on to the next variation."""
    for k in range(60):
        try: return make(key, seed + 1000 * k, over)
        except AssertionError: continue
    raise SystemExit("no playable chart found")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--song", default="mountain", choices=SONGS); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--out", required=True); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); m, ep = make_ok(a.song, a.seed)
    with wave.open(f"{a.out}/music.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m.T * 32767).astype("<i2").tobytes())
    json.dump(ep, open(f"{a.out}/episode.json", "w"), indent=1); print(f"{ep['dur']:.2f}s, {len(ep['notes'])} steps, {len(ep['traps'])} traps, fake at {ep['press']:.2f}s", [round(s['t0'], 2) for s in ep['sections']])
