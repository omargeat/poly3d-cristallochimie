"""Sphères dures tronquées par le cube, rendu exact : lancer de rayons orthographique du solide
(cube ∩ réunion des sphères), puis contours des régions vectorisés (faces planes et surfaces sphériques)."""
import numpy as np
from skimage import measure
from matplotlib.patches import Polygon as MPoly

def lancer(sc, centres, r, N=1500):
    x, y, z = sc.x, sc.y, sc.z
    coins = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    P = coins @ np.array([x, y]).T; lo, hi = P.min(0) - .02, P.max(0) + .02
    pas = (hi - lo).max() / N
    X = np.arange(lo[0], hi[0], pas); Y = np.arange(lo[1], hi[1], pas)
    XX, YY = np.meshgrid(X, Y)
    O = XX[..., None] * x + YY[..., None] * y - 5 * z            # origine des rayons (devant)
    # cube : intervalle de t par axe
    tc0 = np.full(XX.shape, -np.inf); tc1 = np.full(XX.shape, np.inf); ax0 = np.zeros(XX.shape, int)
    for i in range(3):
        if abs(z[i]) < 1e-12:
            dehors = (O[..., i] < 0) | (O[..., i] > 1); tc1[dehors] = -np.inf; continue
        a, b = (0 - O[..., i]) / z[i], (1 - O[..., i]) / z[i]
        t0, t1 = np.minimum(a, b), np.maximum(a, b)
        m = t0 > tc0; ax0[m] = i; tc0 = np.maximum(tc0, t0); tc1 = np.minimum(tc1, t1)
    best = np.full(XX.shape, np.inf); lab = np.full(XX.shape, -1)
    for s, c in enumerate(centres):
        D = O - np.asarray(c, float); bq = (D * z).sum(-1); cq = (D * D).sum(-1) - r * r
        disc = bq * bq - cq; ok = disc > 0; sq = np.sqrt(np.where(ok, disc, 0))
        ts0, ts1 = -bq - sq, -bq + sq
        te = np.maximum(ts0, tc0); tx = np.minimum(ts1, tc1)
        hit = ok & (te < tx) & (te < best)
        face = tc0 > ts0
        best[hit] = te[hit]
        lab[hit] = (s * 4 + np.where(face, 1 + ax0, 0))[hit]
    return lab, lo, pas

def dessiner_rt(ax, sc, centres, r, T2, gris=(), lw=.9, N=1500, faces_seules=False):
    """T2 : (X, Y) écran -> page. gris : indices de sphères dont la surface courbe est grisée (creux)."""
    lab, lo, pas = lancer(sc, centres, r, N)
    pix = lambda cont: T2(np.c_[lo[0] + cont[:, 1] * pas, lo[1] + cont[:, 0] * pas])
    for L in np.unique(lab):
        if L < 0: continue
        s, kind = divmod(L, 4)
        if faces_seules and kind == 0: continue
        m = np.pad((lab == L).astype(float), 1)
        fc = '#9a9a9a' if (kind == 0 and s in gris) else 'white'
        for cont in measure.find_contours(m, .5):
            if len(cont) < 4: continue
            cont = measure.approximate_polygon(cont - 1, .6)
            ax.add_patch(MPoly(pix(cont), closed=True, fc=fc, ec='black', lw=lw if kind else lw * .65, joinstyle='round', zorder=.6 if kind else .5))
