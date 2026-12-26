"""Modèles des figures du poly qui n'avaient pas de 3D : empilements compacts, maille triple du hc,
couches du cfc, modèles en sphères dures (coupées par la maille) et seconde représentation de CaF2."""
import math, numpy as np
from idtf import b, A
from build_all import fiche, base, polyedre

COUCHE={'A':'#4f7fb8','B':'#e08a3c','C':'#3fa063'}
S3=math.sqrt(3)
def sph(c,r,n=24): return b.sphere(np.asarray(c,float)*A,r*A,n)
def cyl(p,q,r,n=10): return b.cylindre(np.asarray(p,float)*A,np.asarray(q,float)*A,r*A,n)
def groupe(nom,coul,morceaux,op=None):
    t=(nom,b.rgb(coul),*b.fusion(morceaux)); return t+(op,) if op else t
def centrer(objs):
    # boîte des seuls sommets utilisés par des faces (les sphères coupées gardent des sommets inutilisés)
    allv=np.vstack([o[2][np.unique(o[4])] for o in objs]); c=(allv.min(0)+allv.max(0))/2
    return [(o[0],o[1],o[2]-c,*o[3:]) for o in objs]

# ---------- empilements compacts (sphères jointives de diamètre 1) ----------
def couche_A():  return [(0,0)]+[(math.cos(k*math.pi/3),math.sin(k*math.pi/3)) for k in range(6)]
def creux(ang0): return [(math.cos(math.radians(ang0+120*k))/S3, math.sin(math.radians(ang0+120*k))/S3) for k in range(3)]
H=math.sqrt(2/3)
def empilement(seq):
    pos={'A':couche_A(),'B':creux(30),'C':creux(90)}
    out=[]
    for i,L in enumerate(seq):
        out.append(groupe(f'Couche {L} (plan {i+1})',COUCHE[L],[sph((x,y,i*H),.5) for x,y in pos[L]]))
    return centrer(out)

# ---------- maille triple du hc (prisme hexagonal) ----------
def maille_triple():
    S=fiche('hc'); ca=S['maille']['c']/S['a']; r=b.geometrie(S)[3][next(iter(S['especes']))]
    hexa=[(0,0)]+[(math.cos(k*math.pi/3),math.sin(k*math.pi/3)) for k in range(6)]
    Bs=[(math.cos(math.radians(30+120*k))/S3, math.sin(math.radians(30+120*k))/S3) for k in range(3)]
    A_=[sph((x,y,z),r) for x,y in hexa for z in (0,ca)]; B_=[sph((x,y,ca/2),r) for x,y in Bs]
    v=[(math.cos(k*math.pi/3),math.sin(k*math.pi/3)) for k in range(6)]
    prisme=[cyl((*v[k],z),(*v[(k+1)%6],z),.006) for k in range(6) for z in (0,ca)]+[cyl((*p,0),(*p,ca),.006) for p in v]
    m=[(0,0),(1,0),(.5,S3/2),(-.5,S3/2)]
    simple=[cyl((*m[k],z),(*m[(k+1)%4],z),.016) for k in range(4) for z in (0,ca)]+[cyl((*p,0),(*p,ca),.016) for p in m]
    teinte=b.TEINTES[S['especes'][next(iter(S['especes']))]['teinte']]
    return centrer([groupe('Atomes couche A',COUCHE['A'],A_),groupe('Atomes couche B',COUCHE['B'],B_),
                    groupe('Prisme hexagonal (maille triple)',b.ARETES,prisme),groupe('Maille simple',b.ARETES,simple)])

# ---------- couches A, B, C dans le cube cfc ----------
def cube_aretes(r=.006,L=1.0):
    P=[(i,j,k) for i in (0,L) for j in (0,L) for k in (0,L)]
    return [cyl(p,q,r) for p in P for q in P if sum(abs(np.subtract(p,q)))==L and p<q]
def cfc_couches():
    pos=[(x,y,z) for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1) if (x+y+z)%1==0 and sorted((x,y,z)).count(.5) in (0,2)]
    nomL={0:'A',1:'B',2:'C',3:'A'}; grp={'A':[],'B':[],'C':[]}
    for p in pos: grp[nomL[int(round(sum(p)))]].append(sph(p,.085))
    out=[groupe(f'Atomes couche {L}',COUCHE[L],m) for L,m in grp.items()]
    out.append(groupe('Aretes de la maille',b.ARETES,cube_aretes()))
    out.append(groupe('Diagonale [111]',b.ARETES,[cyl((0,0,0),(1,1,1),.004)]))
    P=lambda p:np.asarray(p,float)*A
    for nom,tri in (('Plan couche B',[(1,0,0),(0,1,0),(0,0,1)]),('Plan couche C',[(1,1,0),(1,0,1),(0,1,1)])):
        V=np.array([P(p) for p in tri]); n=np.cross(V[1]-V[0],V[2]-V[0]); n/=np.linalg.norm(n)
        out.append((nom,b.rgb(COUCHE[nom[-1]]),np.vstack([V,V]),np.array([n]*3+[-n]*3),np.array([[0,1,2],[3,5,4]]),.35))
        out.append(groupe(nom+' (contour)',COUCHE[nom[-1]],[cyl(tri[k],tri[(k+1)%3],.009) for k in range(3)]))
    return centrer(out)

# ---------- sphères dures coupées par la maille ----------
def sphere_coupee(c,r,n=40):
    V,N,F=b.sphere(np.asarray(c,float)*A,r*A,n); e=1e-6*A
    garde=[t for t in F if all(-e<=x<=A+e for x in V[t].mean(0))]
    morceaux=[(V,N,np.array(garde))] if garde else []
    for ax in range(3):
        for s in (0,1):
            d=abs(c[ax]-s)
            if d>=r: continue
            rho=math.sqrt(r*r-d*d); u,v=[k for k in range(3) if k!=ax]
            nr=np.zeros(3); nr[ax]=1 if s else -1
            R_,T_=8,96; pts=[]; tris=[]
            for i in range(R_+1):
                for j in range(T_):
                    p=np.zeros(3); p[ax]=s; rr=rho*i/R_; t=2*math.pi*j/T_
                    p[u]=c[u]+rr*math.cos(t); p[v]=c[v]+rr*math.sin(t); pts.append(p*A)
            for i in range(R_):
                for j in range(T_):
                    a0,a1=i*T_+j,i*T_+(j+1)%T_; b0,b1=a0+T_,a1+T_
                    for t in ((a0,b0,a1),(a1,b0,b1)):
                        m=np.mean([pts[k] for k in t],0)
                        if all(-e<=m[k]<=A+e for k in (u,v)):
                            # sens des sommets accordé à la normale sortante (Acrobat n'affiche que la face avant)
                            g=np.cross(pts[t[1]]-pts[t[0]],pts[t[2]]-pts[t[0]])
                            tris.append(t if g.dot(nr)>0 else (t[0],t[2],t[1]))
            if tris: morceaux.append((np.array(pts),np.array([nr]*len(pts)),np.array(tris)))
    return morceaux
def compact(especes, coupe=True):  # especes: [(nom, couleur, rayon, positions)] ; coupe : sphères coupées par la maille
    out=[]
    for nom,coul,r,pos in especes:
        m=[x for p in pos for x in sphere_coupee(p,r)] if coupe else [sph(p,r,32) for p in pos]
        out.append(groupe(nom,coul,m))
    out.append(groupe('Aretes de la maille',b.ARETES,cube_aretes(.005)))
    return centrer(out)
def coins(): return [(x,y,z) for x in (0,1) for y in (0,1) for z in (0,1)]
def faces(): return [p for p in [(x,y,z) for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1)] if sorted(p).count(.5)==2]
def aretes_mil(): return [p for p in [(x,y,z) for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1)] if sorted(p).count(.5)==1]
def ion(S,sp):
    e=S['especes'][sp]; return e['nom'], b.TEINTES[e['teinte']], e['r']/S['a']
def cfc_compact(): return compact([('Atomes',b.TEINTES['metal'],math.sqrt(2)/4,coins()+faces())])
def cc_compact():  return compact([('Atomes',b.TEINTES['metal'],S3/4,coins()+[(.5,.5,.5)])])
def nacl_compact():
    S=fiche('nacl'); (n1,c1,r1),(n2,c2,r2)=ion(S,'Cl'),ion(S,'Na')
    return compact([('Ions '+n1,c1,r1,coins()+faces()),('Ions '+n2,c2,r2,aretes_mil()+[(.5,.5,.5)])],coupe=False)  # comme les figures du poly
def cscl_compact():
    S=fiche('cscl'); sps=list(S['especes'])
    ions={sp:ion(S,sp) for sp in sps}; cl=[sp for sp in sps if sp.startswith('Cl')][0]; cs=[sp for sp in sps if sp!=cl][0]
    # r Cs + r Cl = a*sqrt(3)/2 au contact : on garde le rapport des rayons du site
    k=(S3/2)/(ions[cl][2]+ions[cs][2])
    return compact([('Ions '+ions[cl][0],ions[cl][1],ions[cl][2]*k,coins()),('Ions '+ions[cs][0],ions[cs][1],ions[cs][2]*k,[(.5,.5,.5)])],coupe=False)

# ---------- couches A et B de l'empilement cc (cubique centré) ----------
def cc_couches():
    r=S3/4
    Aa=[sph((x,y,0),r) for x in (0,1,2) for y in (0,1,2)]; Bb=[sph((x+.5,y+.5,.5),r) for x in (0,1) for y in (0,1)]
    return centrer([groupe('Couche A',COUCHE['A'],Aa),groupe('Couche B',COUCHE['B'],Bb)])

# ---------- CaF2, seconde représentation (cube des F-, Ca2+ au centre d'un petit cube sur deux) ----------
def caf2_cubes():
    S=fiche('caf2'); sps=list(S['especes']); f=[s for s in sps if s.startswith('F')][0]; ca=[s for s in sps if s!=f][0]
    ray=b.geometrie(S)[3]
    F=[(x,y,z) for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1)]
    C=[(.25,.25,.25),(.75,.75,.25),(.75,.25,.75),(.25,.75,.75)]
    grille=[cyl(p,q,.006) for p in F for q in F if p<q and abs(sum(abs(np.subtract(p,q)))-.5)<1e-9]
    li=[cyl(c,p,.012) for c in C for p in F if abs(np.linalg.norm(np.subtract(c,p))-S3/4)<1e-9]
    ef,ec=S['especes'][f],S['especes'][ca]
    out=[groupe('Ions '+ef['nom'],b.TEINTES[ef['teinte']],[sph(p,ray[f]) for p in F]),
         groupe('Ions '+ec['nom'],b.TEINTES[ec['teinte']],[sph(p,ray[ca]) for p in C]),
         groupe('Petits cubes des '+ef['nom'],b.ARETES,grille), groupe('Liaisons',b.LIAISONS,li)]
    P=lambda p:np.asarray(p,float)
    out+=polyedre('Tetraedre des Ca',[P(p)*1.0 for p in C],lambda p:np.asarray(p)*A,opac=.25)
    return centrer(out)

# ---------- coupes planes (figures 2D du poly) : seulement les ions du plan, et le cadre ----------
def plan(especes, cadre, fantomes=()):
    """especes : ions du plan, opaques ; fantomes : les autres ions de la maille, très transparents."""
    out=[groupe(nom,coul,[sph(p,r,32) for p in pos]) for nom,coul,r,pos in especes]
    out+=[groupe(nom+' (hors du plan)',coul,[sph(p,r,32) for p in pos],op=.15) for nom,coul,r,pos in fantomes if pos]
    out.append(groupe('Cadre',b.ARETES,[cyl(cadre[k],cadre[(k+1)%len(cadre)],.008) for k in range(len(cadre))]))
    return centrer(out)
def cscl_plan_diagonal():
    S=fiche('cscl'); sps=list(S['especes']); cl=[sp for sp in sps if sp.startswith('Cl')][0]; cs=[sp for sp in sps if sp!=cl][0]
    i1,i2=ion(S,cl),ion(S,cs); k=(S3/2)/(i1[2]+i2[2])
    return plan([('Ions '+i1[0],i1[1],i1[2]*k,[(0,0,0),(1,1,0),(0,0,1),(1,1,1)]),('Ions '+i2[0],i2[1],i2[2]*k,[(.5,.5,.5)])],
                [(0,0,0),(1,1,0),(1,1,1),(0,0,1)],
                fantomes=[('Ions '+i1[0],i1[1],i1[2]*k,[(1,0,0),(0,1,0),(1,0,1),(0,1,1)])])
def nacl_plan_face():
    S=fiche('nacl'); (n1,c1,r1),(n2,c2,r2)=ion(S,'Cl'),ion(S,'Na')
    hors=lambda L:[p for p in L if abs(p[1])>1e-9]
    return plan([('Ions '+n1,c1,r1,[(0,0,0),(1,0,0),(0,0,1),(1,0,1),(.5,0,.5)]),('Ions '+n2,c2,r2,[(.5,0,0),(.5,0,1),(0,0,.5),(1,0,.5)])],
                [(0,0,0),(1,0,0),(1,0,1),(0,0,1)],
                fantomes=[('Ions '+n1,c1,r1,hors(coins()+faces())),('Ions '+n2,c2,r2,hors(aretes_mil()+[(.5,.5,.5)]))])

def zns_tangence():
    """ZnS blende : le contact anion-cation le long de la diagonale du cube (r(S) + r(Zn) = a√3/4) ; les autres ions très transparents."""
    S=fiche('zns'); (n1,c1,r1),(n2,c2,r2)=ion(S,'S'),ion(S,'Zn'); k=(S3/4)/(r1+r2)
    zn=[(.25,.25,.25),(.75,.75,.25),(.75,.25,.75),(.25,.75,.75)]
    out=[groupe('Ion '+n1+' en contact',c1,[sph((0,0,0),r1*k,32)]),groupe('Ion '+n2+' en contact',c2,[sph(zn[0],r2*k,32)]),
         groupe('Ions '+n1+' (autres)',c1,[sph(p,r1*k,32) for p in coins()+faces() if p!=(0,0,0)],op=.15),
         groupe('Ions '+n2+' (autres)',c2,[sph(p,r2*k,32) for p in zn[1:]],op=.15),
         groupe('Cadre',b.ARETES,[cyl(p,q,.008) for p in coins() for q in coins() if sum(abs(np.subtract(p,q)))==1 and p<q]),
         groupe('Grande diagonale a√3 (pointillés)',b.ARETES,[cyl(np.ones(3)*t,np.ones(3)*min(t+.035,1),.006) for t in np.arange(0,1,.06)])]
    return centrer(out)

# ---------- sphères dures coupées par une maille quelconque (parallélépipède) ----------
def sphere_coupee_maille(c, r, M, n=40, nr_=8, nt=96):
    """Sphère de centre c (cartésien, unité a) et rayon r, coupée par la maille de vecteurs colonnes M ;
    les coupes sont bouchées par des disques plats, orientés vers l'extérieur."""
    Mi=np.linalg.inv(M); c=np.asarray(c,float); e=1e-6
    V,N,F=b.sphere(c*A,r*A,n)
    frac=lambda P:(Mi@(np.asarray(P)/A).T).T
    garde=[t for t in F if np.all((-e<=frac(V[t].mean(0)[None])[0])&(frac(V[t].mean(0)[None])[0]<=1+e))]
    morceaux=[(V,N,np.array(garde))] if garde else []
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]; nrm=np.cross(M[:,o[0]],M[:,o[1]]); nrm/=np.linalg.norm(nrm)
        if nrm.dot(M[:,ax])<0: nrm=-nrm          # normale dirigée vers les fractions croissantes de l'axe
        for s in (0,1):
            p0=M[:,ax]*s; d=(c-p0).dot(nrm)
            if abs(d)>=r: continue
            rho=math.sqrt(r*r-d*d); cc=c-d*nrm; out=nrm if s else -nrm
            u=M[:,o[0]]/np.linalg.norm(M[:,o[0]]); v=np.cross(nrm,u)
            pts=[(cc+rho*i/nr_*(math.cos(2*math.pi*j/nt)*u+math.sin(2*math.pi*j/nt)*v))*A for i in range(nr_+1) for j in range(nt)]
            pts=np.array(pts); tris=[]
            for i in range(nr_):
                for j in range(nt):
                    a0,a1=i*nt+j,i*nt+(j+1)%nt; b0,b1=a0+nt,a1+nt
                    for t in ((a0,b0,a1),(a1,b0,b1)):
                        f=frac(pts[list(t)].mean(0)[None])[0]
                        if all(-e<=f[k]<=1+e for k in o):
                            g=np.cross(pts[t[1]]-pts[t[0]],pts[t[2]]-pts[t[0]])
                            tris.append(t if g.dot(out)>0 else (t[0],t[2],t[1]))
            if tris: morceaux.append((pts,np.array([out]*len(pts)),np.array(tris)))
    return morceaux

def hc_tangence():
    """Maille hc à 8 sommets pour montrer a = 2R : sphères entières et opaques de rayon R = a/2.
    Chaque base est un losange formé de deux triangles équilatéraux d'atomes tangents (côtés et petite diagonale = a = 2R) ;
    l'atome B touche les trois atomes du dessous et les trois du dessus. Un point noir marque chaque contact."""
    ca=math.sqrt(8/3); M=np.array([[1,0,0],[-.5,S3/2,0],[0,0,ca]]).T      # colonnes : a1, a2, c
    cart=lambda f:M@np.asarray(f,float)
    F=[(i,j,k) for i in (0,1) for j in (0,1) for k in (0,1)]
    aretes=[(p,q) for p in F for q in F if p<q and sum(abs(np.subtract(p,q)))==1]
    contacts=[(p,q) for p,q in aretes if p[2]==q[2]]+[((0,0,k),(1,1,k)) for k in (0,1)]     # côtés + petite diagonale des bases
    Bf=(2/3,1/3,1/2); contacts+=[(Bf,(i,j,k)) for k in (0,1) for i,j in ((0,0),(1,0),(1,1))]
    out=[groupe('Atomes couche A',COUCHE['A'],[sph(cart(p),.5,40) for p in F]),
         groupe('Atome couche B',COUCHE['B'],[sph(cart(Bf),.5,40)]),
         groupe('Aretes de la maille',b.ARETES,[cyl(cart(p),cart(q),.008) for p,q in aretes]),
         groupe('Points de contact','#111111',[sph((cart(p)+cart(q))/2,.04,16) for p,q in contacts])]
    return centrer(out)
