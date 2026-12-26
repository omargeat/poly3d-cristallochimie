"""Figures d'Olivier encore en image (JPEG ou bitmap) dans le poly, redessinées au trait à l'identique.
Les positions viennent des images d'origine (ref_*.png, recadrées à 3x à partir du poly) : centres des atomes détectés,
le reste aligné sur eux. Chaque figure est tracée en coordonnées de page PDF (points, origine en bas à gauche)."""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch, FancyArrowPatch, Polygon

plt.rcParams.update({'pdf.fonttype': 42, 'font.family': 'sans-serif', 'font.sans-serif': ['Carlito', 'Calibri', 'DejaVu Sans'], 'mathtext.fontset': 'stix'})
SERIF = dict(family='serif', fontname='STIXGeneral') if False else dict(family='STIXGeneral')
SANS = dict(family='sans-serif')
H = 540
POINTS = (0, (1.2, 1.6))       # pointillé fin
TIRETS = (0, (4, 2.6))

class Ref:
    """Conversion pixels de l'image de référence (recadrage (x0, y0) de la page, échelle k) -> points PDF."""
    def __init__(self, x0, y0, k=3): self.x0, self.y0, self.k = x0, y0, k
    def __call__(self, p): return np.array([self.x0 + p[0] / self.k, H - (self.y0 + p[1] / self.k)])
    def L(self, px): return px / self.k                           # longueur en points

def trait(ax, R, a, b, lw, ls='-', c='black', z=2):
    a, b = R(a), R(b); ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, ls=ls, solid_capstyle='round', dash_capstyle='butt', zorder=z)
def disque(ax, R, p, r_px, z=5):
    ax.add_patch(Circle(R(p), R.L(r_px), fc='black', ec='none', zorder=z))
def anneau(ax, R, p, r_px, z=5):            # atome « double cercle » du cfc
    c = R(p); r = R.L(r_px)
    ax.add_patch(Circle(c, r, fc='black', ec='none', zorder=z)); ax.add_patch(Circle(c, r * .66, fc='white', ec='none', zorder=z + .1))
    ax.add_patch(Circle(c, r * .46, fc='black', ec='none', zorder=z + .2)); ax.add_patch(Circle(c, r * .17, fc='white', ec='none', zorder=z + .3))
def rond(ax, R, p, r_px, lw, z=5):          # atome vide
    ax.add_patch(Circle(R(p), R.L(r_px), fc='white', ec='black', lw=lw, zorder=z))
def carre(ax, R, p, c_px, z=5):
    q = R(p); s = R.L(c_px); ax.add_patch(Rectangle((q[0] - s / 2, q[1] - s / 2), s, s, fc='black', ec='none', zorder=z))
def texte(ax, R, p, t, size, z=8, **k):
    q = R(p); ax.text(q[0], q[1], t, fontsize=size, ha=k.pop('ha', 'center'), va=k.pop('va', 'center'), zorder=z, **k)
def fleche(ax, R, a, b, lw, ms=10, ouverte=False):
    st = '->,head_length=0.55,head_width=0.4' if ouverte else '-|>'
    ax.add_patch(FancyArrowPatch(R(a), R(b), arrowstyle=st, mutation_scale=ms, lw=lw, color='black', shrinkA=0, shrinkB=0, zorder=4, capstyle='round', joinstyle='round'))

# ---------------- page 1 : maille simple du hc (cadre, étiquettes) ----------------
def p1_simple(ax):
    R = Ref(30, 240); E, F, A = 2.4, .8, 14
    at = {'BHG': (282.4, 105.1), 'BHD': (446.2, 105.2), 'AHG': (169.9, 190.5), 'AHD': (358.5, 191.7), 'B': (251.6, 353.8),
          'BBG': (286.7, 456.6), 'BBD': (447.8, 462.2), 'ABD': (357.7, 547.3), 'ABG': (167.8, 551.1)}
    for a, b in [('AHG', 'AHD'), ('AHG', 'BHG'), ('BHG', 'BHD'), ('AHD', 'BHD'), ('AHG', 'ABG'), ('AHD', 'ABD'), ('BHG', 'BBG'),
                 ('BHD', 'BBD'), ('ABG', 'ABD'), ('ABG', 'BBG'), ('BBG', 'BBD'), ('ABD', 'BBD')]: trait(ax, R, at[a], at[b], E)
    trait(ax, R, at['BHG'], at['AHD'], F, POINTS); trait(ax, R, at['BBG'], at['ABD'], F, POINTS)      # petites diagonales des bases
    trait(ax, R, (250, 128), (250, 572), F, POINTS)                                                    # axe vertical par l'atome B
    for p in at.values(): disque(ax, R, p, A)
    ax.add_patch(Rectangle(R((82, 690)), R.L(520 - 82), R.L(690 - 20), fc='none', ec='black', lw=1.0, zorder=1))
    texte(ax, R, (268, 224), 'c', 11, weight='bold'); texte(ax, R, (217, 489), 'a', 11, weight='bold'); texte(ax, R, (410, 446), 'b', 11, weight='bold')
    texte(ax, R, (238, 320), r'$\mathbf{2}$/3', 11, ha='right', **SERIF); texte(ax, R, (238, 353), '1/3', 11, ha='right', **SERIF)
    texte(ax, R, (238, 387), '1/2', 11, ha='right', **SERIF)
    texte(ax, R, (300, 640), 'Maille simple', 12.5, **SANS)

# ---------------- page 1 : maille triple du hc ----------------
def p1_triple(ax):
    R = Ref(210, 235); E, F, A = 2.4, .9, 13.8
    T = {'0': (398.3, 45.5), '1': (591.0, 44.6), '2': (314.7, 119.4), '3': (644.6, 118.6), 'c': (475.3, 121.1), '5': (361.6, 202.4), '6': (545.3, 203.3)}
    Bo = {'0': (393.6, 397.6), '1': (586.0, 396.5), '2': (310.0, 470.8), '3': (640.0, 470.4), 'c': (470.5, 472.9), '5': (356.9, 554.6), '6': (540.5, 555.1)}
    B = [(375.1, 264.9), (564.0, 265.5), (449.6, 349.8)]
    M = {k: ((T[k][0] + Bo[k][0]) / 2, (T[k][1] + Bo[k][1]) / 2) for k in T}           # hexagone à mi-hauteur
    hexa = ['0', '1', '3', '6', '5', '2']
    for P in (T, Bo, M):
        for i in range(6): trait(ax, R, P[hexa[i]], P[hexa[(i + 1) % 6]], F)
        for k in hexa: trait(ax, R, P['c'], P[k], F)
    for k in ('0', '1', '2'): trait(ax, R, T[k], Bo[k], F)                                # arêtes verticales du prisme
    for a, b in [('5', '6'), ('5', 'c'), ('c', '3'), ('3', '6')]: trait(ax, R, T[a], T[b], E, z=3); trait(ax, R, Bo[a], Bo[b], E, z=3)
    for k in ('5', '6', '3', 'c'): trait(ax, R, T[k], Bo[k], E, z=3)                     # maille simple en gras
    for p in list(T.values()) + list(Bo.values()) + B: disque(ax, R, p, A)
    fleche(ax, R, (205, 293), (48, 293), 1.6, 9)

# ---------------- page 2 : maille cfc (atomes à double cercle) ----------------
def p2_cfc(ax):
    R = Ref(30, 195); F = 1.0
    C = {'bhg': (276, 52), 'bhd': (630, 52), 'ahg': (158, 168), 'ahd': (513, 168), 'bbg': (276, 404), 'bbd': (630, 404), 'abg': (158, 516), 'abd': (514, 516)}
    Fc = {'h': (400, 122), 'd': (442, 242), 'g': (220, 284), 'dr': (574, 284), 'av': (334, 352), 'b': (400, 442)}
    for a, b in [('bhg', 'bhd'), ('ahg', 'ahd'), ('bhg', 'ahg'), ('bhd', 'ahd'), ('ahg', 'abg'), ('ahd', 'abd'), ('bhd', 'bbd'), ('abg', 'abd'), ('abd', 'bbd')]:
        trait(ax, R, C[a], C[b], F)
    for a, b in [('bhg', 'bbg'), ('bbg', 'bbd'), ('bbg', 'abg')]: trait(ax, R, C[a], C[b], F, TIRETS)
    for a, b in [('h', 'b'), ('g', 'dr'), ('av', 'd')]: trait(ax, R, Fc[a], Fc[b], .7, POINTS)
    for k, p in C.items(): anneau(ax, R, p, 22.5)
    for k, p in Fc.items(): anneau(ax, R, p, 22.5)
    fleche(ax, R, (300, 621), (165, 621), 2.4, 13, True); fleche(ax, R, (385, 621), (518, 621), 2.4, 13, True)
    texte(ax, R, (340, 618), 'a', 11, weight='bold'); texte(ax, R, (345, 685), 'Paramètre de maille', 10.5, weight='bold', **SANS)

# ---------------- page 2 : couches A, B, C dans le cube cfc ----------------
def p2_couches(ax):
    R = Ref(310, 200); F = 1.0
    c = {'bhg': (162, 28), 'bhd': (511, 29), 'ahg': (43, 144), 'ahd': (396, 147), 'bbg': (163, 380), 'bbd': (512, 380), 'abg': (44, 496), 'abd': (397, 494)}
    f = {'h': (282, 84), 'ar': (338, 206), 'g': (108, 260), 'av': (212, 311), 'd': (456, 259), 'b': (284, 436)}
    for a, b in [('bhg', 'bhd'), ('ahg', 'ahd'), ('bhg', 'ahg'), ('bhd', 'ahd'), ('ahg', 'abg'), ('ahd', 'abd'), ('bhd', 'bbd'), ('abg', 'abd'), ('abd', 'bbd')]:
        trait(ax, R, c[a], c[b], F)
    trait(ax, R, c['bhg'], c['bbg'], .7, POINTS)
    for a, b in [('bbg', 'bbd'), ('bbg', 'abg')]: trait(ax, R, c[a], c[b], F, TIRETS)
    for a, b in [('ahg', 'bhd'), ('bhd', 'abd'), ('abd', 'ahg')]: trait(ax, R, c[a], c[b], 1.9, z=3)        # plan de la couche C
    for a, b in [('bhg', 'abg'), ('bhg', 'bbd'), ('abg', 'bbd')]: trait(ax, R, c[a], c[b], .7, POINTS)      # plan de la couche B
    for k in ('bhd', 'ahg', 'abd'): carre(ax, R, c[k], 35)
    for k in ('h', 'av', 'd'): carre(ax, R, f[k], 35)
    for k in ('ahd', 'bbg'): disque(ax, R, c[k], 17.5)
    for k in ('bhg', 'bbd', 'abg'): rond(ax, R, c[k], 15.5, 1.6)
    for k in ('ar', 'g', 'b'): rond(ax, R, f[k], 15.5, 1.6)

# ---------------- page 3 : maille cc ----------------
def p3_cc(ax):
    R = Ref(20, 200); F = 1.0
    C = {'bhg': (249.3, 47.9), 'bhd': (602.3, 47.9), 'ahg': (130.0, 168.0), 'ahd': (483.8, 168.0), 'bbg': (249.3, 403.5), 'bbd': (602.1, 403.3),
         'abg': (130.1, 520.2), 'abd': (483.8, 520.2)}
    for a, b in [('bhg', 'bhd'), ('ahg', 'ahd'), ('bhg', 'ahg'), ('bhd', 'ahd'), ('ahg', 'abg'), ('ahd', 'abd'), ('bhd', 'bbd'), ('abg', 'abd'), ('abd', 'bbd')]:
        trait(ax, R, C[a], C[b], F)
    for a, b in [('bhg', 'bbg'), ('bbg', 'bbd'), ('bbg', 'abg')]: trait(ax, R, C[a], C[b], F, TIRETS)
    for a, b in [((190, 283.4), (545, 283.4)), ((372.5, 120), (372.5, 445)), ((305, 350), (412, 240))]: trait(ax, R, a, b, .7, POINTS)
    for p in list(C.values()) + [(372.5, 283.4)]: disque(ax, R, p, 17.8)
    fleche(ax, R, (52, 305), (52, 175), 2.4, 13, True); fleche(ax, R, (52, 395), (52, 525), 2.4, 13, True)
    texte(ax, R, (52, 352), 'a', 11, weight='bold')

# ---------------- page 4 : prismes des sites du hc (le reste de la figure est déjà vectoriel dans la page) ----------------
def _prisme(ax, R, at, diag_haut, diag_bas, axe, A=13.8, E=2.4):
    for a, b in [('AHG', 'AHD'), ('AHG', 'BHG'), ('BHG', 'BHD'), ('AHD', 'BHD'), ('AHG', 'ABG'), ('AHD', 'ABD'), ('BHG', 'BBG'),
                 ('BHD', 'BBD'), ('ABG', 'ABD'), ('ABG', 'BBG'), ('BBG', 'BBD'), ('ABD', 'BBD')]: trait(ax, R, at[a], at[b], E)
    if diag_haut: trait(ax, R, at['BHG'], at['AHD'], .7, POINTS)
    if diag_bas: trait(ax, R, at['BBG'], at['ABD'], .7, POINTS)
    trait(ax, R, axe[0], axe[1], .7, POINTS)
    for k in ('AHG', 'AHD', 'BHG', 'BHD', 'ABG', 'ABD', 'BBG', 'BBD'): disque(ax, R, at[k], A)
def p4_tetra(ax):
    R = Ref(30, 285)
    at = {'BHG': (316.5, 184.7), 'BHD': (479.0, 184.6), 'AHG': (205.3, 268.8), 'AHD': (392.2, 269.9),
          'BBG': (320.8, 530.5), 'BBD': (480.6, 535.7), 'ABD': (391.3, 619.6), 'ABG': (203.2, 623.0)}
    _prisme(ax, R, at, True, False, ((286, 205), (286, 642)))
def p4_octa(ax):
    R = Ref(470, 285)
    at = {'BHG': (183.0, 189.2), 'BHD': (345.5, 189.7), 'AHG': (71.3, 273.4), 'AHD': (258.7, 274.5),
          'BBG': (188.0, 533.0), 'BBD': (347.3, 540.4), 'ABD': (258.0, 623.9), 'ABG': (69.0, 627.5)}
    _prisme(ax, R, at, True, True, ((152, 210), (152, 648)))
    disque(ax, R, (153.1, 433.7), 13.0)

# ---------------- page 10 : tableau périodique des électronégativités de Pauling ----------------
# valeurs relevées sur l'image d'origine ; couleurs des cases relevées case par case (couleurs_p10.json)
_TP = [
 ['H 2,2'] + [''] * 16 + ['He'],
 ['Li 0,98', 'Be 1,57'] + [''] * 10 + ['B 2,04', 'C 2,55', 'N 3,04', 'O 3,44', 'F 3,98', 'Ne'],
 ['Na 0,93', 'Mg 1,31'] + [''] * 10 + ['Al 1,61', 'Si 1,9', 'P 2,19', 'S 2,58', 'Cl 3,16', 'Ar'],
 'K 0,82|Ca 1|Sc 1,36|Ti 1,54|V 1,63|Cr 1,66|Mn 1,55|Fe 1,83|Co 1,88|Ni 1,91|Cu 1,9|Zn 1,65|Ga 1,81|Ge 2,01|As 2,18|Se 2,55|Br 2,96|Kr'.split('|'),
 'Rb 0,82|Sr 0,95|Y 1,22|Zr 1,33|Nb 1,6|Mo 2,16|Tc 2,1|Ru 2,2|Rh 2,28|Pd 2,2|Ag 1,93|Cd 1,69|In 1,78|Sn 1,96|Sb 2,05|Te 2,1|I 2,66|Xe 2,6'.split('|'),
 'Cs 0,79|Ba 0,89|*|Hf 1,3|Ta 1,5|W 1,7|Re 1,9|Os 2,2|Ir 2,2|Pt 2,2|Au 2,4|Hg 1,9|Tl 1,8|Pb 1,8|Bi 1,9|Po 2|At 2,2|Rn'.split('|'),
 'Fr 0,7|Ra 0,9|**|Rf|Db|Sg|Bh|Hs|Mt|Ds|Rg|Cn|Nh|Fl|Mc|Lv|Ts|Og'.split('|'),
 '*|La 1,1|Ce 1,12|Pr 1,13|Nd 1,14|Pm 1,13|Sm 1,17|Eu 1,2|Gd 1,2|Tb 1,2|Dy 1,22|Ho 1,23|Er 1,24|Tm 1,25|Yb 1,1|Lu 1,27'.split('|'),
 '**|Ac 1,1|Th 1,3|Pa 1,5|U 1,7|Np 1,3|Pu 1,3|Am 1,3|Cm 1,3|Bk 1,3|Cf 1,3|Es 1,3|Fm 1,3|Md 1,3|No 1,3|Lr 1,3'.split('|')]
def p10_tableau(ax):
    import json, os
    coul = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'couleurs_p10.json')))
    X0, Y0, P, C = 38, 73.5, 36, 34.5                       # coin haut gauche, pas et côté des cases (points)
    bleu, bleu_leg = '#0749a8', '#000682'
    for r, ligne in enumerate(_TP):
        for c, case in enumerate(ligne):
            if not case: continue
            x, y = X0 + c * P, H - (Y0 + r * P)
            if case.startswith('*'):
                ax.text(x + C / 2, y - C / 2, '•' if case == '*' else '••', fontsize=7, ha='center', va='center'); continue
            rgb = coul.get(f'{r},{c}', (187, 187, 187))
            ax.add_patch(Rectangle((x, y - C), C, C, fc=tuple(v / 255 for v in rgb), ec='none'))
            sym, _, val = case.partition(' ')
            if val:
                ax.text(x + C / 2, y - 10.5, sym, fontsize=8.6, color=bleu, ha='center', va='center', family='Liberation Sans')
                ax.text(x + C / 2, y - 23.5, val, fontsize=8.6, color='black', ha='center', va='center', family='Liberation Sans')
            else:
                ax.text(x + C / 2, y - C / 2, sym, fontsize=8.6, color=bleu, ha='center', va='center', family='Liberation Sans')
    ax.text(383, H - 403.5, "Tableau périodique des éléments utilisant l'échelle d'électronégativité de ", fontsize=8.6, color=bleu_leg,
            ha='right', va='center', family='Liberation Sans', x=0) if False else None
    t = ax.text(507, H - 403.5, "Tableau périodique des éléments utilisant l'échelle d'électronégativité de ", fontsize=8.6, color=bleu_leg, ha='right', va='center', family='Liberation Sans')
    ax.text(507, H - 403.5, 'Pauling', fontsize=8.6, color='#0046af', ha='left', va='center', family='Liberation Sans')
    ax.text(536.5, H - 398.5, '3', fontsize=5.5, color='#0046af', ha='left', va='center', family='Liberation Sans')
