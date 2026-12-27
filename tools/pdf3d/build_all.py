"""Construit tous les modèles U3D du poly et les remplace dans le PDF."""
import sys, os, subprocess, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import idtf
from idtf import b, A
from swap import remplacer

SITE_T, SITE_O, POLY = '#e8c51e', '#d64545', '#d9822b'   # sites tétra, sites octa, polyèdre
def fiche(i): return next(s for s in b.fiches() if s['id']==i)

def centre(S):
    hexa=S.get('maille',{}).get('type')=='hex'; ca=S['maille']['c']/S['a'] if hexa else 1
    cart=lambda f: np.array([f[0]-f[1]/2, f[1]*math.sqrt(3)/2, f[2]*ca]) if hexa else np.array(f,float)
    return cart, cart([.5,.5,.5])

def base(S):
    at,li,ar,ray=b.geometrie(S); cart,c0=centre(S); P=lambda p:(np.asarray(p)-c0)*A
    out=[]
    for sp,e in S['especes'].items():
        m=[b.sphere(P(c),ray[sp]*A,20) for s,c in at if s==sp]
        if m: out.append(('Atomes '+idtf.propre(e['nom']),b.rgb(b.TEINTES[e['teinte']]),*b.fusion(m)))
    if li: out.append(('Liaisons',b.rgb(b.LIAISONS),*b.fusion([b.cylindre(P(at[i][1]),P(at[j][1]),.017*A,16) for i,j in li])))
    out.append(('Aretes de la maille',b.rgb(b.ARETES),*b.fusion([b.cylindre(P(p),P(q),.006*A,8) for p,q in ar])))
    return out, cart, P

def polyedre(nom, sommets, P, opac=.45):
    S=[P(s) for s in sommets]; c=np.mean(S,axis=0); n=len(S)
    from itertools import combinations
    F=[]
    for i,j,k in combinations(range(n),3):       # faces de l'enveloppe convexe
        nr=np.cross(S[j]-S[i],S[k]-S[i]); 
        if np.linalg.norm(nr)<1e-6: continue
        nr/=np.linalg.norm(nr); d=[nr.dot(S[m]-S[i]) for m in range(n)]
        if all(x<=1e-6 for x in d) or all(x>=-1e-6 for x in d):
            if nr.dot(c-S[i])>0: nr=-nr; j,k=k,j
            F.append((i,j,k,nr))
    V,N,T=[],[],[]
    for i,j,k,nr in F:
        o=len(V); V+=[S[i],S[j],S[k]]; N+=[nr]*3; T.append([o,o+1,o+2])
    faces=(nom,b.rgb(POLY),np.array(V),np.array(N),np.array(T),opac)
    ar=set()
    for i,j,k,_ in F:
        for p,q in ((i,j),(j,k),(k,i)): ar.add((min(p,q),max(p,q)))
    # n'arêtes que celles des vraies faces (pas les diagonales des faces carrées)
    L=np.array([np.linalg.norm(S[p]-S[q]) for p,q in ar]); lmin=L.min()
    aretes=(nom+' (aretes)',b.rgb(POLY),*b.fusion([b.cylindre(S[p],S[q],.008*A,8) for (p,q),l in zip(ar,L) if l<lmin*1.01]))
    return [faces,aretes]

def sites(nom,coul,pos,cart,P,r=.05):
    return (nom,b.rgb(coul),*b.fusion([b.sphere(P(cart(f)),r*A,14) for f in pos]))

def dans(f): return all(-1e-6<x<1+1e-6 for x in f)

def hc_tetra():
    S=fiche('hc'); o,cart,P=base(S)
    pos=[[i,j,z] for i in (0,1) for j in (0,1) for z in (3/8,5/8)]+[[2/3,1/3,1/8],[2/3,1/3,7/8]]
    o.append(sites('Sites tetraedriques',SITE_T,pos,cart,P))
    o+=polyedre('Tetraedre',[cart(f) for f in ([0,0,0],[1,0,0],[1,1,0],[2/3,1/3,1/2])],P)
    return o
def hc_octa():
    S=fiche('hc'); o,cart,P=base(S)
    o.append(sites('Sites octaedriques',SITE_O,[[1/3,2/3,1/4],[1/3,2/3,3/4]],cart,P))
    # octaèdre autour du site (1/3, 2/3, 1/4) : deux de ses sommets sont des atomes B hors de la maille
    hors=[[-1/3,1/3,1/2],[2/3,4/3,1/2]]
    sp,e=next(iter(S['especes'].items())); r=b.geometrie(S)[3][sp]
    o.append(('Atomes voisins hors maille',b.rgb(b.TEINTES[e['teinte']]),*b.fusion([b.sphere(P(cart(f)),r*A,20) for f in hors])))
    o+=polyedre('Octaedre',[cart(f) for f in [[0,0,0],[0,1,0],[1,1,0],[2/3,1/3,1/2]]+hors],P)
    return o
def cfc_octa():
    S=fiche('cfc'); o,cart,P=base(S)
    pos=[[.5,.5,.5]]+[p for p in ([x,y,z] for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1)) if sorted(p).count(.5)==1]
    o.append(sites('Sites octaedriques',SITE_O,pos,cart,P))
    o+=polyedre('Octaedre',[cart(f) for f in ([.5,.5,0],[.5,.5,1],[.5,0,.5],[.5,1,.5],[0,.5,.5],[1,.5,.5])],P)
    return o
def cfc_tetra():
    S=fiche('cfc'); o,cart,P=base(S)
    pos=[[x,y,z] for x in (.25,.75) for y in (.25,.75) for z in (.25,.75)]
    o.append(sites('Sites tetraedriques',SITE_T,pos,cart,P))
    o+=polyedre('Tetraedre',[cart(f) for f in ([0,0,0],[.5,.5,0],[.5,0,.5],[0,.5,.5])],P)
    return o
def simple(i): return lambda: base(fiche(i))[0]
def sans_liaisons(i): return lambda: [o for o in base(fiche(i))[0] if o[0]!='Liaisons']

PLAN={ (1,'3D1'):('hc',simple('hc')), (2,'3D1'):('cfc',simple('cfc')), (3,'3D1'):('cc',sans_liaisons('cc')),
       (4,'3D1'):('hc_tetra',hc_tetra), (4,'3D2'):('hc_octa',hc_octa),
       (5,'3D1'):('cfc_octa',cfc_octa), (5,'3D2'):('cfc_tetra',cfc_tetra),
       (6,'3D1'):('cscl',simple('cscl')), (6,'3D2'):('nacl',simple('nacl')),
       (7,'3D1'):('zns',simple('zns')), (7,'3D2'):('wurtzite',simple('wurtzite')),
       (8,'3D1'):('caf2',simple('caf2')), (9,'3D1'):('diamant',simple('diamant')), (9,'3D2'):('graphite',simple('graphite'))}
HEX={'hc','hc_tetra','hc_octa','wurtzite','graphite'}
# vue de départ alignée sur le dessin 2D du poly (x vers la droite, y en profondeur, z en haut) : sinon un quart de tour
# autour de z fait passer les atomes des sites Td occupés aux sites vides (blende, diamant)
VUE_DESSIN={'zns':(.43,-1,.3),'diamant':(.43,-1,.3)}

# figures qui n'avaient pas de 3D : (page, cadre en points PDF, nom, constructeur, direction de vue, haut de l'écran)
def AJOUTS():
    import nouvelles as N
    D,HX,DESSUS,COTE,FACE,DIAG=(1,.5,.4),(.866,.5,.4),((0,0,1),(0,1,0)),((0,-1,0),(0,0,1)),((0,-1,0),(0,0,1)),((1,-1,0),(0,0,1))
    return [
      (1,[168,345,288,490],'empilement_AB',lambda:N.empilement('AB'),*DESSUS),
      (1,[474,365,578,505],'empilement_ABA',lambda:N.empilement('ABA'),*COTE),
      (1,[282,106,444,316],'maille_triple_hc',N.maille_triple,(1,0,.4),(0,0,1)),   # vue le long de x : hexagone vu sur sa largeur entre côtés (a√3), plus étroite
      (1,[560,150,705,275],'hc_tangence',N.hc_tangence,(0,0,1),(.866,.5,0)),   # sur la figure G1/G2 : tangence des atomes dans la maille à 8 sommets
      (2,[176,372,304,500],'empilement_ABC',lambda:N.empilement('ABC'),*DESSUS),
      (2,[485,368.15,591,515.15],'empilement_ABCA',lambda:N.empilement('ABCA'),*COTE),
      (2,[315,168,500,340],'cfc_couches',N.cfc_couches,D,(0,0,1)),
      (2,[350,8,525,162],'cfc_compact',N.cfc_compact,D,(0,0,1)),
      (3,[252,285.4,446,486],'cc_couches',N.cc_couches,*DESSUS),
      (3,[280,8,452,182],'cc_compact',N.cc_compact,D,(0,0,1)),
      (6,[398,287,618,478],'cscl_plan_diagonal',N.cscl_plan_diagonal,*DIAG),
      (6,[31.7,18,231.7,230],'nacl_plan_face',N.nacl_plan_face,*FACE),
      (6,[262,22,448,218],'nacl_compact',N.nacl_compact,D,(0,0,1)),
      (8,[483,148,645,335],'caf2_petits_cubes',N.caf2_cubes,D,(0,0,1)),
    ]
# marge supplémentaire autour du modèle (>1 : modèle plus petit dans son cadre) : {nom: facteur}
MARGE={'empilement_AB':1.2,'empilement_ABC':1.2,'cfc_compact':1.402,'cc_compact':1.493}   # cfc/cc compacts : taille validée conservée
# échelle imposée {nom: options} : pt_par_unite = points PDF par unité du modèle (diamètre d'un atome = 100 unités)
# ABCA : les lettres A C B A du poly sont espacées de 24 pt, l'écart entre couches vaut 81,6 unités -> 0,294 pt/unité ;
# le cadre est centré verticalement sur le milieu des lettres (y = 441 pt)
ECHELLE={'empilement_ABA':{'pt_par_unite':27.8/81.65,'fov':10},   # p1 : lettres A B A espacées de 27,8 pt, centrées en y = 435
         'maille_triple_hc':{'pt_par_unite':0.54,'fov':10},   # p1 : la maille entière (rayon 145 unités) tient dans le demi-cadre de 81 pt en toute rotation ; couche B face à son étiquette
         'cscl_plan_diagonal':{'pt_par_unite':0.82,'fov':10},   # p6 : cadre a√2 × a du dessin (127,5 × 99 pt), centré en (508 ; 382)
         'nacl_plan_face':{'pt_par_unite':0.9,'fov':10},        # p6 : carré du dessin de côté a = 105 pt, centré en (131,7 ; 124)
         'empilement_ABCA':{'pt_par_unite':24/81.65,'fov':10},
         'cc_couches':{'pt_par_unite':0.5,'fov':10}}   # p3 : grille centrée sur les cercles (349 ; 385,7), assez petite pour tourner sans sortir du cadre
# figures 3D d'origine dont l'image (scan) a été redessinée dans la page : leur apparence devient transparente
POSTERS_REDESSINES={(5,'3D1'):None,(5,'3D2'):None,(6,'3D1'):None,(6,'3D2'):None,(7,'3D1'):None,(7,'3D2'):None,(8,'3D1'):None,(9,'3D1'):None,(9,'3D2'):None,
    # figures d'Olivier redessinées (déc. 2026) : symbole 3D à la place qu'il avait dans l'image d'origine (points PDF), ou aucun (déjà dans la page)
    (1,'3D1'):(33.0,70.0),(2,'3D1'):(41.7,168.3),(3,'3D1'):(48.3,126.0),(4,'3D1'):(251.0,25.0),(4,'3D2'):(677.0,19.0)}   # page 4 : symboles déplacés juste à droite des cadres 3D
# position du symbole 3D quand celle par défaut (à gauche du coin bas gauche) ne convient pas : {nom: (x, y)}
ICONES={'cc_couches':(448,287),'maille_triple_hc':(256,107)}
# textes du poly à déplacer pour qu'ils ne soient pas masqués par la 3D : (page, avant, après) dans le flux de la page
TEXTES=[(1,b'13 0 0 13 256.0025 371.04 Tm',b'13 0 0 13 296.0025 371.04 Tm'),   # p1 « Couche A/B (trait …) » : +40 pt
        (2,b'13 0 0 13 256.0025 389.52 Tm',b'13 0 0 13 306.0025 389.52 Tm'),   # p2 « Couche A/B (trait …) » : +50 pt
        (2,b'13 0 0 13 123.6875 416.64 Tm',b'13 0 0 13 98.6875 416.64 Tm')]    # p2 « Couche C (trait épais) » : -25 pt

def redresser(o, n, up):
    """L'outil Toupie d'Acrobat garde l'axe z du modèle vertical à l'écran : si le haut de la vue de départ n'est pas z
    (vues de dessus des empilements, tangence hc), la figure « saute » dès qu'on commence à la tourner. On tourne donc tout
    le modèle (rotation Q, la plus petite qui amène le haut de l'écran sur z) : même image au départ, et plus de saut."""
    n=np.asarray(n,float); n/=np.linalg.norm(n); u=np.asarray(up,float); u=u-u.dot(n)*n; u/=np.linalg.norm(u)
    z=np.array([0,0,1.])
    if np.allclose(u,z): return o,n,tuple(z)
    if np.allclose(u,-z): Q=np.diag([1,-1,-1.])
    else:
        k=np.cross(u,z); s_=np.linalg.norm(k); c=u.dot(z); k/=s_; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
        Q=np.eye(3)+s_*K+(1-c)*K@K
    o=[(x[0],x[1],x[2]@Q.T,x[3]@Q.T,*x[4:]) for x in o]
    return o,Q@n,tuple(z)

if __name__=='__main__':
    os.makedirs('u3d',exist_ok=True); carte={}
    L=os.environ.get('U3D_LIBDIR','/home/claude/ext/u3d-inst/lib'); env=dict(os.environ,LD_LIBRARY_PATH=L,U3D_LIBDIR=L,LC_ALL='en_US.UTF-8')
    for k,(nom,f) in PLAN.items():
        o=f(); idtf.ecrire(o,f'u3d/{nom}.idtf')
        r=subprocess.run([idtf.CONV,'-i',f'u3d/{nom}.idtf','-o',f'u3d/{nom}.u3d'],capture_output=True,text=True,env=env)
        R=float(max(np.linalg.norm(x[2],axis=1).max() for x in o))
        carte[k]=(f'u3d/{nom}.u3d',R,VUE_DESSIN.get(nom,(.866,.5,.4) if nom in HEX else (1,.5,.4)))
    # même échelle pour deux figures voisines : {figure à ajuster: figure de référence} (page 4 : sites du hc)
    from pypdf import PdfReader
    def cote_min(k):
        for a in PdfReader(sys.argv[2] if len(sys.argv)>2 else 'poly.pdf').pages[k[0]-1]['/Annots']:
            a=a.get_object()
            if str(a.get('/NM'))==k[1]: r=[float(x) for x in a['/Rect']]; return min(r[2]-r[0],r[3]-r[1])
    for ka,kr in {(4,'3D1'):(4,'3D2')}.items():   # l'échelle d'Acrobat vaut (côté min / 2) / (R / sin15) : on égalise côté/R
        f,R,n=carte[ka]; carte[ka]=(f,carte[kr][1]*cote_min(ka)/cote_min(kr),n)
        print(k,nom,r.stdout.strip().split('\n')[-1],os.path.getsize(f'u3d/{nom}.u3d')//1024,'ko R=',round(R))
    ajouts=[]
    for pg,rect,nom,f,n,up in AJOUTS():
        o,n,up=redresser(f(),n,up); idtf.ecrire(o,f'u3d/{nom}.idtf')
        r=subprocess.run([idtf.CONV,'-i',f'u3d/{nom}.idtf','-o',f'u3d/{nom}.u3d'],capture_output=True,text=True,env=env)
        R=float(max(np.linalg.norm(x[2][np.unique(x[4])],axis=1).max() for x in o))*MARGE.get(nom,1)   # sommets utilisés seulement
        ajouts.append((pg,rect,f'u3d/{nom}.u3d',R,n,up,'N'+nom,ICONES.get(nom),ECHELLE.get(nom,{}))); print(pg,nom,r.stdout.strip().split('\n')[-1],os.path.getsize(f'u3d/{nom}.u3d')//1024,'ko')
    src='poly_vecto.pdf' if os.path.exists('poly_vecto.pdf') else 'poly.pdf'   # figures scannées remplacées par les vectorielles
    remplacer(src,sys.argv[1],carte,ajouts,TEXTES,POSTERS_REDESSINES)
    import liens; liens.poser(sys.argv[1])   # symboles 3D cliquables vers le site
