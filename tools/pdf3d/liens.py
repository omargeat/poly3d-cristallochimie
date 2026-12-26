"""Rend cliquables les symboles 3D du poly : chacun ouvre la structure sur le site (et, s'il y en a une, la vue « Poly »
correspondante, par l'ancre #<nom>). Utile à qui n'a pas Acrobat (aperçu du Mac, navigateur, Ametice), où la 3D du PDF ne marche pas.
Dans Acrobat, un symbole posé sur la figure lance la 3D comme avant (les liens sont placés sous les figures 3D).
Usage : python3 liens.py <PDF> (modifié sur place)"""
import sys, pymupdf as fitz
SITE = 'https://omargeat.github.io/poly3d-cristallochimie/'
# figure 3D (nom de l'annotation) -> page du site
CIBLE = {(1, '3D1'): 'hc.html', (1, 'Nempilement_AB'): 'hc.html#empilement_ABA', (1, 'Nempilement_ABA'): 'hc.html#empilement_ABA',
         (1, 'Nmaille_triple_hc'): 'hc.html#prisme', (1, 'Nhc_tangence'): 'hc.html#hc_tangence',
         (2, '3D1'): 'cfc.html', (2, 'Nempilement_ABC'): 'cfc.html#empilement_ABCA', (2, 'Nempilement_ABCA'): 'cfc.html#empilement_ABCA',
         (2, 'Ncfc_couches'): 'cfc.html#cfc_couches', (2, 'Ncfc_compact'): 'cfc.html#cfc_compact',
         (3, '3D1'): 'cc.html', (3, 'Ncc_couches'): 'cc.html#cc_couches', (3, 'Ncc_compact'): 'cc.html#cc_compact',
         (4, '3D1'): 'hc.html#site-tetra', (4, '3D2'): 'hc.html#site-octa', (5, '3D1'): 'cfc.html#site-octa', (5, '3D2'): 'cfc.html#site-tetra',
         (6, '3D1'): 'cscl.html', (6, '3D2'): 'nacl.html', (6, 'Ncscl_plan_diagonal'): 'cscl.html#cscl_plan_diagonal',
         (6, 'Nnacl_plan_face'): 'nacl.html#nacl_plan_face', (6, 'Nnacl_compact'): 'nacl.html#compact',
         (7, '3D1'): 'zns.html', (7, '3D2'): 'wurtzite.html', (8, '3D1'): 'caf2.html', (8, 'Ncaf2_petits_cubes'): 'caf2.html#caf2_petits_cubes',
         (9, '3D1'): 'diamant.html', (9, '3D2'): 'graphite.html#feuillets'}

def poser(chemin):
    d = fitz.open(chemin); n = 0
    for p in d:
        zones = [(d.xref_get_key(a.xref, 'NM')[1], a.rect) for a in p.annots() if a.type[1] == '3D']
        for im in p.get_image_info():
            r = fitz.Rect(im['bbox'])
            if not (18 < r.width < 30 and 18 < r.height < 30) or im['width'] < 5: continue          # le symbole 3D (≈ 23 pt), pas une image effacée
            # figure du symbole : celle qui le contient, sinon la plus proche
            def ecart(z):
                q = z[1]; dx = max(q.x0 - r.x1, r.x0 - q.x1, 0); dy = max(q.y0 - r.y1, r.y0 - q.y1, 0); return (dx * dx + dy * dy) ** .5
            nm = min(zones, key=ecart)[0]
            url = CIBLE.get((p.number + 1, nm))
            if not url: continue
            p.insert_link({'kind': fitz.LINK_URI, 'from': r, 'uri': SITE + url}); n += 1
            print('page', p.number + 1, nm, '->', url)
    # les liens passent SOUS les figures 3D (en tête de la liste des annotations) : dans Acrobat, un clic sur un symbole posé
    # sur la figure lance la 3D comme avant ; les autres lecteurs ignorent les figures 3D et ouvrent le lien
    import io, pypdf
    t = io.BytesIO(); d.save(t); d.close(); t.seek(0)
    w = pypdf.PdfWriter(clone_from=pypdf.PdfReader(t))
    for p in w.pages:
        if '/Annots' not in p: continue
        a = p['/Annots'].get_object(); L = list(a)
        L.sort(key=lambda r: 0 if r.get_object().get('/Subtype') == '/Link' else 1)
        a.clear(); a.extend(L)
    w.write(chemin)
    print(n, 'liens')

if __name__ == '__main__':
    poser(sys.argv[1])
