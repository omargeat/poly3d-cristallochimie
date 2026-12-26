"""Les figures scannées du poly de cours, redessinées au trait à partir de la géométrie exacte.
Chaque entrée : (page, cadre en points PDF, fonction de dessin). Les coordonnées sont celles de la page."""
import math, numpy as np
from scene import Scene, figure_page, ajuster, cube, S2, S3, TIRETS, POINTILLE
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch
import matplotlib.pyplot as plt

SANS = dict(family='DejaVu Sans', style='normal')
SERIF_IT = dict(family='STIXGeneral', style='italic')

def fleche(ax, p, q, lw=1.0, style='<->', couleur='black', ms=8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, lw=lw, color=couleur, shrinkA=0, shrinkB=0, zorder=1e6))

# ===================== empilements vus de côté (couches alignées sur la 3D) =====================
def couche_A(): return [(0, 0)] + [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)]
def creux(a0): return [(math.cos(math.radians(a0 + 120 * k)) / S3, math.sin(math.radians(a0 + 120 * k)) / S3) for k in range(3)]

def empilement_cote(seq, centre, ech, lettres_x, taille_lettre=15):
    """Vue de côté (le long de y) d'un empilement compact, sphères de diamètre 1 ; ech en points par diamètre."""
    H = math.sqrt(2 / 3); pos = {'A': couche_A(), 'B': creux(30), 'C': creux(90)}
    n = len(seq); z0 = -(n - 1) * H / 2
    def dessin(ax):
        objs = []
        for i, L in enumerate(seq):
            for x, y in pos[L]: objs.append((y, i, x))
        for y, i, x in sorted(objs, key=lambda o: -o[0]):        # de l'arrière vers l'avant
            c = (centre[0] + x * ech, centre[1] + (z0 + i * H) * ech)
            ax.add_patch(Circle(c, .5 * ech, fc='white', ec='black', lw=1.0))
        for i, L in enumerate(seq):
            ax.text(lettres_x, centre[1] + (z0 + i * H) * ech, L, fontsize=taille_lettre, weight='bold', ha='left', va='center', **SERIF_IT)
    return dessin

# ===================== sphères dures coupées par le cube, vue en perspective =====================
def arcs_coupes(sc, centres, r, L=1.0, n=120):
    """Contours des disques de coupe sur les faces du cube (arcs dans le plan des faces)."""
    for ax_ in range(3):
        for s in (0, L):
            u, v = [k for k in range(3) if k != ax_]
            for c in centres:
                d = abs(c[ax_] - s)
                if d >= r: continue
                rho = math.sqrt(r * r - d * d); pts = []
                for t in np.linspace(0, 2 * math.pi, n):
                    p = np.array(c, float); p[ax_] = s; p[u] += rho * math.cos(t); p[v] += rho * math.sin(t)
                    pts.append(p if (-1e-9 <= p[u] <= L + 1e-9 and -1e-9 <= p[v] <= L + 1e-9) else None)
                # morceaux continus à l'intérieur de la face
                seg = []
                for p in pts + [None]:
                    if p is not None: seg.append(p)
                    elif len(seg) > 1:
                        for a, b in zip(seg[:-1], seg[1:]): sc.trait(a, b, lw=.9)
                        seg = []
                    else: seg = []

def sil_interieure(sc, c, r, n=120):
    """Silhouette d'une sphère entière (vue de face), en cercle projeté."""
    c = np.array(c, float); x, y = sc.x, sc.y
    pts = [c + r * (math.cos(t) * x + math.sin(t) * y) for t in np.linspace(0, 2 * math.pi, n)]
    for a, b in zip(pts[:-1], pts[1:]): sc.trait(a, b, lw=.9, prof=sc.P(c)[1])

def compact_perspective(centres, r, interieur=(), lettres=None):
    sc = Scene((1, -.55, .45))
    cube(sc, lw=1.0)
    arcs_coupes(sc, centres, r)
    for c in interieur: sil_interieure(sc, c, r)
    if lettres:
        for t, (p, d) in lettres.items(): sc.texte(p, t, d, fontsize=10)
    return sc

# ===================== coupes planes (face, plan diagonal) =====================
def coupe(ax, bbox, L, disques, lettres, cotes, diag=True, cadre_lw=1.0, r_lab=None):
    """L : largeur du cadre en unités a (hauteur 1). disques : [(centre, rayon, style)]."""
    x0, y0, x1, y1 = bbox; e = min((x1 - x0 - 34) / L, (y1 - y0 - 34) / 1.0)
    O = np.array([(x0 + x1) / 2 - L * e / 2, (y0 + y1) / 2 - e / 2 + 4]); T = lambda p: O + np.array(p) * e
    clip = Rectangle(T((0, 0)), L * e, e, transform=ax.transData)
    for c, r, st in disques:
        p = Circle(T(c), r * e, fc='white', ec='black', lw=.9, hatch='.....' if st == 'pointille' else None); ax.add_patch(p); p.set_clip_path(clip)
    ax.add_patch(Rectangle(T((0, 0)), L * e, e, fill=False, lw=cadre_lw, ec='black', zorder=10))
    if diag: ax.plot(*zip(T((0, 0)), T((L, 1))), ls=TIRETS, lw=.8, color='black', zorder=11)
    for t, (p, d) in lettres.items(): q = T(p) + np.array(d); ax.text(q[0], q[1], t, fontsize=11, ha='center', va='center', zorder=12, **SERIF_IT)
    for t, (p, rot) in (cotes or {}).items(): q = T(p); ax.text(q[0], q[1], t, fontsize=10, ha='center', va='center', rotation=rot, zorder=12, **SERIF_IT)

def cfc_face(bbox):
    r = S2 / 4; ang = 45
    return lambda ax: coupe(ax, bbox, 1, [(c, r, '') for c in [(0, 0), (1, 0), (0, 1), (1, 1), (.5, .5)]],
        {'A': ((0, 0), (-8, -6)), 'B': ((1, 0), (8, -6)), 'F': ((1, 1), (8, 6)), 'E': ((0, 1), (-8, 6)), 'a': ((.5, 0), (0, -9)), 'a ': ((1, .5), (8, 0))},
        {'$r$': ((.12, .17), ang), '$2r$': ((.45, .55), ang), '$r$ ': ((.86, .93), ang)})

def cc_coupe(bbox):
    r = S3 / 4; L = S2; ang = math.degrees(math.atan2(1, L))
    return lambda ax: coupe(ax, bbox, L, [(c, r, '') for c in [(0, 0), (L, 0), (0, 1), (L, 1), (L / 2, .5)]],
        {'A': ((0, 0), (-8, -6)), 'C': ((L, 0), (8, -6)), 'G': ((L, 1), (8, 6)), 'E': ((0, 1), (-8, 6)),
         r'$a\sqrt{2}$': ((L / 2, 0), (0, -10)), 'a': ((L, .5), (8, 0))},
        {'$r$': ((.2, .2), ang), '$2r$': ((L / 2 - .06, .56), ang), '$r$ ': ((L - .2, .93), ang)})

# ===================== NaCl : face (rayons réels) et modèle compact =====================
def nacl_face(bbox):
    rcl, rna = 181 / 564, 101 / 564
    def d(ax):
        # même échelle et même centre que la 3D de cette figure (carré de côté a = 105 pt centré en (131,7 ; 124))
        e = 105.0; O = np.array([131.7 - e / 2, 124 - e / 2]); T = lambda p: O + np.array(p) * e
        for c in [(0, 0), (1, 0), (0, 1), (1, 1), (.5, .5)]: ax.add_patch(Circle(T(c), rcl * e, fc='white', ec='black', lw=1.0))
        for c in [(.5, 0), (.5, 1), (0, .5), (1, .5)]: ax.add_patch(Circle(T(c), rna * e, fc='white', ec='black', lw=1.0))
        ax.add_patch(Rectangle(T((0, 0)), e, e, fill=False, lw=2.0, ec='black', zorder=10))
        q = T((.5, .5)); ax.text(q[0], q[1], 'Cl⁻', fontsize=11, weight='bold', ha='center', va='center', **SANS)
        q = T((1, .5)); ax.text(q[0], q[1], 'Na⁺', fontsize=8, weight='bold', ha='center', va='center', zorder=11, **SANS)
    return d

def nacl_compact(bbox):
    rcl, rna = 181 / 564, 101 / 564
    sc = Scene(oblique=(.5, 30))
    for p in [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1)]:
        cl = (round(sum(p) * 2) % 2 == 0)
        sc.atome(p, rcl if cl else rna, 'blanc' if cl else 'pointille', lw=.9)
    cube(sc, lw=.8, ls_cache=TIRETS)
    def d(ax):
        e, c = ajuster(sc, bbox, marge=4); sc.dessiner(ax, e, c)
    return d

# ===================== CaF₂ =====================
def caf2_cubes(bbox):
    F = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1)]
    C = [(.25, .25, .25), (.75, .75, .25), (.75, .25, .75), (.25, .75, .75)]
    sc = Scene(oblique=(.5, 32))
    for p in F:
        for q in F:
            if p < q and abs(sum(abs(np.subtract(p, q))) - .5) < 1e-9: sc.trait(p, q, lw=1.6)
    for c in C:
        for f in F:
            if abs(np.linalg.norm(np.subtract(c, f)) - S3 / 4) < 1e-9: sc.trait(c, f, lw=.55)
    for i in range(4):
        for j in range(i + 1, 4): sc.trait(C[i], C[j], lw=1.3, ls=TIRETS, prof=-1e8)
    for p in F: sc.atome(p, .065, 'blanc')
    for c in C: sc.atome(c, .03, 'noir')
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0, y0, x1 - 48, y1)
        e, cc = ajuster(sc, corps, marge=4); sc.dessiner(ax, e, cc)
        ax.add_patch(Circle((x1 - 40, y0 + 46), 3.2, fc='black')); ax.text(x1 - 33, y0 + 46, 'Ca²⁺', fontsize=10, va='center', **SANS)
        ax.add_patch(Circle((x1 - 40, y0 + 30), 6.5, fc='white', ec='black', lw=.9)); ax.text(x1 - 30, y0 + 30, 'F⁻', fontsize=10, va='center', **SANS)
    return d

def caf2_lettres(bbox):
    """Représentation avec le grand cube des Ca²⁺ et le petit cube des F⁻ (lettres A à H)."""
    sc = Scene(oblique=(.55, 30))
    cube(sc, lw=1.0)
    for z in (.5,):                                      # plan à mi-hauteur, en tirets
        q = [(0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z)]
        for i in range(4): sc.trait(q[i], q[(i + 1) % 4], lw=.7, ls=TIRETS, prof=1e7)
    Ca = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) in (0, 2)]
    Fp = [(x, y, z) for x in (.25, .75) for y in (.25, .75) for z in (.25, .75)]
    for p in Fp:
        for q in Fp:
            if p < q and abs(sum(abs(np.subtract(p, q))) - .5) < 1e-9: sc.trait(p, q, lw=.8)
    f0 = (.25, .25, .75); voisins = [c for c in Ca if abs(np.linalg.norm(np.subtract(c, f0)) - S3 / 4) < 1e-9]
    for c in voisins: sc.trait(f0, c, lw=1.6, ls=TIRETS, prof=-1e7)
    for c in Ca: sc.atome(c, .022, 'noir')
    for p in Fp: sc.atome(p, .032, 'blanc')
    L = {'A': ((0, 0, 0), (-9, -5)), 'B': ((.5, .5, 0), (9, 2)), 'a': ((.5, 0, 0), (0, -9)), 'a ': ((1, .5, 0), (8, -6)), 'a  ': ((1, 1, .5), (8, 0)),
         'F': ((.25, .25, .25), (-9, 0)), 'G': ((.75, .25, .25), (3, -9)), 'E': ((.25, .75, .25), (0, -9)), 'H': ((.75, .75, .25), (9, -3)),
         'C': ((0, .5, .5), (-9, -4)), 'D': ((.5, 0, .5), (2, 9))}
    for t, (p, dd) in L.items(): sc.texte(p, t.strip(), dd, fontsize=10)
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0 + 20, y0 + 22, x1, y1)
        e, cc = ajuster(sc, corps, marge=6); sc.dessiner(ax, e, cc)
        mx = (x0 + x1) / 2
        ax.add_patch(Circle((mx - 60, y0 + 10), 3, fc='black')); ax.text(mx - 53, y0 + 10, 'Ca²⁺', fontsize=10, va='center', **SANS)
        ax.add_patch(Circle((mx + 20, y0 + 10), 4, fc='white', ec='black', lw=.9)); ax.text(mx + 27, y0 + 10, 'F⁻', fontsize=10, va='center', **SANS)
    return d

# ===================== CsCl : deux cubes imbriqués =====================
def cscl_cubes(bbox):
    sc = Scene(oblique=(.5, 30))
    cube(sc, lw=1.5)
    cube(sc, o=(.5, .5, .5), lw=1.0, tout='--')
    for p, q in [((0, 0, 0), (1, 1, 1)), ((1, 0, 0), (0, 1, 1)), ((0, 1, 0), (1, 0, 1)), ((1, 1, 0), (0, 0, 1))]: sc.trait(p, q, lw=.6)
    for v in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]:
        sc.atome(v, .075, 'blanc'); sc.atome(np.add(v, .5), .03, 'noir')
    sc.texte((.5, .5, .5), 'a', (-9, -8), fontsize=12); sc.texte((1, 1, 1), 'b', (10, 4), fontsize=12)
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0, y0, x1 - 52, y1)
        e, cc = ajuster(sc, corps, marge=6); sc.dessiner(ax, e, cc)
        ax.add_patch(Circle((x1 - 44, y0 + 44), 3.2, fc='black')); ax.text(x1 - 36, y0 + 44, 'Cs⁺', fontsize=11, va='center', **SANS)
        ax.add_patch(Circle((x1 - 44, y0 + 26), 6, fc='white', ec='black', lw=.9)); ax.text(x1 - 34, y0 + 26, 'Cl⁻', fontsize=11, va='center', **SANS)
    return d

# ===================== NaCl : réseau et octaèdre =====================
def nacl_octaedre(bbox):
    sc = Scene(oblique=(.5, 30))
    G = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1)]
    for p in G:
        for q in G:
            if p < q and abs(sum(abs(np.subtract(p, q))) - .5) < 1e-9: sc.trait(p, q, lw=.9)
    oc = [(.5, .5, 0), (.5, .5, 1), (.5, 0, .5), (.5, 1, .5), (0, .5, .5), (1, .5, .5)]
    for i in range(6):
        for j in range(i + 1, 6):
            if abs(np.linalg.norm(np.subtract(oc[i], oc[j])) - S2 / 2) < 1e-9: sc.trait(oc[i], oc[j], lw=1.3, ls=TIRETS, prof=-1e7)
    for p in G:
        cl = (round(sum(p) * 2) % 2 == 0); sc.atome(p, .055 if cl else .022, 'blanc' if cl else 'noir')
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0, y0 + 20, x1, y1)
        e, cc = ajuster(sc, corps, marge=6); sc.dessiner(ax, e, cc)
        ax.add_patch(Circle((x0 + 22, y0 + 11), 3, fc='black')); ax.text(x0 + 30, y0 + 11, 'Na⁺', fontsize=11, va='center', **SANS)
        ax.add_patch(Circle((x1 - 60, y0 + 11), 6, fc='white', ec='black', lw=.9)); ax.text(x1 - 50, y0 + 11, 'Cl⁻', fontsize=11, va='center', **SANS)
    return d

# ===================== ZnS blende =====================
def zns_blende(bbox):
    sc = Scene(oblique=(.5, 30))
    cube(sc, lw=1.0)
    for a in (.5,):                                      # découpage en 8 petits cubes, en tirets fins
        for (p, q) in [((a, 0, 0), (a, 1, 0)), ((a, 0, 1), (a, 1, 1)), ((a, 0, 0), (a, 0, 1)), ((a, 1, 0), (a, 1, 1)),
                       ((0, a, 0), (1, a, 0)), ((0, a, 1), (1, a, 1)), ((0, a, 0), (0, a, 1)), ((1, a, 0), (1, a, 1)),
                       ((0, 0, a), (1, 0, a)), ((0, 1, a), (1, 1, a)), ((0, 0, a), (0, 1, a)), ((1, 0, a), (1, 1, a)),
                       ((a, a, 0), (a, a, 1)), ((a, 0, a), (a, 1, a)), ((0, a, a), (1, a, a))]:
            sc.trait(p, q, lw=.6, ls=TIRETS, prof=1e7)
    S = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) in (0, 2)]
    Zn = [(.25, .25, .25), (.75, .75, .25), (.75, .25, .75), (.25, .75, .75)]
    for z in Zn:
        for s in S:
            if abs(np.linalg.norm(np.subtract(z, s)) - S3 / 4) < 1e-9: sc.trait(z, s, lw=1.4)
    for s in S: sc.atome(s, .085, 'blanc')
    for z in Zn: sc.atome(z, .04, 'noir')
    sc.texte((.25, 0, 0), 'a/2', (0, -10), fontsize=10, style='normal'); sc.texte((0, 0, .25), 'a/2', (-16, 0), fontsize=10, style='normal')
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0 + 30, y0 + 22, x1 - 4, y1)
        e, cc = ajuster(sc, corps, marge=6); sc.dessiner(ax, e, cc)
        mx = (x0 + x1) / 2
        ax.add_patch(Circle((mx - 55, y0 + 10), 3.5, fc='black')); ax.text(mx - 47, y0 + 10, 'Zn²⁺', fontsize=10, va='center', **SANS)
        ax.add_patch(Circle((mx + 25, y0 + 10), 6, fc='white', ec='black', lw=.9)); ax.text(mx + 35, y0 + 10, 'S²⁻', fontsize=10, va='center', **SANS)
    return d

# ===================== wurtzite (maille à 8 sommets) =====================
def wurtzite(bbox):
    ca = 626 / 382; M = np.array([[1, 0, 0], [.5, S3 / 2, 0], [0, 0, ca]]).T; cart = lambda f: M @ np.asarray(f, float)
    sc = Scene(oblique=(.55, 35))
    F = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a_ in range(8):
        for b_ in range(a_ + 1, 8):
            if sum(abs(np.subtract(F[a_], F[b_]))) == 1:
                cache = (0, 1, 0) in (F[a_], F[b_])          # sommet du fond à gauche, en bas
                sc.trait(cart(F[a_]), cart(F[b_]), lw=1.0, ls=TIRETS if cache else '-', prof=1e8 if cache else None)
    S_ = [cart(f) for f in F] + [cart((1 / 3, 1 / 3, .5))]
    Zn = [cart((i, j, 3 / 8)) for i in (0, 1) for j in (0, 1)] + [cart((1 / 3, 1 / 3, 7 / 8))]
    c0 = cart((1 / 3, 1 / 3, .5))
    for z in [cart((0, 0, 3 / 8)), cart((1, 0, 3 / 8)), cart((0, 1, 3 / 8)), cart((1 / 3, 1 / 3, 7 / 8))]: sc.trait(c0, z, lw=1.0)
    for s_ in S_: sc.atome(s_, .03, 'noir')
    for z in Zn: sc.atome(z, .07, 'blanc')
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0 + 30, y0 + 24, x1, y1)
        e, cc = ajuster(sc, corps, marge=6); sc.dessiner(ax, e, cc)
        c0p = sum(sc.etendue()) / 2; T = lambda p: (sc.P(p)[0] - c0p) * e + np.asarray(cc)
        b0, b1, h0 = T(cart((0, 0, 0))), T(cart((1, 0, 0))), T(cart((0, 0, 1)))
        xg = b0[0] - 16
        fleche(ax, (xg, b0[1]), (xg, h0[1])); ax.text(xg - 4, (b0[1] + h0[1]) / 2, '$c$ = 6,257 Å', rotation=90, ha='right', va='center', fontsize=10)
        yb = b0[1] - 14
        fleche(ax, (b0[0], yb), (b1[0], yb)); ax.text((b0[0] + b1[0]) / 2, yb - 9, '$a$ = 3,823 Å', ha='center', va='center', fontsize=10)
    return d

# ===================== diamant =====================
def diamant(bbox):
    sc = Scene(oblique=(.5, 30))
    cube(sc, lw=.8, tout='--')
    for (p, q) in [((0, 0, 0), (1, 0, 0))]: pass
    C1 = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) in (0, 2)]
    C2 = [(.25, .25, .25), (.75, .75, .25), (.75, .25, .75), (.25, .75, .75)]
    for a in C2:
        for b in C1:
            if abs(np.linalg.norm(np.subtract(a, b)) - S3 / 4) < 1e-9: sc.trait(a, b, lw=2.2)
    for p in C1: sc.atome(p, .055, 'blanc', lw=1.2)
    for p in C2: sc.atome(p, .055, 'pointille', lw=1.2)
    def d(ax):
        e, cc = ajuster(sc, bbox, marge=14); sc.dessiner(ax, e, cc)
    return d

# ===================== graphite (trois feuillets) =====================
def graphite(bbox):
    a = 1.0; d_cc = a / S3; c2 = 340 / 142 * d_cc      # distance entre feuillets = 3,40 Å, liaison C–C = 1,42 Å
    sc = Scene((.12, -1, .42))
    def nid(decal):                                      # bande de nid d'abeille : 2 rangées de 3 hexagones
        centres = [(i * a + (j % 2) * a / 2, j * a * S3 / 2) for j in range(2) for i in range(3)]
        hexas = []
        for cx, cy in centres:
            cx, cy = cx + decal[0], cy + decal[1]
            hexas.append([(cx + d_cc * math.cos(math.radians(60 * k)), cy + d_cc * math.sin(math.radians(60 * k))) for k in range(6)])
        return hexas
    couches = [(0, (0, 0)), (1, (d_cc, 0)), (2, (0, 0))]
    atomes = {}
    for i, dec in couches:
        z = i * c2
        for h in nid(dec):
            pts = [(x, y, z) for x, y in h]
            sc.poly(pts, fc='white', ec='black', lw=.8, hatch='//////', prof=sc.P((sum(p[0] for p in pts) / 6, sum(p[1] for p in pts) / 6, z))[1] + 1e-4)
            for p in pts: atomes[(round(p[0], 4), round(p[1], 4), i)] = p
    for (x, y, i), p in atomes.items():
        sc.atome(p, .06, 'noir')
        if i < 2 and (x, y, i + 1) in atomes: sc.trait(p, atomes[(x, y, i + 1)], lw=.7)
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0, y0 + 20, x1 - 70, y1)
        e, cc = ajuster(sc, corps, marge=4); sc.dessiner(ax, e, cc)
        c0p = sum(sc.etendue()) / 2; T = lambda p: (sc.P(p)[0] - c0p) * e + np.asarray(cc)
        xr = max(T(p)[0] for p in atomes.values()) + 12
        y_a = T((0, 0, c2))[1]; y_b = T((0, 0, 0))[1]
        fleche(ax, (xr, y_b), (xr, y_a)); ax.text(xr + 6, (y_a + y_b) / 2, '340 pm\n(3,40 Å)', rotation=90, ha='left', va='center', fontsize=10, **SANS)
        p1, p2 = T((d_cc, 0, 0)), T((d_cc * .5, -d_cc * S3 / 2, 0))
        yb = min(T(p)[1] for p in atomes.values()) - 10
        fleche(ax, (p2[0], yb), (p1[0] + (p1[0] - p2[0]) * 0, yb)); ax.text((p1[0] + p2[0]) / 2, yb - 9, '1,42 Å', ha='center', va='center', fontsize=10, **SANS)
    return d

# ===================== sites dans le cfc (axes, a_f, légende) =====================
def cfc_sites(bbox, type_):
    sc = Scene(oblique=(.5, 32))                     # écran : X à droite, Y fuyant, Z en haut
    # repère du manuel : x vers l'observateur (= -Y), y à droite (= X), z en haut ; origine = coin (X=0, Y=1, Z=0)
    M = lambda x, y, z: (y, 1 - x, z)
    cube(sc, lw=1.0)
    at = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) in (0, 2)]
    for p in at: sc.atome(p, .05, 'gris', lw=.7)
    if type_ == 'octa':
        for p in [(.5, .5, .5)] + [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) == 1]:
            sc.marque(p, 'carre', 6.5)
        for (p, q) in [((.5, 0, .5), (.5, 1, .5)), ((0, .5, .5), (1, .5, .5)), ((.5, .5, 0), (.5, .5, 1))]: sc.trait(p, q, lw=.6, ls=TIRETS, prof=1e7)
    else:
        cube(sc, o=(.25, .25, .25), L=.5, lw=.8)
        for p in [(x, y, z) for x in (.25, .75) for y in (.25, .75) for z in (.25, .75)]: sc.marque(p, 'triangle', 7)
        sc.texte(M(1, 0, 0), 'A', (-9, -2), fontsize=11)
    O = M(0, 0, 0)
    for e_, t, dd in [(M(1.6, 0, 0), '$x$', (-7, -4)), (M(0, 1.35, 0), '$y$', (7, -3)), (M(0, 0, 1.3), '$z$', (6, 4))]:
        sc.trait(O, e_, lw=.8, prof=-1e8); sc.texte(e_, t, dd, fontsize=11)
    def d(ax):
        x0, y0, x1, y1 = bbox; corps = (x0 + 18, y0 + 36, x1, y1)
        e, cc = ajuster(sc, corps, marge=8); sc.dessiner(ax, e, cc)
        c0p = sum(sc.etendue()) / 2; T = lambda p: (sc.P(p)[0] - c0p) * e + np.asarray(cc)
        for e_ in [M(1.6, 0, 0), M(0, 1.35, 0), M(0, 0, 1.3)]:
            q = T(e_); r = T(O); v = (q - r) / np.linalg.norm(q - r); fleche(ax, q - v * 8, q, style='->', ms=7)
        b0, b1 = T(M(1, 0, 0)), T(M(1, 1, 0)); yb = b0[1] - 10
        fleche(ax, (b0[0], yb), (b1[0], yb), ms=6); ax.text((b0[0] + b1[0]) / 2, yb - 8, r'$a_{\mathrm{f}}$', ha='center', va='center', fontsize=11)
        if type_ == 'tetra':
            s0, s1 = T(M(.75, .25, .25)), T(M(.75, .25, .75)); xs = s0[0] - 14
            fleche(ax, (xs, s0[1]), (xs, s1[1]), ms=5); ax.text(xs - 3, (s0[1] + s1[1]) / 2, r'$a_{\mathrm{s}}$', ha='right', va='center', fontsize=11)
        ax.text((x0 + x1) / 2 + 10, y0 + 12, 'Sites octaédriques' if type_ == 'octa' else 'Sites tétraédriques', ha='center', va='center', fontsize=16, family='STIXGeneral')
        ax.text(x0 + 4, y1 - 10, 'b)', fontsize=12, weight='bold', ha='left', va='center', family='STIXGeneral')
    return d

# ===================== sites interstitiels dans le hc (grande figure, page 4) =====================
def hc_sites(bbox, lettres_x):
    ca = 524 / 321
    hexa = [(math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)]
    Bs = [(math.cos(math.radians(30 + 120 * k)) / S3, math.sin(math.radians(30 + 120 * k)) / S3) for k in range(3)]
    Cs = [(math.cos(math.radians(90 + 120 * k)) / S3, math.sin(math.radians(90 + 120 * k)) / S3) for k in range(3)]
    sc = Scene((.32, -1, .6))
    for z in (0, ca):
        for k in range(6): sc.trait((*hexa[k], z), (*hexa[(k + 1) % 6], z), lw=1.0)
        for k in range(6): sc.trait((0, 0, z), (*hexa[k], z), lw=.6) if k in (0, 2, 4) else None
    for p in hexa: sc.trait((*p, 0), (*p, ca), lw=1.0)
    sc.trait((0, 0, 0), (0, 0, ca), lw=.6)
    for i in range(3): sc.trait((*Bs[i], ca / 2), (*Bs[(i + 1) % 3], ca / 2), lw=.6)
    for p in hexa + [(0, 0)]:
        for z in (0, ca): sc.atome((*p, z), .045, 'noir')
    for p in Bs: sc.atome((*p, ca / 2), .045, 'noir')
    for p in Cs:
        for z in (ca / 4, 3 * ca / 4): sc.marque((*p, z), 'carre', 7.5)
    # octaèdre autour du site C du haut le plus à gauche : 3 atomes A du haut + 3 atomes B (dont 2 hors du prisme)
    cs = min(Cs, key=lambda p: sc.P((*p, 0))[0][0]); top = sorted([(0, 0)] + hexa, key=lambda q: math.dist(q, cs))[:3]
    Bfull = [(b[0] + i * 1.0 + j * (-.5), b[1] + j * S3 / 2) for b in Bs for i in (-1, 0, 1) for j in (-1, 0, 1)]
    bas = sorted(Bfull, key=lambda q: math.dist(q, cs))[:3]
    for p in bas:
        if all(math.dist(p, b) > 1e-6 for b in Bs): sc.atome((*p, ca / 2), .045, 'noir')
    V = [(*q, ca) for q in top] + [(*q, ca / 2) for q in bas]
    faces = []
    from itertools import combinations
    Vn = [np.array(v) for v in V]; cen = np.mean(Vn, 0)
    for i, j, k in combinations(range(6), 3):
        n = np.cross(Vn[j] - Vn[i], Vn[k] - Vn[i])
        if np.linalg.norm(n) < 1e-9: continue
        dd = [n.dot(Vn[m] - Vn[i]) for m in range(6)]
        if all(x <= 1e-9 for x in dd) or all(x >= -1e-9 for x in dd): faces.append((i, j, k, n if n.dot(cen - Vn[i]) < 0 else -n))
    vue = -sc.z
    for i, j, k, n in faces:
        vis = n.dot(vue) > 0
        nn = n / np.linalg.norm(n); lum = .55 + .45 * abs(nn.dot(np.array([.3, -.5, .8]) / np.linalg.norm([.3, -.5, .8])))
        base = np.array([.86, .28, .12]) if vis else np.array([.5, .14, .06])
        sc.poly([V[i], V[j], V[k]], fc=tuple(np.clip(base * lum, 0, 1)), ec='none', alpha=.9, prof=-1e6 + (0 if vis else 1))
    aretes = set()
    for i, j, k, n in faces:
        vis = n.dot(vue) > 0
        for a_, b_ in ((i, j), (j, k), (k, i)):
            key = (min(a_, b_), max(a_, b_)); aretes.add((key, vis) if True else None)
    vis_ar = {}
    for (key, vis) in aretes: vis_ar[key] = vis_ar.get(key, False) or vis
    for (a_, b_), vis in vis_ar.items():
        if np.isclose(np.linalg.norm(Vn[a_] - Vn[b_]), 1.0, atol=.05):
            sc.trait(V[a_], V[b_], lw=1.6, ls='-' if vis else TIRETS, couleur='#f2e03a', prof=-2e6)
    # vecteurs a, a, c (verts) depuis le sommet de devant
    o = max(hexa, key=lambda p: -sc.P((*p, 0))[1])
    def d(ax):
        e, cc = ajuster(sc, (bbox[0], bbox[1], bbox[2], bbox[3]), marge=6); sc.dessiner(ax, e, cc)
        c0p = sum(sc.etendue()) / 2; T = lambda p: (sc.P(p)[0] - c0p) * e + np.asarray(cc)
        k0 = hexa.index(o); va, vb = hexa[(k0 + 1) % 6], hexa[(k0 - 1) % 6]
        for q, t, dd in [((*va, 0), '$a$', (0, 8)), ((*vb, 0), '$a$', (0, -8)), ((*o, ca), '$c$', (8, 0))]:
            p0, p1 = T((*o, 0)), T(q); fleche(ax, p0, p1, style='->', couleur='#33cc33', lw=1.2, ms=7)
            m = (p0 + p1) / 2 + np.array(dd); ax.text(m[0], m[1], t, fontsize=12, ha='center', va='center')
        for z, L in [(0, 'A'), (ca / 2, 'B'), (ca, 'A')]:
            ax.text(lettres_x, T((1, 0, z))[1], L, fontsize=20, ha='left', va='center', **SANS)
    return d

# ===================== sphères dures cfc et cc en perspective =====================
VUE_COIN = (1, -1, .62)            # on regarde l'arête verticale BF ; faces visibles : y = 0, x = 1, z = 1
FACES_VISIBLES = [(1, 0), (0, 1), (2, 1)]
def compact_coin(centres, r, diagonales, lettres, interieur=()):
    sc = Scene(VUE_COIN)
    cube(sc, lw=1.0, tout=None)
    for ax_, s in FACES_VISIBLES:
        u, v = [k for k in range(3) if k != ax_]
        for c in centres:
            d = abs(c[ax_] - s)
            if d >= r: continue
            rho = math.sqrt(r * r - d * d); seg = []
            for t in np.linspace(0, 2 * math.pi, 160):
                p = np.array(c, float); p[ax_] = s; p[u] += rho * math.cos(t); p[v] += rho * math.sin(t)
                if -1e-9 <= p[u] <= 1 + 1e-9 and -1e-9 <= p[v] <= 1 + 1e-9: seg.append(p)
                else:
                    for a_, b_ in zip(seg[:-1], seg[1:]): sc.trait(a_, b_, lw=.9, prof=-1e6)
                    seg = []
            for a_, b_ in zip(seg[:-1], seg[1:]): sc.trait(a_, b_, lw=.9, prof=-1e6)
    for c in interieur: sc.cercle(c, r, lw=.9)
    for p, q in diagonales: sc.trait(p, q, lw=.8, ls=TIRETS, prof=-2e6)
    for t, (p, dd) in lettres.items(): sc.texte(p, t.strip(), dd, fontsize=11)
    return sc

LETTRES_CUBE = {'A': ((0, 0, 0), (-9, -2)), 'B': ((1, 0, 0), (0, -10)), 'C': ((1, 1, 0), (9, 0)), 'E': ((0, 0, 1), (-9, 2)),
                'G': ((1, 1, 1), (9, 2)), 'H': ((0, 1, 1), (0, 9)), '$a$': ((.5, 0, 0), (-6, -9)), '$a$ ': ((1, .5, 0), (6, -9)), '$a$  ': ((1, 1, .5), (9, 0))}
def cfc_compact_persp(bbox):
    r = S2 / 4; C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)] + [p for p in [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1)] if sorted(p).count(.5) == 2]
    L = dict(LETTRES_CUBE); L['F'] = ((1, 0, 1), (7, -8))
    sc = compact_coin(C, r, [((0, 0, 0), (1, 0, 1))], L)
    def d(ax): e, cc = ajuster(sc, bbox, marge=14); sc.dessiner(ax, e, cc)
    return d

def cc_compact_persp(bbox):
    r = S3 / 4; C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    L = dict(LETTRES_CUBE); L['$b$'] = ((0, .5, 1), (-6, 8))
    sc = compact_coin(C, r, [((0, 0, 0), (1, 1, 1)), ((0, 0, 0), (1, 1, 0))], L, interieur=[(.5, .5, .5)])
    def d(ax): e, cc = ajuster(sc, bbox, marge=14); sc.dessiner(ax, e, cc)
    return d

# ===================== sites du cfc, figures a) : octaèdres et tétraèdre =====================
def cfc_sites_a(bbox, type_):
    sc = Scene(oblique=(.5, 32)); M = lambda x, y, z: (y, 1 - x, z)
    cube(sc, lw=1.0)
    at = [(x, y, z) for x in (0, .5, 1) for y in (0, .5, 1) for z in (0, .5, 1) if sorted((x, y, z)).count(.5) in (0, 2)]
    if type_ == 'octa':
        oc = [(.5, .5, 0), (.5, .5, 1), (.5, 0, .5), (.5, 1, .5), (0, .5, .5), (1, .5, .5)]
        for i in range(6):
            for j in range(i + 1, 6):
                if abs(np.linalg.norm(np.subtract(oc[i], oc[j])) - S2 / 2) < 1e-9: sc.trait(oc[i], oc[j], lw=.9)
            sc.trait((.5, .5, .5), oc[i], lw=.5)
        sc.marque((.5, .5, .5), 'carre', 6.5)
        # octaèdre autour du site au milieu de l'arête du haut, à gauche : deux sommets hors de la maille
        s0 = (0, .5, 1); vs = [(0, 0, 1), (0, 1, 1), (.5, .5, 1), (-.5, .5, 1), (0, .5, .5), (0, .5, 1.5)]
        for i in range(6):
            for j in range(i + 1, 6):
                if abs(np.linalg.norm(np.subtract(vs[i], vs[j])) - S2 / 2) < 1e-9: sc.trait(vs[i], vs[j], lw=.7, ls=TIRETS)
        for v in vs[3:4] + vs[5:6]: sc.atome(v, .05, 'gris', lw=.7)
        sc.marque(s0, 'carre', 6.5)
    else:
        cube(sc, o=(0, 0, 0), L=.5, lw=.8)                        # petit cube du coin A (devant, à gauche, en bas)
        A_, ts = (0, 0, 0), [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]
        for i in range(4):
            for j in range(i + 1, 4): sc.trait(ts[i], ts[j], lw=.8)
        sc.marque((.25, .25, .25), 'triangle', 7)
        sc.trait((0, 0, 0), (1, 1, 1), lw=.7, ls=TIRETS, prof=-1e7)
        sc.texte((0, 0, 0), 'A', (-9, -2), fontsize=11)
    for p in at: sc.atome(p, .05, 'gris', lw=.7)
    O = M(0, 0, 0)
    for e_, t, dd in [(M(1.6, 0, 0), '$x$', (-7, -4)), (M(0, 1.35, 0), '$y$', (7, -3)), (M(0, 0, 1.3), '$z$', (6, 4))]:
        sc.trait(O, e_, lw=.8, prof=-1e8); sc.texte(e_, t, dd, fontsize=11)
    def d(ax):
        x0, y0, x1, y1 = bbox
        e, cc = ajuster(sc, (x0 + 16, y0 + 18, x1, y1), marge=8); sc.dessiner(ax, e, cc)
        c0p = sum(sc.etendue()) / 2; T = lambda p: (sc.P(p)[0] - c0p) * e + np.asarray(cc)
        for e_ in [M(1.6, 0, 0), M(0, 1.35, 0), M(0, 0, 1.3)]:
            q = T(e_); r = T(O); v = (q - r) / np.linalg.norm(q - r); fleche(ax, q - v * 8, q, style='->', ms=7)
        b0, b1 = T(M(1, 0, 0)), T(M(1, 1, 0)); yb = b0[1] - 10
        fleche(ax, (b0[0], yb), (b1[0], yb), ms=6); ax.text((b0[0] + b1[0]) / 2, yb - 8, r'$a_{\mathrm{f}}$', ha='center', va='center', fontsize=11)
        ax.text(x0 + 4, y1 - 10, 'a)', fontsize=12, weight='bold', ha='left', va='center', family='STIXGeneral')
    return d
