"""Musique et bruitages générés en code, mixage avec ducking sous la voix, export des pistes séparées.
La normalisation finale (YouTube : -14 LUFS intégrés, crête vraie -1 dBTP) est faite ensuite par ffmpeg loudnorm en deux passes."""
import os, sys, json, math, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
sys.path.insert(0, os.path.dirname(__file__))
from chronologie import DUREE, DECALAGE_VO, EVENEMENTS

SR = 48000
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(RACINE, "audio", "gen")
rng = np.random.default_rng(1925)
N = int(DUREE * SR)

def t_(d):
    return np.arange(int(d * SR)) / SR

def filtre(x, typ, f, ordre=2):
    sos = butter(ordre, f, btype=typ, fs=SR, output="sos")
    return sosfilt(sos, x)

def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.1, tenue=None):
    tenue = tenue if tenue is not None else n / SR - a - d - r
    seg = [np.linspace(0, 1, max(1, int(a * SR))), np.linspace(1, s, max(1, int(d * SR))),
           np.full(max(0, int(tenue * SR)), s), np.linspace(s, 0, max(1, int(r * SR)))]
    e = np.concatenate(seg)
    out = np.zeros(n)
    out[:min(n, len(e))] = e[:n]
    return out

def poser(piste, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(piste):
        return
    j = min(len(piste), i + len(x))
    piste[i:j] += gain * x[:j - i]

def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)

# ------------------------------------------------------------ instruments
def pizz(freq, dur=0.6):
    """Contrebasse pizzicato (Karplus-Strong)."""
    n = int(dur * SR)
    p = int(SR / freq)
    buf = rng.uniform(-1, 1, p)
    buf = filtre(buf, "low", 1200)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return filtre(out, "low", 900) * np.exp(-t_(dur) * 3.5)

def accordeon(freqs, dur, vol=1.0):
    """Anches désaccordées (effet « musette ») + trémolo, timbre en dents de scie filtré."""
    tt = t_(dur)
    x = np.zeros(len(tt))
    for f in freqs:
        for det in (-0.0035, 0.0, 0.0035):
            ph = 2 * np.pi * f * (1 + det) * tt
            for k in range(1, 9):
                x += np.sin(k * ph) / k * (0.9 ** k)
    x *= 1 + 0.18 * np.sin(2 * np.pi * 5.8 * tt)
    x = filtre(x, "low", 2600)
    return vol * x / (len(freqs) * 6) * env_adsr(len(tt), 0.02, 0.08, 0.7, 0.12)

def balai(dur=0.25):
    tt = t_(dur)
    x = filtre(rng.normal(0, 1, len(tt)), "band", [2500, 9000])
    return x * (np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2) * 0.12

def timbale(freq=73.4, dur=1.6):
    tt = t_(dur)
    x = np.sin(2 * np.pi * freq * tt * (1 + 0.15 * np.exp(-tt * 20))) * np.exp(-tt * 2.5)
    return x + 0.3 * filtre(rng.normal(0, 1, len(tt)), "low", 300) * np.exp(-tt * 12)

# ------------------------------------------------------------ musique
def musique():
    """Tango-musette nocturne en ré mineur, 100 BPM.
    Coupée net à l'arrêt sur image (« Petit problème »), reprise à la coupe vers le gros plan, coup final au titre."""
    m = np.zeros(N)
    bpm = 100
    temps = 60 / bpm
    grille = [(50, [62, 65, 69]), (50, [62, 65, 69]), (55, [62, 67, 70]), (57, [61, 64, 67, 69]),
              (50, [62, 65, 69]), (46, [62, 65, 70]), (55, [62, 67, 70]), (57, [61, 64, 67, 69])]
    t0 = 0.10
    mesure = 0
    while t0 < 17.2:
        basse, acc = grille[mesure % len(grille)]
        for b in range(4):
            tb = t0 + b * temps
            if tb >= 17.2:
                break
            if b in (0, 2):  # basse : fondamentale puis quinte (motif de tango)
                poser(m, pizz(note(basse - 12 + (7 if b == 2 else 0))), tb, 0.55)
            if b in (1, 3):
                poser(m, balai(), tb, 1.0)
            # accords « staccato » sur le temps et le contretemps du 4e temps (rythme de tango)
            if b in (0, 1, 2):
                poser(m, accordeon([note(f) for f in acc], 0.22), tb + (0.0 if b != 2 else temps * 0.5), 0.33)
        # petite phrase mélodique pendant l'ouverture et les respirations du texte
        mesure += 1
        t0 += 4 * temps
    melodie = [(0.10, 74, 0.5), (0.70, 73, 0.25), (0.95, 74, 0.25), (1.20, 77, 0.6), (1.85, 76, 0.25), (2.10, 74, 0.6)]
    for (tm, n_, d) in melodie:
        poser(m, accordeon([note(n_)], d + 0.1), tm, 0.45)
    # coupure à l'arrêt sur image (bande qui s'arrête) puis silence jusqu'au gros plan
    a, b = int(11.80 * SR), int(13.85 * SR)
    arret = int(0.18 * SR)
    seg = m[a:a + arret].copy()
    vit = np.linspace(1, 0.05, arret)          # ralentissement façon « tape stop »
    pos = np.cumsum(vit); pos = np.clip(pos.astype(int), 0, arret - 1)
    m[a:a + arret] = seg[pos] * np.linspace(1, 0, arret)
    m[a + arret:b] = 0
    # bourdon grave pendant le gel (tension)
    tt = t_(13.85 - 11.98)
    bourdon = 0.10 * (np.sin(2 * np.pi * 36.7 * tt) + 0.5 * np.sin(2 * np.pi * 73.4 * tt * 1.003)) * np.minimum(1, tt * 2)
    poser(m, bourdon, 11.98)
    # final : accord tenu + timbale au titre
    poser(m, accordeon([note(f) for f in (50, 62, 65, 69, 74)], 2.6, vol=1.6), 17.30, 0.5)
    poser(m, timbale(), 17.30, 0.9)
    return m

# ------------------------------------------------------------ bruitages
def souffle(d=0.38):
    tt = t_(d)
    x = rng.normal(0, 1, len(tt))
    # filtre passe-bande glissant : on mélange deux bandes selon le temps
    bas, haut = filtre(x, "band", [300, 1200]), filtre(x, "band", [1500, 5000])
    u = tt / d
    y = bas * (1 - u) + haut * u
    return 0.5 * y * np.sin(np.pi * u) ** 1.5

def pop():
    tt = t_(0.09)
    f = 900 * np.exp(-tt * 25) + 250
    return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40)

def bulle():
    tt = t_(0.10)
    f = 280 + 520 * (tt / 0.10)
    return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)

def tampon(lourd=False):
    d = 0.5 if lourd else 0.3
    tt = t_(d)
    f = (140 if lourd else 180) * np.exp(-tt * 18) + (45 if lourd else 70)
    corps = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * (8 if lourd else 14))
    claque = filtre(rng.normal(0, 1, len(tt)), "band", [800, 4000]) * np.exp(-tt * 60)
    return (1.0 if lourd else 0.8) * (corps + 0.5 * claque)

def papier():
    tt = t_(0.45)
    x = filtre(rng.normal(0, 1, len(tt)), "band", [1200, 7000])
    gr = 1 + 0.6 * np.sign(np.sin(2 * np.pi * 37 * tt))
    return 0.22 * x * gr * np.sin(np.pi * tt / 0.45)

def cloche(f0=1760, d=1.2, vol=0.3):
    tt = t_(d)
    x = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * k) for r, a, k in ((1, 1, 3), (2.76, 0.5, 5), (5.4, 0.25, 8)))
    return vol * x

def balancier():
    tt = t_(0.6)
    grince = np.sin(2 * np.pi * (180 + 60 * np.sin(2 * np.pi * 7 * tt)) * tt) * np.sin(np.pi * tt / 0.6) * 0.15
    out = np.zeros(int(1.3 * SR))
    out[:len(grince)] += grince
    c = cloche(1318, 1.1, 0.25)
    out[int(0.15 * SR):int(0.15 * SR) + len(c)] += c[:len(out) - int(0.15 * SR)]
    return out

def scratch():
    d = 0.35
    tt = t_(d)
    x = rng.normal(0, 1, len(tt))
    # filtre résonant dont la fréquence fait un aller-retour (main sur le disque)
    fc = 600 + 2400 * np.abs(np.sin(2 * np.pi * 4.3 * tt))
    y = np.zeros_like(x); b1 = b2 = 0.0
    r = 0.985
    for i in range(len(x)):
        w = 2 * np.pi * fc[i] / SR
        v = x[i] + 2 * r * math.cos(w) * b1 - r * r * b2
        y[i] = v; b2 = b1; b1 = v
    y /= np.max(np.abs(y)) + 1e-9
    return 0.5 * y * np.exp(-tt * 3)

def feutre():
    d = 0.42
    tt = t_(d)
    x = filtre(rng.normal(0, 1, len(tt)), "band", [2000, 6000])
    trait = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * tt))   # 6 allers-retours du feutre
    return 0.3 * x * trait

def ting():
    a = cloche(2637, 1.0, 0.22); a[:int(0.8 * SR)] += cloche(3951, 0.8, 0.1)
    return a

def impact():
    d = 2.0
    tt = t_(d)
    boum = np.sin(2 * np.pi * (60 * np.exp(-tt * 6) + 38) * tt) * np.exp(-tt * 2.2)
    eclat = filtre(rng.normal(0, 1, len(tt)), "high", 3000) * np.exp(-tt * 3.5) * 0.35
    return 0.9 * (boum + eclat)

SFX = {"souffle": (souffle, 0.0), "pop": (pop, 0.0), "bulle": (bulle, 0.0), "tampon": (lambda: tampon(False), 0.0),
       "tampon_lourd": (lambda: tampon(True), 0.0), "papier": (papier, 0.0), "balancier": (balancier, 0.0),
       "scratch": (scratch, 0.0), "feutre": (feutre, 0.0), "ting": (ting, 0.0), "impact": (impact, 0.0)}
GAIN_SFX = {"souffle": 0.7, "pop": 0.8, "bulle": 0.7, "tampon": 0.9, "tampon_lourd": 1.0, "papier": 0.8,
            "balancier": 0.8, "scratch": 0.9, "feutre": 0.8, "ting": 0.8, "impact": 0.9}

def bruitages():
    g, d = np.zeros(N), np.zeros(N)   # canaux gauche/droite (léger placement stéréo)
    for (t, typ, _) in EVENEMENTS:
        x = SFX[typ][0]()
        # le « souffle » d'une coupe démarre légèrement avant la coupe
        tt = t - (0.18 if typ == "souffle" else 0.0)
        pan = {"pop": -0.25, "bulle": 0.0, "ting": 0.3, "balancier": 0.35}.get(typ, 0.0)
        poser(g, x, max(0, tt), GAIN_SFX[typ] * (1 - pan))
        poser(d, x, max(0, tt), GAIN_SFX[typ] * (1 + pan))
    return g, d

# ------------------------------------------------------------ réverbération (cohésion des pistes)
def reverb(x, duree=0.9, melange=0.18):
    tt = t_(duree)
    ir = rng.normal(0, 1, len(tt)) * np.exp(-tt * 6.5)
    ir = filtre(ir, "low", 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    return (1 - melange) * x + melange * fftconvolve(x, ir)[:len(x)]

# ------------------------------------------------------------ voix
def voix():
    f = os.path.join(RACINE, "audio", "vo", "vo_echantillon.wav")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).astype(np.float64)
    v = filtre(v, "high", 80)
    out = np.zeros(N)
    poser(out, v, DECALAGE_VO)
    return out

def enveloppe(x, attaque=0.010, relache=0.30, anticipation=0.06):
    a, r = math.exp(-1 / (attaque * SR)), math.exp(-1 / (relache * SR))
    rect = np.abs(x)
    env = np.zeros_like(rect); e = 0.0
    for i in range(len(rect)):
        c = a if rect[i] > e else r
        e = c * e + (1 - c) * rect[i]
        env[i] = e
    k = int(anticipation * SR)               # la musique baisse un peu AVANT le mot
    env = np.concatenate([env[k:], np.zeros(k)])
    return env

def ducking(env_voix, profondeur_db=-11.0, seuil=0.01):
    """Gain appliqué à la musique : 0 dB sans voix, `profondeur_db` quand la voix parle."""
    presence = np.clip(env_voix / seuil, 0, 1)
    # lissage supplémentaire de la courbe de gain (évite le « pompage »)
    k = int(0.12 * SR)
    noyau = np.hanning(k); noyau /= noyau.sum()
    presence = np.convolve(presence, noyau, mode="same")
    return 10 ** (profondeur_db * presence / 20)

def ecrire(nom, g, d=None):
    d = g if d is None else d
    st = np.stack([g, d], 1).astype(np.float32)
    f = os.path.join(GEN, nom)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", f], input=st.tobytes(), check=True)
    return f

if __name__ == "__main__":
    os.makedirs(GEN, exist_ok=True)
    v = voix()
    mus = reverb(musique(), 1.1, 0.22)
    bg, bd = bruitages()
    bg, bd = reverb(bg, 0.7, 0.12), reverb(bd, 0.7, 0.12)
    env = enveloppe(v)
    gain = ducking(env)
    # fondu de sortie commun sur la dernière demi-seconde
    fin = np.ones(N); nf = int(0.6 * SR); fin[-nf:] = np.linspace(1, 0, nf) ** 2
    mus_d = mus * gain * 0.80
    G = (v * 1.0 + mus_d + bg * 0.55) * fin
    D = (v * 1.0 + mus_d + bd * 0.55) * fin
    ecrire("piste_voix.wav", v)
    ecrire("piste_musique_avant_ducking.wav", mus * 0.80)
    ecrire("piste_musique_apres_ducking.wav", mus_d)
    ecrire("piste_bruitages.wav", bg * 0.55, bd * 0.55)
    f = ecrire("mix_avant_normalisation.wav", G, D)
    # statistiques de ducking
    parle = env > 0.01
    stats = {"reduction_musique_sous_la_voix_dB": round(float(20 * np.log10(np.median(gain[parle]))), 2),
             "reduction_hors_voix_dB": round(float(20 * np.log10(np.median(gain[~parle]))), 2),
             "part_du_temps_avec_voix": round(float(parle.mean()), 3)}
    json.dump(stats, open(os.path.join(GEN, "ducking.json"), "w"), indent=1)
    print(f, stats)
