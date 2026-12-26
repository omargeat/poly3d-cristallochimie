"""Petit moteur de dessin au trait pour les figures du poly : géométrie 3D (unité a = 1) projetée
orthographiquement, puis dessinée de l'arrière vers l'avant (atomes, traits, polygones, textes),
directement en coordonnées de page PDF (points)."""
import math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, RegularPolygon, FancyArrowPatch
from matplotlib.lines import Line2D

plt.rcParams.update({'mathtext.fontset': 'stix', 'font.family': 'STIXGeneral', 'pdf.fonttype': 42,
                     'hatch.linewidth': 0.5})
S2, S3 = math.sqrt(2), math.sqrt(3)
TIRETS = (0, (4, 3))
POINTILLE = (0, (1, 2))

def repere(n, up=(0, 0, 1)):
    n = np.array(n, float); n /= np.linalg.norm(n); z = -n
    up = np.array(up, float); y = up - up.dot(z) * z; y /= np.linalg.norm(y)
    return np.cross(z, y), y, z          # x à droite de l'écran (repère direct vu de face)

class Scene:
    def __init__(self, n=(1, .5, .4), up=(0, 0, 1), oblique=None):
        """Projection orthographique (direction n), ou cavalière si oblique=(k, angle) :
        x vers la droite, z vers le haut, y fuyant vers le haut à droite, raccourci k."""
        self.x, self.y, self.z = repere(n, up); self.items = []; self.ob = oblique
        if oblique:
            k, a = oblique; a = math.radians(a)
            self.x = np.array([1, k * math.cos(a), 0.]); self.y = np.array([0, k * math.sin(a), 1.])
            v = np.array([-k * math.cos(a), 1, -k * math.sin(a)]); self.z = v / np.linalg.norm(v)
    # profondeur : plus grand = plus loin
    def P(self, p): p = np.asarray(p, float); return np.array([p @ self.x, p @ self.y]), float(p @ self.z)
    def cercle(self, p, r, lw=.9, ls='-'):        # contour circulaire à l'écran (silhouette de sphère), sans remplissage
        self.items.append(('cercle', p, r, lw, ls))
    def atome(self, p, r, style='blanc', lw=1.0, **k):
        self.items.append(('atome', p, r, style, lw, k))
    def trait(self, p, q, lw=1.0, ls='-', couleur='black', prof=None):
        self.items.append(('trait', p, q, lw, ls, couleur, prof))
    def poly(self, pts, fc='none', ec='black', lw=1.0, ls='-', alpha=1.0, hatch=None, prof=None):
        self.items.append(('poly', pts, fc, ec, lw, ls, alpha, hatch, prof))
    def marque(self, p, forme, taille, **k):          # carré, triangle, croix… de taille fixe (points)
        self.items.append(('marque', p, forme, taille, k))
    def texte(self, p, t, decal=(0, 0), **k):         # texte posé près d'un point 3D (décalage en points)
        self.items.append(('texte', p, t, decal, k))

    def etendue(self):
        pts = []
        for it in self.items:
            if it[0] in ('atome', 'cercle'):
                c = self.P(it[1])[0]; r = it[2]; pts += [c - r, c + r]
            elif it[0] in ('marque', 'texte'): pts.append(self.P(it[1])[0])
            elif it[0] == 'trait': pts += [self.P(it[1])[0], self.P(it[2])[0]]
            elif it[0] == 'poly': pts += [self.P(p)[0] for p in it[1]]
        pts = np.array(pts); return pts.min(0), pts.max(0)

    def dessiner(self, ax, echelle, centre_page, centre_monde=None, rayon_atome_pt=None):
        """echelle : points PDF par unité a ; centre_monde (3D) placé en centre_page (x, y en points)."""
        c0 = self.P(centre_monde)[0] if centre_monde is not None else sum(self.etendue()) / 2
        T = lambda p: (self.P(p)[0] - c0) * echelle + np.asarray(centre_page)
        objs = []
        for it in self.items:
            kind = it[0]
            if kind == 'atome':
                _, p, r, style, lw, k = it; d = self.P(p)[1]
                objs.append((d - r, 'atome', T(p), r * echelle, style, lw, k))
            elif kind == 'trait':
                _, p, q, lw, ls, col, prof = it; d = prof if prof is not None else max(self.P(p)[1], self.P(q)[1])
                objs.append((d, 'trait', T(p), T(q), lw, ls, col))
            elif kind == 'poly':
                _, pts, fc, ec, lw, ls, alpha, hatch, prof = it
                d = prof if prof is not None else np.mean([self.P(p)[1] for p in pts])
                objs.append((d, 'poly', [T(p) for p in pts], fc, ec, lw, ls, alpha, hatch))
            elif kind == 'marque':
                _, p, forme, taille, k = it; k = dict(k); pr = k.pop('prof', None)
                objs.append((pr if pr is not None else self.P(p)[1] - 1e-3, 'marque', T(p), forme, taille, k))
            elif kind == 'cercle':
                _, p, r, lw, ls = it; objs.append((self.P(p)[1], 'cercle', T(p), r * echelle, lw, ls))
            elif kind == 'texte':
                _, p, t, dec, k = it; objs.append((-1e9, 'texte', T(p) + np.asarray(dec), t, k))
        objs.sort(key=lambda o: -o[0])
        for z, (o) in enumerate(objs):
            zo = 1 + z * 1e-3
            if o[1] == 'atome':
                _, _, c, r, style, lw, k = o
                if style == 'noir': p = Circle(c, r, fc='black', ec='black', lw=lw)
                elif style == 'gris': p = Circle(c, r, fc='#9a9a9a', ec='black', lw=lw)
                elif style == 'pointille': p = Circle(c, r, fc='white', ec='black', lw=lw, hatch='.....')
                elif style == 'hachure': p = Circle(c, r, fc='white', ec='black', lw=lw, hatch='//////')
                else: p = Circle(c, r, fc='white', ec='black', lw=lw)
                p.set_zorder(zo); ax.add_patch(p)
            elif o[1] == 'trait':
                _, _, a, b, lw, ls, col = o
                ax.add_line(Line2D([a[0], b[0]], [a[1], b[1]], lw=lw, ls=ls, color=col, zorder=zo, solid_capstyle='round'))
            elif o[1] == 'poly':
                _, _, pts, fc, ec, lw, ls, alpha, hatch = o
                p = Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, ls=ls, alpha=alpha, hatch=hatch, zorder=zo, joinstyle='round'); ax.add_patch(p)
            elif o[1] == 'marque':
                _, _, c, forme, t, k = o
                if forme == 'carre': ax.add_patch(plt.Rectangle(c - t / 2, t, t, fc=k.get('fc', 'white'), ec='black', lw=k.get('lw', .9), zorder=zo))
                elif forme == 'triangle': ax.add_patch(RegularPolygon(c, 3, radius=t * .62, fc='white', ec='black', lw=.9, zorder=zo))
            elif o[1] == 'cercle':
                _, _, c, r, lw, ls = o; ax.add_patch(Circle(c, r, fill=False, ec='black', lw=lw, ls=ls, zorder=zo))
            elif o[1] == 'texte':
                _, _, c, t, k = o
                kk = dict(fontsize=11, style='italic', ha='center', va='center'); kk.update(k)
                ax.text(c[0], c[1], t, zorder=1e6, **kk)

def figure_page(bbox, dessin, fichier):
    """Crée un PDF de la taille exacte du cadre (points), où les axes valent les coordonnées de page."""
    x0, y0, x1, y1 = bbox; w, h = x1 - x0, y1 - y0
    fig = plt.figure(figsize=(w / 72, h / 72)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis('off')
    dessin(ax); fig.savefig(fichier, transparent=True); plt.close(fig)

def ajuster(scene, bbox, marge=6, **k):
    """Échelle et centre pour que la scène tienne dans le cadre."""
    lo, hi = scene.etendue(); x0, y0, x1, y1 = bbox
    e = min((x1 - x0 - 2 * marge) / (hi[0] - lo[0]), (y1 - y0 - 2 * marge) / (hi[1] - lo[1]))
    return e, ((x0 + x1) / 2, (y0 + y1) / 2)

def cube(sc, o=(0, 0, 0), L=1.0, lw=1.0, cache=None, ls_cache=TIRETS, tout=None):
    """Arêtes d'un cube ; celles qui touchent le sommet le plus éloigné sont en tirets (tout='--' : toutes en tirets)."""
    V = [np.array(o) + L * np.array(v) for v in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]]
    loin = max(range(8), key=lambda i: sc.P(V[i])[1]) if cache is None else cache
    for i in range(8):
        for j in range(i + 1, 8):
            if np.isclose(np.linalg.norm(V[i] - V[j]), L):
                if tout == '--': sc.trait(V[i], V[j], lw=lw, ls=TIRETS)
                elif tout == '-': sc.trait(V[i], V[j], lw=lw)
                elif tout == 'masque':                     # arêtes cachées non dessinées
                    if loin not in (i, j): sc.trait(V[i], V[j], lw=lw)
                else: sc.trait(V[i], V[j], lw=lw, ls=ls_cache if loin in (i, j) else '-', prof=1e8 if loin in (i, j) else None)
    return V
