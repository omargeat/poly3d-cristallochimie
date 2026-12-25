"""Construit tous les modèles U3D du poly et les remplace dans le PDF.
Usage : python3 build_all.py poly_original.pdf poly_refait.pdf"""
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

PLAN={ (1,'3D1'):('hc',simple('hc')), (2,'3D1'):('cfc',simple('cfc')), (3,'3D1'):('cc',simple('cc')),
       (4,'3D1'):('hc_tetra',hc_tetra), (4,'3D2'):('hc_octa',hc_octa),
       (5,'3D1'):('cfc_octa',cfc_octa), (5,'3D2'):('cfc_tetra',cfc_tetra),
       (6,'3D1'):('cscl',simple('cscl')), (6,'3D2'):('nacl',simple('nacl')),
       (7,'3D1'):('zns',simple('zns')), (7,'3D2'):('wurtzite',simple('wurtzite')),
       (8,'3D1'):('caf2',simple('caf2')), (9,'3D1'):('diamant',simple('diamant')), (9,'3D2'):('graphite',simple('graphite'))}
HEX={'hc','hc_tetra','hc_octa','wurtzite','graphite'}

if __name__=='__main__':
    os.makedirs('u3d',exist_ok=True); carte={}
    env=dict(os.environ)  # LD_LIBRARY_PATH et U3D_LIBDIR : voir README
    for k,(nom,f) in PLAN.items():
        o=f(); idtf.ecrire(o,f'u3d/{nom}.idtf')
        r=subprocess.run([idtf.CONV,'-i',f'u3d/{nom}.idtf','-o',f'u3d/{nom}.u3d'],capture_output=True,text=True,env=env)
        R=float(max(np.linalg.norm(x[2],axis=1).max() for x in o))
        carte[k]=(f'u3d/{nom}.u3d',R,(.866,.5,.4) if nom in HEX else (1,.5,.4))
        print(k,nom,r.stdout.strip().split('\n')[-1],os.path.getsize(f'u3d/{nom}.u3d')//1024,'ko R=',round(R))
    remplacer(sys.argv[1],sys.argv[2],carte)
