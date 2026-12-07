"""Rendu image par image (30 i/s), un fichier vidéo par plan, puis assemblage.
Usage : python3 tools/rendu.py [plan ...]        (sans argument : tous les plans)
        python3 tools/rendu.py --apercu t1 t2 ...  (images fixes PNG pour contrôle)"""
import os, sys, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import cairo
from dessin import W, H, Grain, vignette
from chronologie import PLANS, IPS
from plans import FONCTIONS

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_PLANS = os.path.join(RACINE, "render", "shots")
GRAIN = None

def image(pid, n):
    global GRAIN
    if GRAIN is None:
        GRAIN = Grain()
    t = n / IPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    FONCTIONS[pid](ctx, t)
    vignette(ctx)
    GRAIN.appliquer(ctx, n)
    surf.flush()
    return surf

def rendre_plan(plan):
    pid, t0, t1, _ = plan
    n0, n1 = round(t0 * IPS), round(t1 * IPS)
    sortie = os.path.join(DOSSIER_PLANS, f"{pid}.mov")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(IPS),
           "-i", "-", "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", sortie]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(bytes(image(pid, n).get_data()))
    p.stdin.close()
    p.wait()
    return pid, n1 - n0, sortie

if __name__ == "__main__":
    os.makedirs(DOSSIER_PLANS, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "--apercu":
        from chronologie import plan_de
        os.makedirs(os.path.join(RACINE, "render", "apercus"), exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); pid = plan_de(t)[0]
            f = os.path.join(RACINE, "render", "apercus", f"t{t:05.2f}_{pid}.png")
            image(pid, round(t * IPS)).write_to_png(f)
            print(f)
        sys.exit()
    choix = [p for p in PLANS if len(sys.argv) == 1 or p[0] in sys.argv[1:]]
    with Pool(min(4, len(choix))) as pool:
        for pid, n, f in pool.imap_unordered(rendre_plan, choix):
            print(f"{pid}: {n} images -> {f}", flush=True)
