import figures_poly as FP
import figs2 as F2   # figures d'Olivier encore en image (JPEG ou bitmap), redessinées à l'identique
def icone(b): return (b[0]+26, b[1], b[2], b[3])   # place pour le symbole 3D en bas à gauche
FIGS = [
 # (nom, page, cadre, fonction de dessin, remplace : 'image' xref ou ('poster', NM))
 ('ABA',            1, [470,385,600,485], FP.empilement_cote('ABA', (526,435), 27.8/0.81650, 580), ('image',20)),
 ('ABCA',           2, [485,380,610,505], FP.empilement_cote('ABCA',(538,441.65), 24/0.81650, 593.6, 13), ('image',20)),
 ('cfc_persp',      2, [357,8,525,160],   None, ('image',67)),
 ('cfc_face',       2, [545,8,668,152],   None, ('image',67)),
 ('cc_persp',       3, [282,10,452,180],  None, ('image',99)),
 ('cc_coupe',       3, [500,5,680,185],   None, ('image',99)),
 ('hc_sites',       4, [245,250,520,465], None, ('image',135)),
 ('nacl_compact',   6, [262,25,445,215],  None, ('image',171)),
 ('caf2_cubes',     8, [480,140,693,330], None, ('image',193)),
 ('cfc_octa_a',     5, [125,268,322,452], None, ('aucun',0)),
 ('cfc_tetra_a',    5, [425,268,622,452], None, ('aucun',0)),
 ('cfc_octa',       5, [96,69,320,263],   None, ('poster','3D1')),
 ('cfc_tetra',      5, [405,71,604,267],  None, ('poster','3D2')),
 ('cscl_cubes',     6, [48,289,289,477],  None, ('poster','3D1')),
 ('nacl_octaedre',  6, [463,22,701,222],  None, ('poster','3D2')),
 ('zns',            7, [10,169,296,431],  None, ('poster','3D1')),
 ('wurtzite',       7, [394,174,631,404], None, ('poster','3D2')),
 ('caf2_lettres',   8, [40,178,370,438],  None, ('poster','3D1')),
 ('diamant',        9, [10,241,345,533],  None, ('poster','3D1')),
 ('graphite',       9, [359,1,704,287],   None, ('poster','3D2')),

 # figures d'Olivier redessinées à l'identique (décembre 2026) : cadre = zone de l'image d'origine
 ('p1_simple',      1, [30,65,210,300],   F2.p1_simple,   ('poster','3D1')),
 ('p1_triple',      1, [210,80,445,305],  F2.p1_triple,   ('image',28)),
 ('p2_cfc',         2, [30,100,255,345],  F2.p2_cfc,      ('poster','3D1')),
 ('p2_couches',     2, [310,165,560,340], F2.p2_couches,  ('image',63)),
 ('p3_cc',          3, [20,112,235,340],  F2.p3_cc,       ('poster','3D1')),
 ('p4_tetra',       4, [30,20,250,255],   F2.p4_tetra,    ('image',137)),
 ('p4_octa',        4, [470,20,690,255],  F2.p4_octa,     ('image',139)),
 ('p10_tableau',   10, [0,0,720,540],     F2.p10_tableau, ('image',207)),
]
F = {'cfc_persp':FP.cfc_compact_persp,'cfc_face':FP.cfc_face,'cc_persp':FP.cc_compact_persp,'cc_coupe':FP.cc_coupe,
     'hc_sites':lambda b:FP.hc_sites(b,492),'nacl_face':FP.nacl_face,'nacl_compact':FP.nacl_compact,'caf2_cubes':FP.caf2_cubes,
     'cfc_octa_a':lambda b:FP.cfc_sites_a(b,'octa'),'cfc_tetra_a':lambda b:FP.cfc_sites_a(b,'tetra'),
     'cfc_octa':lambda b:FP.cfc_sites(icone(b),'octa'),'cfc_tetra':lambda b:FP.cfc_sites(icone(b),'tetra'),
     'cscl_cubes':lambda b:FP.cscl_cubes(icone(b)),'nacl_octaedre':lambda b:FP.nacl_octaedre(icone(b)),'zns':lambda b:FP.zns_blende(icone(b)),
     'wurtzite':lambda b:FP.wurtzite(icone(b)),'caf2_lettres':lambda b:FP.caf2_lettres(icone(b)),'diamant':lambda b:FP.diamant(icone(b)),
     'graphite':lambda b:FP.graphite(icone(b))}
def dessins():
    for nom,pg,b,f,rep in FIGS: yield nom,pg,b,(f if f else F[nom](b)),rep
