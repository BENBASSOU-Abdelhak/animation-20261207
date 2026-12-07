"""Vérifie la voix off avec un modèle de reconnaissance vocale (Whisper via faster-whisper).
Compare la transcription au script (taux d'erreur par mot) et contrôle chaque nom de la liste de prononciation."""
import json, re, sys, unicodedata
from faster_whisper import WhisperModel
import subprocess, numpy as np
def charger_audio(f):
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw, np.float32)
sys.path.insert(0, "tools"); from lexique import charger, appliquer_alias

def norm(t):
    t = unicodedata.normalize("NFC", t.lower()).replace("’", "'")
    t = re.sub(r"[^\w'\- ]", " ", t).replace("-", " ")
    return t.split()

def wer(ref, hyp):
    d = [[i + j if i * j == 0 else 0 for j in range(len(hyp) + 1)] for i in range(len(ref) + 1)]
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (ref[i-1] != hyp[j-1]))
    return d[-1][-1] / max(1, len(ref))

audio, script, lex, sortie, modele = sys.argv[1:6]
regles = charger(lex)
texte = open(script, encoding="utf-8").read().strip()
m = WhisperModel(modele, device="cpu", compute_type="int8")
segs, info = m.transcribe(charger_audio(audio), language="fr", beam_size=5, word_timestamps=True,
                          initial_prompt=None)  # pas d'amorce : on ne souffle pas les noms au modèle
segs = list(segs)
hyp_txt = " ".join(s.text.strip() for s in segs)
mots = [{"mot": w.word.strip(), "debut": round(w.start, 3), "fin": round(w.end, 3), "proba": round(w.probability, 3)} for s in segs for w in s.words]
def canon(t):
    # ramène chaque variante acceptée (alias, graphies attendues) à la forme écrite du script
    for r in regles:
        for v in sorted(set(r["attendu_stt"] + ([r["alias"]] if "alias" in r else [])), key=len, reverse=True):
            t = re.sub(r"(?<!\w)" + re.escape(v) + r"(?!\w)", r["ecrit"], t, flags=re.I)
    return t
ref = norm(canon(texte)); hyp = norm(canon(hyp_txt))
taux = wer(ref, hyp)
noms = []
for r in regles:
    if re.search(r"(?<!\w)" + re.escape(r["ecrit"]) + r"(?!\w)", texte):
        ok = any(a.lower() in hyp_txt.lower() for a in r["attendu_stt"])
        noms.append({"ecrit": r["ecrit"], "attendu": r["attendu_stt"], "retrouve": ok})
rapport = {"modele_stt": f"whisper-{modele} (faster-whisper, CPU int8)", "langue_detectee": info.language,
           "transcription": hyp_txt, "taux_erreur_mots": round(taux, 4), "ecarts": [(a, b) for a, b in __import__("difflib").SequenceMatcher(None, ref, hyp).get_opcodes() and [(" ".join(ref[i1:i2]), " ".join(hyp[j1:j2])) for t_, i1, i2, j1, j2 in __import__("difflib").SequenceMatcher(None, ref, hyp).get_opcodes() if t_ != "equal"]], "noms": noms, "mots": mots,
           "verdict": "OK" if taux <= 0.05 and all(n["retrouve"] for n in noms) else "À REVOIR"}
json.dump(rapport, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Transcription :", hyp_txt); print("Taux d'erreur par mot :", f"{taux:.1%}")
for n in noms: print(("  ✔ " if n["retrouve"] else "  ✘ ") + n["ecrit"])
print("Écarts :", rapport["ecarts"]); print("Verdict :", rapport["verdict"])
