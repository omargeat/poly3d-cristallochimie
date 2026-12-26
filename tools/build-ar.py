#!/usr/bin/env python3
"""Fabrique les modèles 3D pour la réalité augmentée du téléphone, à partir des fiches de structures.js.

  ar/<id>.glb   pour Android (Scene Viewer)
  ar/<id>.usdz  pour iPhone et iPad (AR Quick Look)

Le modèle reprend la vue « Éclaté » du site : mêmes atomes (ceux de la maille, y compris les atomes partagés
sur les sommets, arêtes et faces), mêmes rayons réduits, mêmes liaisons entre premiers voisins, arêtes de la maille.
L'arête a de la maille mesure ARETE mètres une fois posée ; le modèle repose sur le sol (y = 0).

Usage : python3 tools/build-ar.py nacl [cfc ...]    (sans argument : toutes les structures)
Il faut node (pour lire structures.js), numpy et usd-core (pip install usd-core).
"""
import json, math, os, struct, subprocess, sys
import numpy as np

ARETE = 0.20          # longueur de l'arête a dans le modèle, en mètres
HAUTEUR_MAX = 0.30    # plus grande dimension du modèle, en mètres
EPS, TOL = 1e-6, .02
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
SORTIE = os.path.join(RACINE, 'ar')

# couleurs du thème clair de poly3d.css
TEINTES = {'anion': '#2f9a4d', 'cation': '#7d4fd0', 'metal': '#4f7fb8', 'carbone': '#69737f'}
ARETES, LIAISONS = '#33414f', '#9aa6b3'


def fiches():
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);"
          "console.log(JSON.stringify(c.window.POLY3D_STRUCTURES));")
    out = subprocess.run(['node', '-e', js, os.path.join(RACINE, 'structures.js')], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def rgb(hx):
    hx = hx.lstrip('#')
    return [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lineaire(c):  # sRGB -> linéaire, pour les couleurs de matériau glTF
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


# ---------- géométrie de la maille, comme dans poly3d.js (vue maille simple, modèle éclaté) ----------
def geometrie(S):
    hexa = S.get('maille', {}).get('type') == 'hex'
    ca = S['maille']['c'] / S['a'] if hexa else 1

    def cart(f):
        return np.array([f[0] - f[1] / 2, f[1] * math.sqrt(3) / 2, f[2] * ca]) if hexa else np.array(f, float)

    cristal = []
    for m in S['motif']:
        for i in range(-3, 4):
            for j in range(-3, 4):
                for k in range(-2, 3):
                    f = [m[1] + i, m[2] + j, m[3] + k]
                    cristal.append((m[0], f, cart(f)))
    atomes = [(sp, c) for sp, f, c in cristal if all(-EPS < x < 1 + EPS for x in f)]
    liens = []
    for a, b in S.get('liaisons', []):
        L = []
        for i, (spA, cA) in enumerate(atomes):
            if spA != a:
                continue
            for j, (spB, cB) in enumerate(atomes):
                if spB != b or i == j or (a == b and j < i):
                    continue
                d = np.linalg.norm(cA - cB)
                if d > EPS:
                    L.append((i, j, d))
        if L:
            best = min(d for _, _, d in L)
            liens += [(i, j) for i, j, d in L if d < best * (1 + TOL)]
    aretes = []
    for ax in range(3):
        for u in (0, 1):
            for v in (0, 1):
                o = [0, 0, 0]; o[(ax + 1) % 3] = u; o[(ax + 2) % 3] = v
                e = list(o); e[ax] = 1
                aretes.append((cart(o), cart(e)))
    rayon = {sp: .06 + .2 * e['r'] / S['a'] for sp, e in S['especes'].items()}
    return atomes, liens, aretes, rayon


# ---------- maillages ----------
def sphere(c, r, n=16):
    V, N, F = [], [], []
    for i in range(n + 1):
        t = math.pi * i / n
        for j in range(2 * n + 1):
            p = 2 * math.pi * j / (2 * n)
            d = [math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)]
            N.append(d); V.append([c[k] + r * d[k] for k in range(3)])
    w = 2 * n + 1
    for i in range(n):
        for j in range(2 * n):
            a, b = i * w + j, (i + 1) * w + j
            F += [[a, a + 1, b], [a + 1, b + 1, b]]
    return np.array(V), np.array(N), np.array(F)


def cylindre(A, B, r, n=16):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d = B - A; L = np.linalg.norm(d); d /= L
    u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
    V, N, F = [], [], []
    for j in range(n + 1):
        p = 2 * math.pi * j / n
        k = u * math.cos(p) + w * math.sin(p)
        V += [A + r * k, B + r * k]; N += [k, k]
    for j in range(n):
        a = 2 * j
        F += [[a, a + 2, a + 1], [a + 1, a + 2, a + 3]]
    return np.array(V), np.array(N), np.array(F)


def fusion(morceaux):
    V, N, F, o = [], [], [], 0
    for v, n, f in morceaux:
        V.append(v); N.append(n); F.append(f + o); o += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(F)


def scene(S):
    """Liste de (nom, couleur, V, N, F) en mètres, axe y vers le haut, maille posée sur le sol."""
    atomes, liens, aretes, rayon = geometrie(S)
    # repère du site (z vers le haut) -> repère glTF/USD (y vers le haut) : (x, y, z) -> (x, z, -y)
    # orientation de départ : celle de la vue 3D du site (poly3d.js, FREE). La direction d'observation, ramenée à l'horizontale,
    # devient l'avant du modèle (+Z), qui fait face au téléphone : x vers soi un peu à gauche, y vers la droite, z vers le haut.
    hexa = S.get('maille', {}).get('type') == 'hex'
    n = tuple(S['libre']['n'][:2]) if S.get('libre') else ((.866, .5) if hexa else (1, .5))   # vue de départ propre à la fiche, s'il y en a une
    th = -math.pi / 2 - math.atan2(n[1], n[0]); c, s_ = math.cos(th), math.sin(th)
    def tr(p):  # rotation autour de z, puis repère du site (z vers le haut) -> repère glTF/USD (y vers le haut)
        x, y = c * p[0] - s_ * p[1], s_ * p[0] + c * p[1]
        return np.array([x, p[2], -y])
    centre = tr(np.mean([c for _, c in atomes], axis=0))
    pos = lambda p: (tr(p) - centre) * ARETE
    objets = []
    for sp, e in S['especes'].items():
        m = [sphere(pos(c), rayon[sp] * ARETE) for s, c in atomes if s == sp]
        if m:
            objets.append(('atomes_' + sp, rgb(TEINTES[e['teinte']]), *fusion(m)))
    if liens:
        objets.append(('liaisons', rgb(LIAISONS), *fusion([cylindre(pos(atomes[i][1]), pos(atomes[j][1]), .017 * ARETE) for i, j in liens])))
    objets.append(('aretes', rgb(ARETES), *fusion([cylindre(pos(a), pos(b), .006 * ARETE, 8) for a, b in aretes])))
    # une maille très allongée (graphite, c = 2,7 a) est réduite pour ne pas dépasser HAUTEUR_MAX
    tout = np.vstack([o[2] for o in objets]); k = min(1, HAUTEUR_MAX / (tout.max(axis=0) - tout.min(axis=0)).max())
    bas = tout[:, 1].min() * k
    return [(nom, coul, V * k - [0, bas, 0], N, F) for nom, coul, V, N, F in objets]


# ---------- GLB (Android) ----------
def ecrire_glb(objets, chemin, titre):
    bin_, vues, acc, maillages, noeuds, mats = bytearray(), [], [], [], [], []
    def ajout(tab, cible, type_, comp):
        nonlocal bin_
        while len(bin_) % 4: bin_.append(0)
        data = tab.tobytes()
        vues.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(data), 'target': cible})
        bin_ += data
        a = {'bufferView': len(vues) - 1, 'componentType': comp, 'count': len(tab) if type_ != 'SCALAR' else tab.size, 'type': type_}
        if type_ == 'VEC3' and cible == 34962:
            a['min'] = tab.min(axis=0).tolist(); a['max'] = tab.max(axis=0).tolist()
        acc.append(a); return len(acc) - 1
    for nom, coul, V, N, F in objets:
        p = ajout(V.astype(np.float32), 34962, 'VEC3', 5126)
        n = ajout(N.astype(np.float32), 34962, 'VEC3', 5126)
        i = ajout(F.astype(np.uint32).ravel(), 34963, 'SCALAR', 5125)
        mats.append({'name': nom, 'pbrMetallicRoughness': {'baseColorFactor': lineaire(coul) + [1], 'metallicFactor': 0, 'roughnessFactor': .45}})
        maillages.append({'name': nom, 'primitives': [{'attributes': {'POSITION': p, 'NORMAL': n}, 'indices': i, 'material': len(mats) - 1}]})
        noeuds.append({'name': nom, 'mesh': len(maillages) - 1})
    while len(bin_) % 4: bin_.append(0)
    gltf = {'asset': {'version': '2.0', 'generator': 'Poly3D build-ar.py', 'extras': {'title': titre}},
            'scene': 0, 'scenes': [{'nodes': list(range(len(noeuds)))}], 'nodes': noeuds, 'meshes': maillages,
            'materials': mats, 'accessors': acc, 'bufferViews': vues, 'buffers': [{'byteLength': len(bin_)}]}
    js = json.dumps(gltf, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    with open(chemin, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)


# ---------- USDZ (iPhone, iPad) ----------
def ecrire_usdz(objets, chemin):
    from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf, Vt, UsdUtils
    tmp = chemin[:-5] + '.usdc'
    st = Usd.Stage.CreateNew(tmp)
    UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.y); UsdGeom.SetStageMetersPerUnit(st, 1)
    racine = UsdGeom.Xform.Define(st, '/Maille'); st.SetDefaultPrim(racine.GetPrim())
    for nom, coul, V, N, F in objets:
        mat = UsdShade.Material.Define(st, '/Maille/Materiaux/' + nom)
        sh = UsdShade.Shader.Define(st, '/Maille/Materiaux/' + nom + '/Surface')
        sh.CreateIdAttr('UsdPreviewSurface')
        sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*coul))
        sh.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(.45)
        sh.CreateInput('metallic', Sdf.ValueTypeNames.Float).Set(0.)
        mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), 'surface')
        m = UsdGeom.Mesh.Define(st, '/Maille/' + nom)
        m.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(V.astype(np.float32)))
        m.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(N.astype(np.float32))); m.SetNormalsInterpolation(UsdGeom.Tokens.vertex)
        m.CreateFaceVertexCountsAttr(Vt.IntArray([3] * len(F)))
        m.CreateFaceVertexIndicesAttr(Vt.IntArray(F.astype(np.int32).ravel().tolist()))
        m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
        m.CreateExtentAttr([Gf.Vec3f(*V.min(axis=0).tolist()), Gf.Vec3f(*V.max(axis=0).tolist())])
        UsdShade.MaterialBindingAPI.Apply(m.GetPrim()).Bind(mat)
    st.GetRootLayer().Save()
    if os.path.exists(chemin): os.remove(chemin)
    ok = UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(tmp), chemin)
    os.remove(tmp)
    if not ok: raise RuntimeError('échec de la création de ' + chemin)


def main():
    S_all = fiches()
    ids = sys.argv[1:] or [s['id'] for s in S_all]
    os.makedirs(SORTIE, exist_ok=True)
    for id_ in ids:
        S = next((s for s in S_all if s['id'] == id_), None)
        if not S: sys.exit('Structure inconnue : ' + id_)
        objets = scene(S)
        ecrire_glb(objets, os.path.join(SORTIE, id_ + '.glb'), S['nom'])
        ecrire_usdz(objets, os.path.join(SORTIE, id_ + '.usdz'))
        taille = sum(os.path.getsize(os.path.join(SORTIE, id_ + x)) for x in ('.glb', '.usdz'))
        print(f"{id_} : {sum(len(o[4]) for o in objets)} triangles, {taille // 1024} ko au total")


if __name__ == '__main__':
    main()
