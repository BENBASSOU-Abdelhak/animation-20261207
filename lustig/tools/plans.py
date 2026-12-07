"""Les plans de l'échantillon. Chaque fonction dessine une image au temps absolu t (secondes)."""
import math
import cairo
from dessin import *
from chronologie import PLANS

def camera(ctx, zoom, cx=W / 2, cy=H / 2, dx=0.0, dy=0.0):
    ctx.translate(W / 2 + dx, H / 2 + dy)
    ctx.scale(zoom, zoom)
    ctx.translate(-cx, -cy)

def debut(pid):
    return next(p[1] for p in PLANS if p[0] == pid)

def tremblement(t, t0, force=14):
    """Secousse courte à l'impact d'un tampon."""
    if t < t0 or t > t0 + 0.25:
        return 0.0, 0.0
    a = force * (1 - (t - t0) / 0.25)
    return a * math.sin(t * 190), a * math.cos(t * 150)

# ------------------------------------------------------------------ P1
def P1_paris_nuit(ctx, t):
    tl = t - debut("P1_paris_nuit")
    # poussée caméra qui snappe à l'ouverture, puis lente dérive
    z = 1.18 - 0.12 * snap(t, 0.0, 0.5, 1.4) + 0.02 * tl
    ctx.save()
    camera(ctx, z, cy=H / 2 + 40)
    ciel_nuit(ctx, derive=tl * 10)
    lune(ctx, 1500, 210, 70)
    nuage(ctx, 200 + tl * 18, 260, 1.2)
    nuage(ctx, 1150 - tl * 12, 160, 0.9, hx("#26335C"))
    tour(ctx, 980, 900, 760, t=t)
    immeubles(ctx, 960, 21, hx("#151B36"), decal=-tl * 14, hauteur=(150, 260), t=t)
    immeubles(ctx, 1110, 5, hx("#0D1024"), decal=-tl * 40, hauteur=(170, 300), t=t)
    ctx.restore()
    cartouche_lieu(ctx, t, 1.05, ["PARIS • 1925"])

# ------------------------------------------------------------------ P2
ARRIVEES = [5.30, 5.45, 5.60, 5.75, 5.90]

def P2_salon(ctx, t):
    tl = t - debut("P2_salon")
    z = 1.0 + 0.03 * tl
    ctx.save()
    camera(ctx, z, dx=-20 * tl)
    salon(ctx, t)
    # Victor debout à droite, près d'un chevalet couvert d'un drap
    ctx.rectangle(1540, 330, 250, 310)
    remplir_contour(ctx, CREME)
    ctx.move_to(1560, 640); ctx.line_to(1520, 1000)
    ctx.move_to(1770, 640); ctx.line_to(1810, 1000)
    ctx.set_line_width(14); src(ctx, OR); ctx.stroke()
    lustig_pied(ctx, 1360, 1010, 0.82, t, k=snap(t, 3.9, 0.3))
    # les ferrailleurs apparaissent un par un (pop + rebond)
    for i, ta in enumerate(ARRIVEES):
        k = snap(t, ta, 0.24, 2.6)
        if k <= 0:
            continue
        x = 215 + i * 212
        ctx.save()
        ctx.translate(x, 1060)
        ctx.scale(1, k)
        ferrailleur(ctx, 0, 0, 0.98, i, regard=1.0, t=t)
        ctx.restore()
    ctx.restore()
    cartouche_lieu(ctx, t, 4.62, ["HÔTEL DE CRILLON"], x=90, y=250)

# ------------------------------------------------------------------ P3
def insigne_fonctionnaire(barre=0.0, t=0.0):
    def dessine(ctx, s):
        # petite carte épinglée au revers : « HAUT FONCTIONNAIRE »
        ctx.save()
        ctx.translate(120 * s, 330 * s)
        ctx.rotate(0.06)
        rect_arrondi(ctx, -105 * s, -38 * s, 210 * s, 76 * s, 8 * s)
        remplir_contour(ctx, CREME, lw=5 * s)
        texte(ctx, "HAUT", 0, -6 * s, 30 * s, police="Oswald", couleur=ENCRE, contour=None, ancre="c")
        texte(ctx, "FONCTIONNAIRE", 0, 26 * s, 27 * s, police="Oswald", couleur=ENCRE, contour=None, ancre="c")
        if barre > 0:
            # griffonnage au feutre, tracé progressivement
            ctx.new_path()
            pts = [(-110, -30), (110, 30), (-100, 20), (105, -35), (-90, 40), (100, -10)]
            n = len(pts) - 1
            prog = barre * n
            ctx.move_to(pts[0][0] * s, pts[0][1] * s)
            for i in range(1, len(pts)):
                f = clamp(prog - (i - 1))
                if f <= 0:
                    break
                x0, y0 = pts[i - 1]; x1, y1 = pts[i]
                ctx.line_to((x0 + (x1 - x0) * f) * s, (y0 + (y1 - y0) * f) * s)
            ctx.set_line_width(14 * s)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            src(ctx, ROUGE_TAMPON)
            ctx.stroke()
        ctx.restore()
    return dessine

def fond_lustig(ctx, t, rouge=0.0):
    src(ctx, MUR_SALON)
    ctx.paint()
    halo = cairo.RadialGradient(1300, 250, 20, 1300, 250, 900)
    halo.add_color_stop_rgba(0, *hx("#FFC861", 0.30))
    halo.add_color_stop_rgba(1, *hx("#FFC861", 0.0))
    ctx.set_source(halo)
    ctx.paint()
    for i in range(-1, 9):
        rect_arrondi(ctx, i * 260 + 30, 80, 200, 760, 8)
        ctx.set_line_width(5); src(ctx, MUR_SALON_C); ctx.stroke()
    ctx.new_path()
    ctx.move_to(-20, -20); ctx.line_to(260, -20)
    ctx.curve_to(220, 400, 300, 800, 240, H + 20); ctx.line_to(-20, H + 20); ctx.close_path()
    remplir_contour(ctx, VELOURS)
    if rouge > 0:
        src(ctx, hx("#3A0A14", 0.85 * rouge))
        ctx.paint()

def P3_secret(ctx, t):
    t0 = debut("P3_secret")
    tl = t - t0
    sx, sy = tremblement(t, 7.70)
    ctx.save()
    camera(ctx, 1.0 + 0.02 * tl, dx=sx, dy=sy)
    fond_lustig(ctx, t)
    # le « fonctionnaire » se penche (snap) et porte un doigt aux lèvres
    pench = snap(t, t0 + 0.15, 0.3)
    ctx.save()
    ctx.translate(900, 560 + 30 * pench)
    ctx.rotate(-0.05 * pench)
    buste_lustig(ctx, 1.25, t, insigne=insigne_fonctionnaire())
    ctx.translate(0, 38)
    tl2 = tient_sur_deux(t)
    tete_lustig(ctx, 1.25, expr="chut" if t > 6.55 else "sourire", sourcil=0.6 * pench,
                regard=-0.6 * pench, clin=1.0 if 7.25 < tl2 + 0 < 7.35 else 0.0)
    ctx.restore()
    # main + index devant la bouche
    k = snap(t, 6.50, 0.25)
    if k > 0:
        hx_, hy_ = 900 + 20, 560 + 30 * pench + 38 + 88 * 1.25 + (1 - k) * 400
        membre(ctx, [(900 - 260, 1150), (900 - 140, 900), (hx_ - 30, hy_ + 40)], 70, COSTUME_L)
        ellipse(ctx, hx_ - 20, hy_ + 46, 42, 48)
        remplir_contour(ctx, PEAU)
        rect_arrondi(ctx, hx_ - 30, hy_ - 70, 22, 100, 11)
        remplir_contour(ctx, PEAU)
    # dossier confidentiel tenu de l'autre main + tampon
    kd = snap(t, 7.05, 0.3)
    if kd > 0:
        ctx.save()
        ctx.translate(1480, 760 + (1 - kd) * 500)
        ctx.rotate(0.08)
        rect_arrondi(ctx, -230, -170, 460, 340, 10)
        remplir_contour(ctx, hx("#E0C58F"))
        ctx.rectangle(-230, -190, 170, 40)
        remplir_contour(ctx, hx("#E0C58F"))
        ctx.restore()
        tampon(ctx, t, 7.70, "SECRET D'ÉTAT", 1480, 760, taille=74, angle=-0.1)
    ctx.restore()

# ------------------------------------------------------------------ P4
def P4_plan_tour(ctx, t):
    t0 = debut("P4_plan_tour")
    tl = t - t0
    sx, sy = tremblement(t, 9.45, 22)
    ctx.save()
    camera(ctx, 1.06 - 0.03 * tl, dx=sx, dy=sy)
    # table en bois vue de dessus, éclairée par une lampe
    src(ctx, hx("#3B2418")); ctx.paint()
    for i in range(0, 14):
        ctx.move_to(0, i * 90 + 20); ctx.curve_to(600, i * 90 + 40, 1300, i * 90, W, i * 90 + 30)
    ctx.set_line_width(4); src(ctx, hx("#4E3022")); ctx.stroke()
    lampe = cairo.RadialGradient(900, 480, 50, 900, 480, 1000)
    lampe.add_color_stop_rgba(0, *hx("#FFC861", 0.35))
    lampe.add_color_stop_rgba(1, *hx("#000000", 0.45))
    ctx.set_source(lampe); ctx.paint()
    # le plan glisse sur la table (snap)
    k = snap(t, t0, 0.35, 1.6)
    ctx.save()
    ctx.translate(900 + (1 - k) * -1400, 540)
    ctx.rotate(-0.06 + (1 - k) * -0.3)
    rect_arrondi(ctx, -520, -420, 1040, 840, 6)
    remplir_contour(ctx, BLEU_PLAN)
    ctx.set_line_width(1.5); src(ctx, hx("#FFFFFF", 0.18))
    for i in range(-10, 11):
        ctx.move_to(i * 50, -420); ctx.line_to(i * 50, 420)
        ctx.move_to(-520, i * 40); ctx.line_to(520, i * 40)
    ctx.stroke()
    tour(ctx, -40, 360, 700, mode="plan")
    texte(ctx, "TOUR — 300 M", 250, -330, 40, police="Oswald", couleur=hx("#EAF2FF"), contour=None)
    texte(ctx, "7 300 T DE FER", 250, -280, 40, police="Oswald", couleur=hx("#EAF2FF"), contour=None)
    ctx.restore()
    tampon(ctx, t, 9.45, "DÉMOLITION", 880, 560, taille=130, angle=-0.18)
    # étiquette « AU PLUS OFFRANT » qui tombe et se balance au bout d'une ficelle
    if t >= 10.35:
        chute = snap(t, 10.35, 0.3, 1.8)
        ang = 0.35 * ressort(t, 10.35 + 0.15, 1.6, 2.2)
        ctx.save()
        ctx.translate(1450, -40)
        ctx.rotate(ang)
        L = 330 * chute
        ctx.move_to(0, 0); ctx.line_to(0, L)
        ctx.set_line_width(5); src(ctx, CREME); ctx.stroke()
        ctx.translate(0, L)
        ctx.new_path()
        ctx.move_to(-190, 40); ctx.line_to(-150, 0); ctx.line_to(150, 0); ctx.line_to(190, 40)
        ctx.line_to(190, 200); ctx.line_to(-190, 200); ctx.close_path()
        remplir_contour(ctx, JAUNE_CARTOUCHE)
        ctx.arc(0, 30, 12, 0, 2 * math.pi); remplir_contour(ctx, hx("#3B2418"), lw=5)
        texte(ctx, "AU PLUS", 0, 110, 58, couleur=ENCRE, contour=None, ancre="c")
        texte(ctx, "OFFRANT", 0, 176, 58, couleur=ENCRE, contour=None, ancre="c")
        ctx.restore()
    ctx.restore()

# ------------------------------------------------------------------ P5
def P5_probleme(ctx, t):
    t0 = debut("P5_probleme")
    fige = t >= 11.80
    tc = min(t, 11.80)          # au gel, le temps s'arrête pour le personnage
    k_rouge = snap(t, 11.80, 0.12, 1.0)
    z = 1.08 + (0.10 * snap(t, 11.80, 0.18, 2.0) if fige else 0.02 * (t - t0))
    ctx.save()
    camera(ctx, z, cx=900, cy=560)
    fond_lustig(ctx, tc, rouge=k_rouge)
    barre = clamp((t - 12.95) / 0.42) if t >= 12.95 else 0.0
    ctx.save()
    ctx.translate(900, 470)
    if fige:   # contour blanc épais « arrêt sur image »
        ctx.save()
        ctx.scale(1.03, 1.03)
        ctx.translate(0, -6)
        ctx.push_group()
        buste_lustig(ctx, 1.25, tc, eclairage=False)
        ctx.translate(0, 38)
        tete_lustig(ctx, 1.25)
        grp = ctx.pop_group()
        src(ctx, BLANC)
        ctx.mask(grp)
        ctx.restore()
    buste_lustig(ctx, 1.25, tc, insigne=insigne_fonctionnaire(barre))
    ctx.translate(0, 38)
    tete_lustig(ctx, 1.25, expr="sourire", sourcil=0.2, regard=0.5)
    ctx.restore()
    ctx.restore()
    if fige:
        titre_marqueur(ctx, "Petit problème…", 560, 170, 92, couleur=JAUNE_CARTOUCHE, t=t, t0=11.82, inclinaison=-0.05)

# ------------------------------------------------------------------ P6
def P6_nom(ctx, t):
    t0 = debut("P6_nom")
    tl = t - t0
    z = 1.0 + 0.05 * tl
    ctx.save()
    camera(ctx, z, cx=W / 2, cy=H / 2)
    fond_lustig(ctx, t)
    ctx.translate(980, 420)
    buste_lustig(ctx, 2.2, t)
    ctx.translate(0, 66)
    reflet = (t - 14.95) / 0.35 if 14.95 <= t <= 15.30 else -1
    tete_lustig(ctx, 2.2, expr="sourire", sourcil=-0.3 + 0.9 * snap(t, 14.45, 0.2), regard=-0.4, reflet=reflet)
    ctx.restore()
    # carton nom (jaune), et sous-titre au feutre
    k = snap(t, 14.42, 0.26)
    if k > 0:
        ctx.save()
        ctx.translate(120 - (1 - k) * 700, 800)
        ctx.rotate(-0.03)
        e = mesure(ctx, "VICTOR LUSTIG", 96)
        rect_arrondi(ctx, 10, 12, e.width + 80, 140, 10); src(ctx, ENCRE); ctx.fill()
        rect_arrondi(ctx, 0, 0, e.width + 80, 140, 10)
        remplir_contour(ctx, JAUNE_CARTOUCHE)
        texte(ctx, "VICTOR LUSTIG", 40, 112, 96, couleur=ENCRE, contour=None)
        ctx.restore()
    titre_marqueur(ctx, "escroc professionnel", 450, 1005, 56, couleur=BLANC, t=t, t0=14.75)

# ------------------------------------------------------------------ P7
def P7_titre(ctx, t):
    t0 = debut("P7_titre")
    tl = t - t0
    sx, sy = tremblement(t, 16.30, 10)
    sx2, sy2 = tremblement(t, 17.30, 16)
    ctx.save()
    z = 1.35 - 0.25 * snap(t, t0, 0.5, 1.3) - 0.03 * tl
    camera(ctx, z, cy=H / 2 + 60, dx=sx + sx2, dy=sy + sy2)
    ciel_nuit(ctx, graine=9, derive=tl * 6)
    lune(ctx, 420, 190, 60)
    nuage(ctx, 1300 - tl * 15, 200, 1.0)
    tour(ctx, 960, 960, 820, t=t)
    # panneau « À VENDRE » accroché au premier étage
    k = snap(t, 15.62, 0.25, 2.6)
    if k > 0:
        ang = 0.12 * ressort(t, 15.62, 1.4, 2.0)
        ctx.save()
        ctx.translate(960, 960 - 0.19 * 820 + 6)
        ctx.rotate(ang)
        ctx.scale(k, k)
        for dx in (-110, 110):
            ctx.move_to(dx * 0.6, 0); ctx.line_to(dx, 60)
        ctx.set_line_width(5); src(ctx, CREME); ctx.stroke()
        rect_arrondi(ctx, -175, 60, 350, 120, 10)
        remplir_contour(ctx, CREME)
        texte(ctx, "À VENDRE", 0, 150, 76, couleur=ENCRE, contour=None, ancre="c")
        tampon(ctx, t, 16.30, "PAS", -120, 70, taille=70, angle=-0.25)
        ctx.restore()
    immeubles(ctx, 1000, 31, hx("#151B36"), decal=-tl * 10, hauteur=(140, 240), t=t)
    immeubles(ctx, 1140, 8, hx("#0D1024"), decal=-tl * 30, hauteur=(170, 280), t=t)
    ctx.restore()
    # titre
    if t >= 17.30:
        src(ctx, hx("#05060F", 0.55 * clamp((t - 17.30) / 0.2)))
        ctx.paint()
        k1 = snap(t, 17.30, 0.25, 2.4)
        k2 = snap(t, 17.45, 0.25, 2.4)
        if k1 > 0:
            ctx.save(); ctx.translate(W / 2, 430); ctx.scale(k1, k1)
            texte(ctx, "L'HOMME QUI A VENDU", 0, 0, 118, couleur=BLANC, lw=14, ancre="c")
            ctx.restore()
        if k2 > 0:
            ctx.save(); ctx.translate(W / 2, 610); ctx.scale(k2, k2)
            texte(ctx, "LA TOUR EIFFEL", 0, 0, 190, couleur=hx("#FFC861"), lw=18, ancre="c")
            ctx.restore()
        titre_marqueur(ctx, "Paris, 1925 — une histoire vraie", W / 2, 740, 54, couleur=CREME, t=t, t0=17.80)

FONCTIONS = {p[0]: globals()[p[0]] for p in PLANS}
