"""Bibliothèque de dessin (Cairo) : style plat, contours épais, éclairage de nuit, mouvements qui snappent.
Tout est dessiné en code ; aucune image externe."""
import math, random
import cairo
import numpy as np

W, H = 1920, 1080

def hx(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

# ---------- Palette (charte originale « Paris, nuit de 1925 ») ----------
ENCRE      = hx("#15111C")   # contour
NUIT_HAUT  = hx("#0A0F24")
NUIT_BAS   = hx("#24305A")
LUNE       = hx("#F3E6C4")
FENETRE    = hx("#FFC861")   # lumière chaude des fenêtres
OR         = hx("#E9B44C")
VELOURS    = hx("#8E1F2F")   # rideaux, accents rouges
ROUGE_TAMPON = hx("#D7263D")
CREME      = hx("#F4ECD8")
MUR_SALON  = hx("#1E3A4C")
MUR_SALON_C = hx("#28506A")
PARQUET    = hx("#4A2E22")
PARQUET_C  = hx("#5C3A2A")
PEAU       = hx("#F1C7A1")
PEAU_OMBRE = hx("#D9A47F")
COSTUME_L  = hx("#3A2D4F")   # Lustig : aubergine
COSTUME_L_C = hx("#4B3B66")
BLEU_PLAN  = hx("#1D4E89")
BLANC      = hx("#FFFFFF")
JAUNE_CARTOUCHE = hx("#FFD23F")

LW = 7.0  # épaisseur du contour à 1080p

# ---------- Courbes de mouvement ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_back(x, s=2.2):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1

def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def snap(t, t0, duree=0.22, s=2.2):
    """0 avant t0, puis arrive à 1 en `duree` avec dépassement (l'effet « snap »)."""
    if t < t0:
        return 0.0
    k = ease_out_back((t - t0) / duree, s)
    return k if k > 0.02 else 0.0   # évite une échelle quasi nulle (matrice non inversible)

def ressort(t, t0, freq=3.2, amort=5.0):
    """Oscillation amortie après t0 (balancier, rebond)."""
    if t < t0:
        return 0.0
    u = t - t0
    return math.exp(-amort * u) * math.sin(2 * math.pi * freq * u)

def tient_sur_deux(t, ips=30):
    """Quantifie le temps « sur deux » (12 positions/s) pour les petites animations de personnage."""
    return math.floor(t * ips / 2) * 2 / ips

# ---------- Primitives ----------
def src(ctx, c):
    ctx.set_source_rgba(*c)

def remplir_contour(ctx, couleur, lw=LW, contour=ENCRE):
    src(ctx, couleur)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    src(ctx, contour)
    ctx.stroke()

def rect_arrondi(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def ellipse(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()

def membre(ctx, pts, epaisseur, couleur, lw=LW):
    """Bras/jambe : trait épais rempli + contour (deux passes)."""
    for larg, c in ((epaisseur + 2 * lw, ENCRE), (epaisseur, couleur)):
        ctx.new_path()
        ctx.move_to(*pts[0])
        if len(pts) == 3:
            ctx.curve_to(pts[1][0], pts[1][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
        else:
            for p in pts[1:]:
                ctx.line_to(*p)
        ctx.set_line_width(larg)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        src(ctx, c)
        ctx.stroke()

def texte(ctx, s, x, y, taille, police="Anton", couleur=BLANC, contour=ENCRE, lw=8, ancre="g", inclinaison=0.0):
    ctx.save()
    ctx.select_font_face(police, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(taille)
    ext = ctx.text_extents(s)
    dx = {"g": 0, "c": -ext.width / 2 - ext.x_bearing, "d": -ext.width - ext.x_bearing}[ancre]
    ctx.translate(x, y)
    ctx.rotate(inclinaison)
    ctx.move_to(dx, 0)
    ctx.text_path(s)
    if contour is not None:
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        src(ctx, contour)
        ctx.stroke_preserve()
    src(ctx, couleur)
    ctx.fill()
    ctx.restore()
    return ext

def mesure(ctx, s, taille, police="Anton"):
    ctx.save()
    ctx.select_font_face(police, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(taille)
    e = ctx.text_extents(s)
    ctx.restore()
    return e

# ---------- Décors ----------
def ciel_nuit(ctx, graine=3, derive=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *NUIT_HAUT)
    g.add_color_stop_rgba(1, *NUIT_BAS)
    ctx.set_source(g)
    ctx.paint()
    rnd = random.Random(graine)
    for _ in range(140):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.6), rnd.choice((1.5, 2, 2.5, 3.5))
        a = 0.35 + 0.5 * rnd.random()
        ctx.arc(x - derive * 0.2, y, r, 0, 2 * math.pi)
        src(ctx, hx("#FFF4D6", a))
        ctx.fill()

def lune(ctx, x, y, r):
    halo = cairo.RadialGradient(x, y, r, x, y, r * 3.2)
    halo.add_color_stop_rgba(0, *hx("#F3E6C4", 0.28))
    halo.add_color_stop_rgba(1, *hx("#F3E6C4", 0.0))
    ctx.set_source(halo)
    ctx.arc(x, y, r * 3.2, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    remplir_contour(ctx, LUNE)
    for (dx, dy, rr) in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.12), (0.1, -0.45, 0.09)):
        ctx.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi)
        src(ctx, hx("#E2D2A8"))
        ctx.fill()

def nuage(ctx, x, y, s, couleur=hx("#2E3B66")):
    ctx.new_path()
    for (dx, dy, r) in ((0, 0, 60), (70, -25, 70), (150, 0, 55), (75, 15, 60)):
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    src(ctx, couleur)
    ctx.fill()

def profil_tour(u):
    """Demi-largeur relative de la tour à la hauteur u (0 = sol, 1 = sommet)."""
    return 0.5 * (1 - u) ** 2.35 * 0.92 + 0.012

def tour(ctx, x, sol, h, mode="nuit", lumieres=1.0, t=0.0):
    """Tour dessinée en code : silhouette pleine (mode « nuit ») ou trait blanc (mode « plan »)."""
    pts_g, pts_d = [], []
    N = 60
    for i in range(N + 1):
        u = 0.93 * i / N
        w = profil_tour(u) * h
        pts_g.append((x - w, sol - u * h))
        pts_d.append((x + w, sol - u * h))
    ctx.new_path()
    ctx.move_to(*pts_g[0])
    for p in pts_g[1:]:
        ctx.line_to(*p)
    ctx.line_to(x, sol - h)          # flèche
    for p in reversed(pts_d):
        ctx.line_to(*p)
    ctx.close_path()
    # arche entre les piliers (soustraite en pair-impair)
    ua = 0.19
    wa = profil_tour(ua) * h
    larg_arche = profil_tour(0) * h * 0.62
    ctx.move_to(x - larg_arche, sol)
    ctx.curve_to(x - larg_arche * 0.9, sol - ua * h * 0.95, x + larg_arche * 0.9, sol - ua * h * 0.95, x + larg_arche, sol)
    ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    if mode == "nuit":
        remplir_contour(ctx, hx("#1B1733"))
    else:
        ctx.set_line_width(4)
        src(ctx, hx("#EAF2FF", 0.95))
        ctx.stroke()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    # plateformes
    for up, ep in ((0.19, 0.022), (0.385, 0.016), (0.885, 0.012)):
        w = profil_tour(up) * h * 1.18
        ctx.rectangle(x - w, sol - up * h - ep * h, 2 * w, ep * h)
        if mode == "nuit":
            remplir_contour(ctx, hx("#2A2450"), lw=LW * 0.8)
        else:
            ctx.set_line_width(4)
            src(ctx, hx("#EAF2FF", 0.95))
            ctx.stroke()
    # croisillons
    col = hx("#3A3470") if mode == "nuit" else hx("#BFD6F5", 0.8)
    ctx.set_line_width(2.5 if mode == "nuit" else 2)
    src(ctx, col)
    for k in range(14):
        u0, u1 = 0.21 + k * 0.048, 0.21 + (k + 1) * 0.048
        if u1 > 0.87:
            break
        for sgn in (-1, 1):
            w0, w1 = profil_tour(u0) * h, profil_tour(u1) * h
            ctx.move_to(x + sgn * w0 * 0.95, sol - u0 * h)
            ctx.line_to(x - sgn * w1 * 0.1, sol - u1 * h)
    ctx.stroke()
    # ampoules le long des arêtes
    if mode == "nuit" and lumieres > 0:
        for i in range(2, N, 3):
            u = 0.93 * i / N
            w = profil_tour(u) * h
            sc = 0.6 + 0.4 * math.sin(t * 6 + i)
            for sx in (x - w, x + w):
                ctx.arc(sx, sol - u * h, 3.2, 0, 2 * math.pi)
                src(ctx, hx("#FFD98A", lumieres * sc))
                ctx.fill()
        ctx.arc(x, sol - h, 7 + 2 * math.sin(t * 4), 0, 2 * math.pi)
        src(ctx, hx("#FF6B5B", lumieres))
        ctx.fill()

def immeubles(ctx, sol, graine, couleur, fenetres=True, decal=0.0, hauteur=(160, 280), t=0.0):
    rnd = random.Random(graine)
    x = -300 + decal
    while x < W + 300:
        w = rnd.uniform(140, 260)
        h = rnd.uniform(*hauteur)
        haut = sol - h
        # corps + toit mansardé
        ctx.new_path()
        ctx.move_to(x, sol)
        ctx.line_to(x, haut)
        ctx.line_to(x + 18, haut - 46)
        ctx.line_to(x + w - 18, haut - 46)
        ctx.line_to(x + w, haut)
        ctx.line_to(x + w, sol)
        ctx.close_path()
        remplir_contour(ctx, couleur, lw=LW * 0.8)
        # cheminées
        for _ in range(rnd.randint(1, 3)):
            cx = x + rnd.uniform(25, w - 45)
            ctx.rectangle(cx, haut - 46 - 34, 22, 36)
            remplir_contour(ctx, couleur, lw=LW * 0.6)
        if fenetres:
            nl = int((h - 30) // 52)
            nc = int((w - 30) // 40)
            for i in range(nl):
                for j in range(nc):
                    if rnd.random() < 0.38:
                        a = 0.75 + 0.25 * math.sin(t * 0.7 + i * 3 + j)
                        ctx.rectangle(x + 22 + j * 40, haut + 18 + i * 52, 18, 28)
                        src(ctx, hx("#FFC861", a))
                        ctx.fill()
        x += w + rnd.uniform(-4, 6)

def vignette(ctx, force=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.02, 0.01, 0.05, force)
    ctx.set_source(g)
    ctx.paint()

class Grain:
    """Grain numérique léger (≈3 %) : quelques tuiles de bruit pré-calculées, choisies par image."""
    def __init__(self, n=6, taille=512, graine=7):
        rng = np.random.default_rng(graine)
        self.tuiles = []
        for _ in range(n):
            v = rng.integers(0, 255, (taille, taille), dtype=np.uint8)
            a = np.full((taille, taille), 9, np.uint8)
            arr = np.zeros((taille, taille, 4), np.uint8)
            # ARGB32 prémultiplié (ordre mémoire BGRA)
            pm = (v.astype(np.uint16) * a // 255).astype(np.uint8)
            arr[..., 0] = pm; arr[..., 1] = pm; arr[..., 2] = pm; arr[..., 3] = a
            s = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, taille, taille)
            self.tuiles.append((s, arr))
    def appliquer(self, ctx, image):
        s, _ = self.tuiles[image % len(self.tuiles)]
        p = cairo.SurfacePattern(s)
        p.set_extend(cairo.EXTEND_REPEAT)
        ctx.save()
        ctx.translate((image * 137) % 512, (image * 251) % 512)
        ctx.set_source(p)
        ctx.restore()
        ctx.paint()

# ---------- Cartouches et habillage ----------
def cartouche_lieu(ctx, t, t0, lignes, x=90, y=930):
    """Carton lieu/date : boîte blanche cerclée d'encre, entrée latérale qui snappe."""
    k = snap(t, t0, 0.28)
    if k <= 0:
        return
    taille = 64
    larg = max(mesure(ctx, l, taille).width for l in lignes) + 70
    haut = 86 * len(lignes) + 10
    ctx.save()
    ctx.translate(x - (1 - k) * (larg + 140), y - haut)
    ctx.rotate(-0.025)
    rect_arrondi(ctx, 8, 10, larg, haut, 10)
    src(ctx, ENCRE)
    ctx.fill()
    rect_arrondi(ctx, 0, 0, larg, haut, 10)
    remplir_contour(ctx, BLANC)
    for i, l in enumerate(lignes):
        texte(ctx, l, 35, 74 + i * 86, taille, couleur=ENCRE, contour=None)
    ctx.restore()

def tampon(ctx, t, t0, mot, x, y, taille=110, angle=-0.14, couleur=ROUGE_TAMPON):
    """Tampon encreur : arrive trop gros, s'écrase avec rebond, laisse une encre irrégulière."""
    if t < t0:
        return
    u = (t - t0) / 0.16
    echelle = 1.0 + 1.4 * (1 - ease_out_cubic(u)) if u < 1 else 1.0 + 0.06 * ressort(t, t0 + 0.16, 5, 9)
    alpha = clamp(u * 3)
    e = mesure(ctx, mot, taille)
    w, h = e.width + 70, taille * 1.25
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(echelle, echelle)
    c = (couleur[0], couleur[1], couleur[2], 0.92 * alpha)
    rect_arrondi(ctx, -w / 2, -h / 2, w, h, 14)
    ctx.set_line_width(10)
    src(ctx, c)
    ctx.stroke()
    rect_arrondi(ctx, -w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 8)
    ctx.set_line_width(4)
    ctx.stroke()
    texte(ctx, mot, 0, taille * 0.38, taille, couleur=c, contour=None, ancre="c")
    ctx.restore()

def titre_marqueur(ctx, s, x, y, taille=70, couleur=BLANC, t=1.0, t0=0.0, ancre="c", inclinaison=-0.03):
    k = snap(t, t0, 0.25)
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    texte(ctx, s, 0, 0, taille, police="Permanent Marker", couleur=couleur, contour=ENCRE, lw=10, ancre=ancre, inclinaison=inclinaison)
    ctx.restore()

# ---------- Personnages (originaux) ----------
def tete_lustig(ctx, s, expr="sourire", clin=0.0, sourcil=0.0, regard=0.0, reflet=-1.0):
    """Tête de Victor : ovale allongé, raie nette gominée, fine moustache, monocle à chaîne, petite cicatrice."""
    # cou
    ctx.rectangle(-28 * s, 70 * s, 56 * s, 60 * s)
    remplir_contour(ctx, PEAU_OMBRE)
    # oreille
    ellipse(ctx, -92 * s, 10 * s, 20 * s, 30 * s)
    remplir_contour(ctx, PEAU)
    # visage
    ellipse(ctx, 0, 0, 100 * s, 125 * s)
    remplir_contour(ctx, PEAU)
    # ombre de joue (aplat)
    ctx.save()
    ellipse(ctx, 0, 0, 100 * s, 125 * s)
    ctx.clip()
    ellipse(ctx, -70 * s, 30 * s, 60 * s, 110 * s)
    src(ctx, hx("#D9A47F", 0.55))
    ctx.fill()
    ctx.restore()
    # cheveux : casque gominé avec raie à gauche
    ctx.new_path()
    ctx.move_to(-104 * s, 10 * s)
    ctx.curve_to(-118 * s, -110 * s, -20 * s, -150 * s, 40 * s, -138 * s)
    ctx.curve_to(100 * s, -128 * s, 118 * s, -70 * s, 104 * s, -20 * s)
    ctx.curve_to(80 * s, -70 * s, 20 * s, -78 * s, -38 * s, -92 * s)   # raie
    ctx.curve_to(-70 * s, -60 * s, -86 * s, -30 * s, -104 * s, 10 * s)
    ctx.close_path()
    remplir_contour(ctx, hx("#14121E"))
    ctx.new_path()
    ctx.move_to(-20 * s, -122 * s)
    ctx.curve_to(20 * s, -132 * s, 60 * s, -124 * s, 84 * s, -98 * s)
    ctx.set_line_width(9 * s)
    src(ctx, hx("#4E5A8C"))   # reflet bleuté de la brillantine
    ctx.stroke()
    # sourcils
    for sx, lev in ((-40, sourcil), (42, -sourcil * 0.4)):
        ctx.new_path()
        ctx.move_to((sx - 26) * s, (-38 - lev * 14) * s)
        ctx.line_to((sx + 26) * s, (-46 - lev * 14 + (8 if sx < 0 else -2)) * s)
        ctx.set_line_width(11 * s)
        src(ctx, ENCRE)
        ctx.stroke()
    # yeux mi-clos (paupière lourde = assurance)
    for sx in (-40, 42):
        ex = (sx + regard * 8) * s
        ellipse(ctx, sx * s, -12 * s, 17 * s, 13 * s * max(0.1, 1 - clin))
        remplir_contour(ctx, BLANC, lw=5 * s)
        if clin < 0.8:
            ctx.arc(ex, -10 * s, 7.5 * s, 0, 2 * math.pi)
            src(ctx, ENCRE)
            ctx.fill()
        ctx.new_path()
        ctx.move_to((sx - 19) * s, -16 * s)
        ctx.line_to((sx + 19) * s, -18 * s)
        ctx.set_line_width(7 * s)
        ctx.stroke()
    # monocle (œil droit du personnage = à l'écran à droite)
    ctx.arc(42 * s, -12 * s, 30 * s, 0, 2 * math.pi)
    src(ctx, hx("#BFE3FF", 0.25))
    ctx.fill_preserve()
    ctx.set_line_width(6 * s)
    src(ctx, OR)
    ctx.stroke()
    ctx.new_path()
    ctx.move_to(70 * s, 2 * s)
    ctx.curve_to(95 * s, 60 * s, 70 * s, 120 * s, 40 * s, 160 * s)
    ctx.set_line_width(3.5 * s)
    ctx.stroke()
    if reflet >= 0:
        ctx.save()
        ctx.arc(42 * s, -12 * s, 28 * s, 0, 2 * math.pi)
        ctx.clip()
        bx = (-60 + 120 * reflet) * s
        ctx.move_to(42 * s + bx - 10 * s, -60 * s)
        ctx.line_to(42 * s + bx + 8 * s, -60 * s)
        ctx.line_to(42 * s + bx - 12 * s, 40 * s)
        ctx.line_to(42 * s + bx - 30 * s, 40 * s)
        ctx.close_path()
        src(ctx, hx("#FFFFFF", 0.9))
        ctx.fill()
        ctx.restore()
    # nez
    ctx.new_path()
    ctx.move_to(4 * s, -6 * s)
    ctx.curve_to(-6 * s, 26 * s, -2 * s, 34 * s, 14 * s, 34 * s)
    ctx.set_line_width(5.5 * s)
    src(ctx, ENCRE)
    ctx.stroke()
    # cicatrice sous l'œil gauche
    ctx.new_path()
    ctx.move_to(-58 * s, 16 * s)
    ctx.line_to(-34 * s, 24 * s)
    for k in range(3):
        ctx.move_to((-54 + k * 9) * s, 12 * s)
        ctx.line_to((-50 + k * 9) * s, 26 * s)
    ctx.set_line_width(3 * s)
    src(ctx, hx("#B5715A"))
    ctx.stroke()
    # fine moustache
    ctx.new_path()
    ctx.move_to(-34 * s, 52 * s)
    ctx.curve_to(-10 * s, 40 * s, 10 * s, 40 * s, 38 * s, 50 * s)
    ctx.set_line_width(8 * s)
    src(ctx, hx("#14121E"))
    ctx.stroke()
    # bouche
    ctx.new_path()
    if expr == "sourire":
        ctx.move_to(-20 * s, 68 * s)
        ctx.curve_to(0, 76 * s, 22 * s, 72 * s, 34 * s, 60 * s)
    elif expr == "chut":
        ellipse(ctx, 6 * s, 70 * s, 10 * s, 7 * s)
    else:
        ctx.move_to(-16 * s, 70 * s)
        ctx.line_to(20 * s, 70 * s)
    ctx.set_line_width(6 * s)
    src(ctx, ENCRE)
    ctx.stroke()

def buste_lustig(ctx, s, t, insigne=None, bras="repos", k_bras=0.0, eclairage=True):
    """Buste de Victor (costume aubergine à fines rayures, col cassé, nœud papillon vert sombre, œillet rouge)."""
    # épaules / veste
    ctx.new_path()
    ctx.move_to(-230 * s, 520 * s)
    ctx.curve_to(-230 * s, 300 * s, -200 * s, 190 * s, -60 * s, 160 * s)
    ctx.line_to(60 * s, 160 * s)
    ctx.curve_to(200 * s, 190 * s, 230 * s, 300 * s, 230 * s, 520 * s)
    ctx.close_path()
    remplir_contour(ctx, COSTUME_L)
    ctx.save()
    ctx.new_path()
    ctx.move_to(-230 * s, 520 * s)
    ctx.curve_to(-230 * s, 300 * s, -200 * s, 190 * s, -60 * s, 160 * s)
    ctx.line_to(60 * s, 160 * s)
    ctx.curve_to(200 * s, 190 * s, 230 * s, 300 * s, 230 * s, 520 * s)
    ctx.close_path()
    ctx.clip()
    ctx.set_line_width(2.2 * s)
    src(ctx, hx("#6C5A8F", 0.7))
    for i in range(-9, 10):
        ctx.move_to(i * 26 * s, 150 * s)
        ctx.line_to(i * 26 * s + 10 * s, 530 * s)
    ctx.stroke()
    if eclairage:  # liseré de lumière froide (lune) sur l'épaule droite
        ctx.new_path()
        ctx.move_to(60 * s, 160 * s)
        ctx.curve_to(200 * s, 190 * s, 230 * s, 300 * s, 230 * s, 520 * s)
        ctx.set_line_width(26 * s)
        src(ctx, hx("#7FA6FF", 0.35))
        ctx.stroke()
    ctx.restore()
    # chemise + col
    ctx.new_path()
    ctx.move_to(-60 * s, 160 * s)
    ctx.line_to(0, 330 * s)
    ctx.line_to(60 * s, 160 * s)
    ctx.close_path()
    remplir_contour(ctx, CREME)
    # revers
    for sg in (-1, 1):
        ctx.new_path()
        ctx.move_to(sg * 60 * s, 160 * s)
        ctx.line_to(sg * 4 * s, 340 * s)
        ctx.line_to(sg * 70 * s, 260 * s)
        ctx.line_to(sg * 100 * s, 200 * s)
        ctx.close_path()
        remplir_contour(ctx, COSTUME_L_C)
    # nœud papillon
    ctx.new_path()
    ctx.move_to(0, 182 * s)
    ctx.line_to(-46 * s, 160 * s)
    ctx.line_to(-46 * s, 206 * s)
    ctx.close_path()
    ctx.move_to(0, 182 * s)
    ctx.line_to(46 * s, 160 * s)
    ctx.line_to(46 * s, 206 * s)
    ctx.close_path()
    remplir_contour(ctx, hx("#1F6E5C"))
    ctx.arc(0, 182 * s, 11 * s, 0, 2 * math.pi)
    remplir_contour(ctx, hx("#1F6E5C"))
    # œillet rouge à la boutonnière
    for a in range(6):
        ang = a * math.pi / 3
        ctx.arc(-120 * s + 14 * s * math.cos(ang), 250 * s + 14 * s * math.sin(ang), 13 * s, 0, 2 * math.pi)
        remplir_contour(ctx, VELOURS, lw=4 * s)
    # insigne
    if insigne:
        insigne(ctx, s)

def lustig_pied(ctx, x, sol, s, t, bras="repos", k=0.0):
    """Victor en pied (plan large) : grand, mince, tête ovale."""
    ctx.save()
    ctx.translate(x, sol)
    # jambes
    for dx in (-34, 34):
        membre(ctx, [(dx * s, -420 * s), (dx * s, -40 * s)], 46 * s, hx("#2B2140"))
        ellipse(ctx, (dx + 14) * s, -22 * s, 38 * s, 18 * s)
        remplir_contour(ctx, hx("#0E0C14"))
    # corps
    ctx.new_path()
    ctx.move_to(-95 * s, -760 * s)
    ctx.curve_to(-120 * s, -600 * s, -105 * s, -470 * s, -80 * s, -390 * s)
    ctx.line_to(80 * s, -390 * s)
    ctx.curve_to(105 * s, -470 * s, 120 * s, -600 * s, 95 * s, -760 * s)
    ctx.close_path()
    remplir_contour(ctx, COSTUME_L)
    ctx.new_path()
    ctx.move_to(-34 * s, -760 * s)
    ctx.line_to(0, -620 * s)
    ctx.line_to(34 * s, -760 * s)
    ctx.close_path()
    remplir_contour(ctx, CREME)
    ctx.arc(-58 * s, -690 * s, 11 * s, 0, 2 * math.pi)
    remplir_contour(ctx, VELOURS, lw=4 * s)
    # bras : gauche le long du corps, droit lève la main (geste de présentation)
    membre(ctx, [(-92 * s, -740 * s), (-128 * s, -600 * s), (-112 * s, -470 * s)], 40 * s, COSTUME_L)
    ctx.arc(-112 * s, -462 * s, 22 * s, 0, 2 * math.pi)
    remplir_contour(ctx, PEAU)
    lev = ease_out_back(k)
    mx, my = 92 + 120 * lev, -740 + 10 - 170 * lev
    membre(ctx, [(92 * s, -740 * s), ((110 + 60 * lev) * s, (-640 - 60 * lev) * s), (mx * s, my * s)], 40 * s, COSTUME_L)
    ctx.arc(mx * s, my * s, 22 * s, 0, 2 * math.pi)
    remplir_contour(ctx, PEAU)
    # tête
    ctx.translate(0, -880 * s)
    tete_lustig(ctx, 1.3 * s, expr="sourire", sourcil=0.3)
    ctx.restore()

FERRAILLEURS = [
    # (veste, casquette/chapeau, moustache, lunettes, chauve)
    dict(veste=hx("#6B4A2B"), chapeau="casquette", coul_chapeau=hx("#3D3A33"), moust="guidon", lunettes=False, ventre=1.15),
    dict(veste=hx("#4C5B3A"), chapeau="melon",     coul_chapeau=hx("#1E1B19"), moust="brosse", lunettes=True,  ventre=0.95),   # le futur acheteur, nerveux
    dict(veste=hx("#7A3B2E"), chapeau="aucun",     coul_chapeau=None,          moust="morse",  lunettes=False, ventre=1.25),
    dict(veste=hx("#3E4A63"), chapeau="casquette", coul_chapeau=hx("#5A4632"), moust="aucune", lunettes=False, ventre=1.0),
    dict(veste=hx("#5E5145"), chapeau="melon",     coul_chapeau=hx("#2B2522"), moust="guidon", lunettes=False, ventre=1.1),
]

def ferrailleur(ctx, x, sol, s, v, regard=1.0, reaction=0.0, t=0.0):
    """Ferrailleur assis (original) : corps rond, petites jambes, grosse tête ronde."""
    d = FERRAILLEURS[v]
    ctx.save()
    ctx.translate(x, sol)
    # chaise
    ctx.rectangle(-70 * s, -230 * s, 140 * s, 26 * s)
    remplir_contour(ctx, hx("#6E1A28"))
    for dx in (-60, 50):
        ctx.rectangle(dx * s, -205 * s, 12 * s, 205 * s)
        remplir_contour(ctx, OR, lw=4 * s)
    ctx.rectangle(-76 * s, -420 * s, 20 * s, 200 * s)
    remplir_contour(ctx, OR, lw=4 * s)
    # jambes
    for dx in (-24, 26):
        membre(ctx, [(dx * s, -230 * s), ((dx + 40) * s, -210 * s), ((dx + 40) * s, -30 * s)], 34 * s, hx("#2A2622"))
        ellipse(ctx, (dx + 54) * s, -18 * s, 30 * s, 15 * s)
        remplir_contour(ctx, hx("#0E0C14"))
    # ventre
    ellipse(ctx, 6 * s, -330 * s, 95 * s * d["ventre"], 120 * s)
    remplir_contour(ctx, d["veste"])
    ctx.save()
    ellipse(ctx, 6 * s, -330 * s, 95 * s * d["ventre"], 120 * s)
    ctx.clip()
    ellipse(ctx, 60 * s, -330 * s, 70 * s, 140 * s)
    src(ctx, hx("#7FA6FF", 0.18))   # lumière de lune de côté
    ctx.fill()
    ctx.restore()
    for i in range(3):
        ctx.arc(20 * s, (-390 + i * 50) * s, 6 * s, 0, 2 * math.pi)
        src(ctx, ENCRE)
        ctx.fill()
    # mains sur les genoux
    for dx in (-30, 40):
        ctx.arc((dx + 30) * s, -232 * s, 20 * s, 0, 2 * math.pi)
        remplir_contour(ctx, PEAU)
    # tête (saute légèrement à la réaction)
    hy = -500 - 30 * reaction
    ctx.translate(10 * s, hy * s)
    ctx.arc(0, 0, 82 * s, 0, 2 * math.pi)
    remplir_contour(ctx, PEAU)
    ctx.arc(-80 * s, 6 * s, 18 * s, 0, 2 * math.pi)
    remplir_contour(ctx, PEAU)
    # yeux (ronds, s'agrandissent à la réaction)
    rx = 12 + 7 * reaction
    for ex in (14, 50):
        ellipse(ctx, (ex + 6 * regard) * s, -10 * s, rx * s, (rx + 3) * s)
        remplir_contour(ctx, BLANC, lw=4.5 * s)
        ctx.arc((ex + 6 * regard + 4 * regard) * s, -8 * s, 6 * s, 0, 2 * math.pi)
        src(ctx, ENCRE)
        ctx.fill()
    if d["lunettes"]:
        for ex in (14, 50):
            ctx.arc((ex + 6 * regard) * s, -10 * s, 20 * s, 0, 2 * math.pi)
            ctx.set_line_width(4 * s)
            src(ctx, ENCRE)
            ctx.stroke()
    # nez
    ellipse(ctx, 44 * s, 18 * s, 16 * s, 13 * s)
    remplir_contour(ctx, hx("#E8A88A"), lw=4.5 * s)
    # moustaches
    ctx.new_path()
    if d["moust"] == "guidon":
        ctx.move_to(4 * s, 36 * s)
        ctx.curve_to(24 * s, 28 * s, 60 * s, 28 * s, 84 * s, 36 * s)
        ctx.curve_to(96 * s, 24 * s, 96 * s, 14 * s, 90 * s, 10 * s)
        ctx.set_line_width(11 * s)
    elif d["moust"] == "morse":
        ellipse(ctx, 44 * s, 42 * s, 42 * s, 16 * s)
        src(ctx, hx("#CFC7BC"))
        ctx.fill_preserve()
        ctx.set_line_width(4.5 * s)
    elif d["moust"] == "brosse":
        ctx.rectangle(28 * s, 32 * s, 34 * s, 12 * s)
        ctx.set_line_width(4 * s)
        src(ctx, hx("#2B2522"))
        ctx.fill_preserve()
    src(ctx, ENCRE)
    ctx.stroke()
    # bouche (s'ouvre en « o » à la réaction)
    if reaction > 0.3:
        ellipse(ctx, 44 * s, 60 * s, 8 * s, 11 * s * reaction)
        remplir_contour(ctx, hx("#5A1A22"), lw=4 * s)
    # couvre-chef
    if d["chapeau"] == "casquette":
        ctx.new_path()
        ctx.move_to(-80 * s, -32 * s)
        ctx.curve_to(-84 * s, -100 * s, 60 * s, -112 * s, 80 * s, -40 * s)
        ctx.line_to(118 * s, -30 * s)
        ctx.line_to(80 * s, -22 * s)
        ctx.close_path()
        remplir_contour(ctx, d["coul_chapeau"])
    elif d["chapeau"] == "melon":
        ctx.arc(0, -40 * s, 66 * s, math.pi, 2 * math.pi)
        ctx.close_path()
        remplir_contour(ctx, d["coul_chapeau"])
        ellipse(ctx, 0, -40 * s, 96 * s, 14 * s)
        remplir_contour(ctx, d["coul_chapeau"])
    else:
        ctx.arc(0, -10 * s, 82 * s, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(5 * s)
        src(ctx, hx("#FFFFFF", 0.35))  # reflet sur le crâne
        ctx.stroke()
    ctx.restore()

def salon(ctx, t, decal=0.0):
    """Salon de l'hôtel, la nuit : boiseries bleu nuit, rideaux de velours, lustre, fenêtre sur la tour."""
    src(ctx, MUR_SALON)
    ctx.paint()
    # panneaux de boiserie
    for i in range(-1, 9):
        x = i * 260 + decal * 0.5
        rect_arrondi(ctx, x + 30, 120, 200, 520, 8)
        ctx.set_line_width(5)
        src(ctx, MUR_SALON_C)
        ctx.stroke()
    # fenêtre haute avec la tour au loin
    fx, fy, fw, fh = 1180 + decal * 0.6, 90, 380, 560
    ctx.save()
    rect_arrondi(ctx, fx, fy, fw, fh, 180)
    ctx.clip()
    g = cairo.LinearGradient(0, fy, 0, fy + fh)
    g.add_color_stop_rgba(0, *NUIT_HAUT)
    g.add_color_stop_rgba(1, *NUIT_BAS)
    ctx.set_source(g)
    ctx.paint()
    tour(ctx, fx + fw * 0.55, fy + fh + 10, 470, t=t, lumieres=0.8)
    immeubles(ctx, fy + fh + 10, 11, hx("#141A33"), decal=fx - 200, hauteur=(60, 120), t=t)
    ctx.restore()
    rect_arrondi(ctx, fx, fy, fw, fh, 180)
    ctx.set_line_width(14)
    src(ctx, OR)
    ctx.stroke()
    ctx.move_to(fx + fw / 2, fy)
    ctx.line_to(fx + fw / 2, fy + fh)
    ctx.move_to(fx, fy + fh * 0.45)
    ctx.line_to(fx + fw, fy + fh * 0.45)
    ctx.set_line_width(8)
    ctx.stroke()
    # rideaux
    for sg in (-1, 1):
        bx = fx + (fw / 2) + sg * (fw / 2 + 40)
        ctx.new_path()
        ctx.move_to(bx - 90, 40)
        ctx.line_to(bx + 90, 40)
        ctx.curve_to(bx + 60 - sg * 30, 400, bx + 110, 600, bx + 80, 700)
        ctx.line_to(bx - 80, 700)
        ctx.curve_to(bx - 110, 600, bx - 60 - sg * 30, 400, bx - 90, 40)
        ctx.close_path()
        remplir_contour(ctx, VELOURS)
        ctx.set_line_width(5)
        src(ctx, hx("#5E1220"))
        for k in (-40, 0, 40):
            ctx.move_to(bx + k, 60)
            ctx.line_to(bx + k * 1.3, 690)
        ctx.stroke()
    # plinthe et parquet
    ctx.rectangle(0, 640, W, H - 640)
    src(ctx, PARQUET)
    ctx.fill()
    for i in range(0, 30):
        x0 = i * 110 - 400 + decal
        ctx.move_to(x0, 640)
        ctx.line_to(x0 - 300, H)
    ctx.set_line_width(4)
    src(ctx, PARQUET_C)
    ctx.stroke()
    ctx.rectangle(-10, 624, W + 20, 26)
    remplir_contour(ctx, hx("#173040"))
    # lustre (halo chaud)
    lx, ly = 560 + decal * 0.4, 70
    halo = cairo.RadialGradient(lx, ly + 60, 10, lx, ly + 60, 520)
    halo.add_color_stop_rgba(0, *hx("#FFC861", 0.45))
    halo.add_color_stop_rgba(1, *hx("#FFC861", 0.0))
    ctx.set_source(halo)
    ctx.paint()
    ctx.move_to(lx, -10)
    ctx.line_to(lx, ly)
    ctx.set_line_width(5)
    src(ctx, ENCRE)
    ctx.stroke()
    ellipse(ctx, lx, ly + 40, 120, 36)
    remplir_contour(ctx, OR)
    for k in range(-3, 4):
        a = 0.8 + 0.2 * math.sin(t * 9 + k)
        ctx.arc(lx + k * 34, ly + 12 - abs(k) * 4, 9, 0, 2 * math.pi)
        src(ctx, hx("#FFF1C2", a))
        ctx.fill()
