"""Modèles 3D des « autres vues » du site (empilements, couches, sphères dures, coupes...), identiques aux figures 3D du PDF du cours.
Sortie : vues/<nom>.glb, compressés (positions int16, normales int8 : extension KHR_mesh_quantization, lue par three.js).
Usage : python3 tools/build-vues.py   (depuis la racine du dépôt ; utilise tools/pdf3d/nouvelles.py)"""
import os, sys, json, struct, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, 'pdf3d'))
import build_all as B
import nouvelles as NV
NV.sph.__defaults__ = (18,)        # sphères un peu moins fines que pour le PDF : fichiers plus légers pour le téléphone
_bs = NV.b.sphere
NV.b.sphere = lambda c, r, n=16, *a, **k: _bs(c, r, min(n, 18), *a, **k)

def lineaire(c): return [((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c]

def compacter(V, N, F):
    u, inv = np.unique(F.ravel(), return_inverse=True)
    return V[u], N[u], inv.reshape(F.shape)

def ecrire(objets, chemin):
    # repère du site (z en haut) -> glTF (y en haut) : (x, y, z) -> (x, z, -y) ; modèle centré, rayon ramené à 1
    tous = np.vstack([compacter(*o[2:5])[0] for o in objets]); c = (tous.min(0) + tous.max(0)) / 2
    R = np.linalg.norm(tous - c, axis=1).max()
    bin_, vues, acc, mail, noeuds, mats = bytearray(), [], [], [], [], []
    def ajout(tab, cible, type_, comp, norm=False, mm=None):
        nonlocal bin_
        while len(bin_) % 4: bin_.append(0)
        d = tab.tobytes(); stride = None
        if type_ == 'VEC3' and tab.dtype in (np.int16, np.int8):          # alignement des attributs sur 4 octets
            pad = np.zeros((len(tab), (4 // tab.itemsize) * 1 if tab.itemsize == 2 else 1), tab.dtype)
            t4 = np.hstack([tab, pad]); d = t4.tobytes(); stride = t4.shape[1] * tab.itemsize
        v = {'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(d), 'target': cible}
        if stride: v['byteStride'] = stride
        vues.append(v); bin_ += d
        a = {'bufferView': len(vues) - 1, 'componentType': comp, 'count': len(tab) if type_ != 'SCALAR' else tab.size, 'type': type_}
        if norm: a['normalized'] = True
        if mm: a['min'], a['max'] = mm
        acc.append(a); return len(acc) - 1
    for o in objets:
        nom, coul, V, N, F = o[:5]; op = o[5] if len(o) > 5 and o[5] else 1.0
        V, N, F = compacter(V, N, F)
        V = (V - c) / R; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        q = np.round(V * 32767).astype(np.int16); qn = np.round(N * 127).astype(np.int8)
        p = ajout(q, 34962, 'VEC3', 5122, True, (q.min(0).tolist(), q.max(0).tolist()))
        n = ajout(qn, 34962, 'VEC3', 5120, True)
        idx = F.astype(np.uint16 if len(V) < 65536 else np.uint32).ravel()
        i = ajout(idx, 34963, 'SCALAR', 5123 if idx.dtype == np.uint16 else 5125)
        m = {'name': nom, 'pbrMetallicRoughness': {'baseColorFactor': lineaire(coul) + [op], 'metallicFactor': 0, 'roughnessFactor': .5}, 'doubleSided': op < 1}
        if op < 1: m['alphaMode'] = 'BLEND'
        mats.append(m)
        mail.append({'name': nom, 'primitives': [{'attributes': {'POSITION': p, 'NORMAL': n}, 'indices': i, 'material': len(mats) - 1}]})
        noeuds.append({'name': nom, 'mesh': len(mail) - 1})
    while len(bin_) % 4: bin_.append(0)
    g = {'asset': {'version': '2.0', 'generator': 'Poly3D build-vues.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
         'scene': 0, 'scenes': [{'nodes': list(range(len(noeuds)))}], 'nodes': noeuds, 'meshes': mail, 'materials': mats,
         'accessors': acc, 'bufferViews': vues, 'buffers': [{'byteLength': len(bin_)}]}
    js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
    with open(chemin, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)

if __name__ == '__main__':
    sortie = os.path.join(ICI, '..', 'vues'); os.makedirs(sortie, exist_ok=True)
    for page, rect, nom, f, n, up in B.AJOUTS():
        if nom in ('empilement_AB', 'empilement_ABC') or (len(sys.argv) > 1 and nom not in sys.argv[1:]): continue   # AB, ABC : pas utiles sur le site (ABA, ABCA suffisent)
        ch = os.path.join(sortie, nom + '.glb'); ecrire(f(), ch)
        print(f'{nom:20s} {os.path.getsize(ch) / 1024:7.0f} Ko  vue n={n} up={up}')
    for nom, f in [('zns_tangence', NV.zns_tangence)]:            # vues propres au site (pas dans le PDF)
        if len(sys.argv) > 1 and nom not in sys.argv[1:]: continue
        ch = os.path.join(sortie, nom + '.glb'); ecrire(f(), ch); print(f'{nom:20s} {os.path.getsize(ch) / 1024:7.0f} Ko  (site seulement)')
