"""Chronologie de l'échantillon (20 s, 30 i/s).
Source unique de vérité partagée par le rendu image et par le mixage son :
chaque « événement » visuel (apparition qui snappe, tampon, coupe) a son bruitage au même instant.
Les instants de la voix off viennent de la reconnaissance vocale (audio/vo/verification_stt.json) + DECALAGE_VO.
"""
IPS = 30
DUREE = 20.0
DECALAGE_VO = 1.0          # la voix off commence à 1,0 s (laisse la place à l'ouverture musicale)

# Plans : (identifiant, début s, fin s, description)
PLANS = [
    ("P1_paris_nuit",   0.00,  3.40, "Paris la nuit, la tour au loin, carton PARIS • 1925"),
    ("P2_salon",        3.40,  6.20, "Salon de l'hôtel de Crillon, les ferrailleurs apparaissent un par un"),
    ("P3_secret",       6.20,  8.40, "Le « haut fonctionnaire » : chut, tampon SECRET D'ÉTAT"),
    ("P4_plan_tour",    8.40, 11.55, "Plan de la tour sur la table : DÉMOLITION, puis AU PLUS OFFRANT"),
    ("P5_probleme",    11.55, 13.85, "Arrêt sur image : l'insigne HAUT FONCTIONNAIRE est barré"),
    ("P6_nom",         13.85, 15.50, "Gros plan : VICTOR LUSTIG"),
    ("P7_titre",       15.50, 20.00, "La tour : À VENDRE → PAS À VENDRE, puis titre"),
]

# Événements : (instant absolu s, type de bruitage, description)
EVENEMENTS = [
    (0.00, "souffle",   "ouverture : poussée caméra"),
    (1.05, "pop",       "carton PARIS • 1925"),
    (3.40, "souffle",   "coupe vers le salon"),
    (4.62, "pop",       "carton HÔTEL DE CRILLON"),
    (5.30, "bulle",     "ferrailleur 1"),
    (5.45, "bulle",     "ferrailleur 2"),
    (5.60, "bulle",     "ferrailleur 3"),
    (5.75, "bulle",     "ferrailleur 4"),
    (5.90, "bulle",     "ferrailleur 5"),
    (6.20, "souffle",   "coupe vers le fonctionnaire"),
    (7.70, "tampon",    "tampon SECRET D'ÉTAT"),
    (8.40, "papier",    "le plan glisse sur la table"),
    (9.45, "tampon_lourd", "tampon DÉMOLITION"),
    (10.35, "balancier", "l'étiquette AU PLUS OFFRANT tombe et se balance"),
    (11.55, "souffle",  "coupe"),
    (11.80, "scratch",  "arrêt sur image : « Petit problème »"),
    (12.95, "feutre",   "l'insigne est barré au feutre"),
    (13.85, "souffle",  "coupe vers le gros plan"),
    (14.42, "pop",      "carton VICTOR LUSTIG"),
    (14.95, "ting",     "reflet du monocle"),
    (15.50, "souffle",  "coupe vers la tour"),
    (15.62, "bulle",    "panneau À VENDRE"),
    (16.30, "tampon",   "tampon PAS sur le panneau"),
    (17.30, "impact",   "titre"),
]

def plan_de(t):
    for p in PLANS:
        if p[1] <= t < p[2]:
            return p
    return PLANS[-1]
