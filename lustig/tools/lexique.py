"""Liste de prononciation : applique les alias au texte et produit le dictionnaire IPA pour la synthèse."""
import json, re, sys
def charger(chemin): return json.load(open(chemin, encoding="utf-8"))["regles"]
def appliquer_alias(texte, regles):
    for r in sorted(regles, key=lambda r: -len(r["ecrit"])):
        if "alias" in r:
            texte = re.sub(r"(?<!\w)" + re.escape(r["ecrit"]) + r"(?!\w)", r["alias"], texte)
    return texte
def dico_ipa(regles, texte):
    return {r["ecrit"]: r["ipa"] for r in regles if "ipa" in r and re.search(r"(?<!\w)"+re.escape(r["ecrit"])+r"(?!\w)", texte)}
if __name__ == "__main__":
    regles = charger(sys.argv[2]); t = open(sys.argv[1], encoding="utf-8").read().strip()
    print(json.dumps({"texte": appliquer_alias(t, regles), "dictionnaire": dico_ipa(regles, t)}, ensure_ascii=False, indent=1))
