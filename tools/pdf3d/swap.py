"""Remplace les figures 3D du poly par les modèles du site : pour chaque annotation 3D d'origine,
on crée une annotation neuve au même endroit, avec la même image avant le clic, le nouveau modèle,
la vue de départ du site (rangée aussi dans le modèle comme vue par défaut) et l'outil Toupie."""
import os, math, uuid, numpy as np
from pypdf import PdfWriter
from pypdf.generic import (DecodedStreamObject, NameObject, ArrayObject, FloatObject, NumberObject,
                           DictionaryObject, TextStringObject, BooleanObject)

N_=NameObject
def vue(R, n=(1,.5,.4), up=(0,0,1), co=None, decal=(0,0)):
    n=np.array(n,float); n/=np.linalg.norm(n); z=-n
    up=np.array(up,float); y=up-up.dot(z)*z; y/=np.linalg.norm(y); x=np.cross(y,z)
    co=co or R/math.sin(math.radians(15))*1.02; pos=co*n-decal[0]*x-decal[1]*y   # decal : déplace le modèle dans le cadre (unités du modèle)
    return [*x,*y,*z,*pos], co

def dico_vue(R,n,up=(0,0,1),fov=30,co=None,decal=(0,0)):
    c2w,co=vue(R,n,up,co,decal)
    return DictionaryObject({
        N_('/Type'):N_('/3DView'), N_('/XN'):TextStringObject('Vue du site'), N_('/IN'):TextStringObject(str(uuid.uuid4())),
        N_('/MS'):N_('/M'), N_('/C2W'):ArrayObject(FloatObject(round(x,6)) for x in c2w), N_('/CO'):FloatObject(round(co,4)),
        N_('/P'):DictionaryObject({N_('/Subtype'):N_('/P'),N_('/FOV'):NumberObject(fov),N_('/PS'):N_('/Min')}),
        N_('/BG'):DictionaryObject({N_('/Subtype'):N_('/SC'),N_('/C'):ArrayObject([FloatObject(1)]*3)}),
        N_('/LS'):DictionaryObject({N_('/Type'):N_('/3DLightingScheme'),N_('/Subtype'):N_('/Headlamp')}),
        N_('/RM'):DictionaryObject({N_('/Type'):N_('/3DRenderMode'),N_('/Subtype'):N_('/Solid')})})

def annotation(w, page, rect, f, R, n, up, nm, ap, fov=30, co=None, decal=(0,0)):
    v=w._add_object(dico_vue(R,n,up,fov,co,decal))
    js=DecodedStreamObject(); js.set_data(b'runtime.setCurrentTool(runtime.TOOL_NAME_SPIN);')
    s=DecodedStreamObject(); s.set_data(open(f,'rb').read())
    s.update({N_('/Type'):N_('/3D'),N_('/Subtype'):N_('/U3D'),N_('/OnInstantiate'):w._add_object(js),
              N_('/VA'):ArrayObject([v]),N_('/DV'):NumberObject(0)})
    return w._add_object(DictionaryObject({N_('/Type'):N_('/Annot'),N_('/Subtype'):N_('/3D'),N_('/Rect'):rect,
        N_('/F'):NumberObject(68),N_('/NM'):TextStringObject(nm),N_('/Contents'):TextStringObject('3D Model'),
        N_('/Border'):ArrayObject([NumberObject(0)]*3),N_('/AP'):ap,N_('/P'):page.indirect_reference,
        N_('/3DD'):w._add_object(s.flate_encode()),N_('/3DV'):v,
        N_('/3DA'):DictionaryObject({N_('/A'):N_('/XA'),N_('/D'):N_('/PC'),N_('/TB'):BooleanObject(False)})}))

ICONE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'icone_3d.png')
_icone_ref={}
def image_icone(w):
    """Le symbole 3D d'Olivier (livre + maille), repris de son poly, comme image."""
    if id(w) not in _icone_ref:
        from PIL import Image
        im=Image.open(ICONE).convert('RGB')
        st=DecodedStreamObject(); st.set_data(im.tobytes())
        st.update({N_('/Type'):N_('/XObject'),N_('/Subtype'):N_('/Image'),N_('/Width'):NumberObject(im.width),N_('/Height'):NumberObject(im.height),
                   N_('/ColorSpace'):N_('/DeviceRGB'),N_('/BitsPerComponent'):NumberObject(8)})
        _icone_ref[id(w)]=w._add_object(st.flate_encode())
    return _icone_ref[id(w)]

TAILLE_ICONE=22.8
def apparence_vide(w, rect):
    """Apparence avant le clic pour une figure nouvelle : transparente (la figure de la page reste visible)."""
    st=DecodedStreamObject(); st.set_data(b'')
    st.update({N_('/Type'):N_('/XObject'),N_('/Subtype'):N_('/Form'),N_('/BBox'):ArrayObject([FloatObject(0),FloatObject(0),FloatObject(rect[2]-rect[0]),FloatObject(rect[3]-rect[1])])})
    return DictionaryObject({N_('/N'):w._add_object(st)})

def poser_icone(w, page, rect, icone=None):
    """Dessine le symbole 3D dans la page elle-même (hors du cadre 3D, qui garde la taille de la figure),
    en (x, y) — par défaut juste à gauche du coin bas gauche de la figure."""
    x0,y0=rect[0],rect[1]; ix,iy=icone if icone else (x0-TAILLE_ICONE-1,y0+1)
    res=page['/Resources'].get_object() if '/Resources' in page else None
    if res is None: res=DictionaryObject(); page[N_('/Resources')]=res
    if '/XObject' not in res: res[N_('/XObject')]=DictionaryObject()
    xo=res['/XObject'].get_object(); xo[N_('/Ic3D')]=image_icone(w)
    c=page.get_contents(); data=c.get_data()
    data=b'q '+data+f'\nQ q {TAILLE_ICONE} 0 0 {TAILLE_ICONE} {ix:.2f} {iy:.2f} cm /Ic3D Do Q\n'.encode()
    st=DecodedStreamObject(); st.set_data(data); page.replace_contents(st)

def modifier_texte(page, avant, apres):
    """Remplace un morceau du flux de contenu de la page (ex. la matrice d'un texte, pour le déplacer)."""
    c=page.get_contents(); data=c.get_data()
    assert data.count(avant)==1, avant
    st=DecodedStreamObject(); st.set_data(data.replace(avant,apres)); page.replace_contents(st)

# cadres 3D réduits pour laisser hors de la 3D le symbole posé dans la page (page 4 : symbole dans le coin bas droit) : (dx0, dy0, dx1, dy1) en points
RECADRE={(1,'3D1'):(22.5,0,0,0),(2,'3D1'):(29,0,0,0),(3,'3D1'):(0,34,0,0),(5,'3D1'):(0,0,4,6),(5,'3D2'):(0,0,4,0)}   # page 5 : lettres y et z des axes entièrement dans la 3D

def remplacer(src, dst, carte, ajouts=(), textes=(), nouvelles_apparences=()):
    """carte : {(page, NM): (fichier_u3d, rayon, n)} pour les figures 3D existantes ;
    ajouts : [(page, [x0,y0,x1,y1], fichier_u3d, rayon, n, up, nom)] pour les figures nouvelles."""
    w=PdfWriter(clone_from=src)
    for pi,page in enumerate(w.pages):
        annots=page['/Annots'].get_object() if '/Annots' in page else None
        if not annots: continue
        for idx in range(len(annots)):
            old=annots[idx].get_object()
            if old.get('/Subtype')!='/3D': continue
            k=(pi+1,str(old['/NM']))
            if k not in carte: continue
            f,R,n=carte[k]
            cadre=old['/Rect']
            if k in nouvelles_apparences:   # figure redessinée dans la page : apparence transparente + symbole 3D
                rect=[float(x) for x in old['/Rect']]
                pos=nouvelles_apparences.get(k) if isinstance(nouvelles_apparences,dict) else None
                if pos is None:   # symbole dans le coin bas gauche : le cadre 3D commence juste à sa droite, pour que le symbole
                    poser_icone(w,page,rect,(rect[0]+2,rect[1]+2)); rect[0]+=TAILLE_ICONE+3   # reste visible et cliquable une fois la 3D activée
                elif pos is not False: poser_icone(w,page,rect,pos)
                d=RECADRE.get(k)
                if d: rect=[a+b for a,b in zip(rect,d)]
                cadre=ArrayObject(FloatObject(x) for x in rect); ap=apparence_vide(w,rect)
            else: ap=old['/AP']
            annots[idx]=annotation(w,page,cadre,f,R,n,(0,0,1),str(old['/NM']),ap)
            print('remplacé',k,f)
    for pg,avant,apres in textes:
        modifier_texte(w.pages[pg-1],avant,apres); print('texte déplacé page',pg)
    for k,(pg,rect,f,R,n,up,nm,icone,*opt) in enumerate(ajouts):
        opt=opt[0] if opt else {}
        page=w.pages[pg-1]
        if '/Annots' not in page: page[N_('/Annots')]=ArrayObject()
        ap=apparence_vide(w,rect); poser_icone(w,page,rect,icone)
        fov,co,decal=30,None,(0,0)
        if 'pt_par_unite' in opt:   # échelle imposée (ex. pour aligner les couches sur les lettres du poly)
            fov=opt.get('fov',10); demi=min(rect[2]-rect[0],rect[3]-rect[1])/2
            co=demi/(opt['pt_par_unite']*math.tan(math.radians(fov/2)))
            if 'centre' in opt:   # centre voulu du modèle sur la page (points PDF), s'il diffère du centre du cadre
                cx,cy=(rect[0]+rect[2])/2,(rect[1]+rect[3])/2
                decal=((opt['centre'][0]-cx)/opt['pt_par_unite'],(opt['centre'][1]-cy)/opt['pt_par_unite'])
        page['/Annots'].get_object().append(annotation(w,page,ArrayObject(FloatObject(x) for x in rect),f,R,n,up,nm,ap,fov,co,decal))
        print('ajouté',pg,nm,f)
    # recopie dans un PDF neuf : seuls les objets encore utilisés (donc pas les anciens modèles) sont gardés
    import io
    from pypdf import PdfReader
    tampon=io.BytesIO(); w.write(tampon); tampon.seek(0)
    w2=PdfWriter(); w2.append(PdfReader(tampon)); w2.write(dst)
