"""Remplace les figures 3D du poly par les modèles du site : pour chaque annotation 3D d'origine,
on crée une annotation neuve au même endroit, avec la même image avant le clic, le nouveau modèle,
la vue de départ du site (rangée aussi dans le modèle comme vue par défaut) et l'outil Toupie."""
import math, uuid, numpy as np
from pypdf import PdfWriter
from pypdf.generic import (DecodedStreamObject, NameObject, ArrayObject, FloatObject, NumberObject,
                           DictionaryObject, TextStringObject, BooleanObject)

N_=NameObject
def vue(R, n=(1,.5,.4), up=(0,0,1)):
    n=np.array(n,float); n/=np.linalg.norm(n); z=-n
    up=np.array(up,float); y=up-up.dot(z)*z; y/=np.linalg.norm(y); x=np.cross(y,z)
    co=R/math.sin(math.radians(15))*1.02; pos=co*n
    return [*x,*y,*z,*pos], co

def dico_vue(R,n,up=(0,0,1)):
    c2w,co=vue(R,n,up)
    return DictionaryObject({
        N_('/Type'):N_('/3DView'), N_('/XN'):TextStringObject('Vue du site'), N_('/IN'):TextStringObject(str(uuid.uuid4())),
        N_('/MS'):N_('/M'), N_('/C2W'):ArrayObject(FloatObject(round(x,6)) for x in c2w), N_('/CO'):FloatObject(round(co,4)),
        N_('/P'):DictionaryObject({N_('/Subtype'):N_('/P'),N_('/FOV'):NumberObject(30),N_('/PS'):N_('/Min')}),
        N_('/BG'):DictionaryObject({N_('/Subtype'):N_('/SC'),N_('/C'):ArrayObject([FloatObject(1)]*3)}),
        N_('/LS'):DictionaryObject({N_('/Type'):N_('/3DLightingScheme'),N_('/Subtype'):N_('/Headlamp')}),
        N_('/RM'):DictionaryObject({N_('/Type'):N_('/3DRenderMode'),N_('/Subtype'):N_('/Solid')})})

def annotation(w, page, rect, f, R, n, up, nm, ap):
    v=w._add_object(dico_vue(R,n,up))
    js=DecodedStreamObject(); js.set_data(b'runtime.setCurrentTool(runtime.TOOL_NAME_SPIN);')
    s=DecodedStreamObject(); s.set_data(open(f,'rb').read())
    s.update({N_('/Type'):N_('/3D'),N_('/Subtype'):N_('/U3D'),N_('/OnInstantiate'):w._add_object(js),
              N_('/VA'):ArrayObject([v]),N_('/DV'):NumberObject(0)})
    return w._add_object(DictionaryObject({N_('/Type'):N_('/Annot'),N_('/Subtype'):N_('/3D'),N_('/Rect'):rect,
        N_('/F'):NumberObject(68),N_('/NM'):TextStringObject(nm),N_('/Contents'):TextStringObject('3D Model'),
        N_('/Border'):ArrayObject([NumberObject(0)]*3),N_('/AP'):ap,N_('/P'):page.indirect_reference,
        N_('/3DD'):w._add_object(s.flate_encode()),N_('/3DV'):v,
        N_('/3DA'):DictionaryObject({N_('/A'):N_('/XA'),N_('/D'):N_('/PC'),N_('/TB'):BooleanObject(False)})}))

def apparence_icone(w, larg, haut):
    """Apparence avant le clic pour une figure nouvelle : transparente (la figure de la page reste visible),
    avec un petit cube gris en bas à gauche pour signaler la 3D."""
    c='q 0.45 g 0.45 G 0.8 w 2 2 m 12 2 l 12 12 l 2 12 l h S 2 12 m 6 16 l 16 16 l 12 12 l S 12 2 m 16 6 l 16 16 l S BT /F1 5 Tf 3.6 5.2 Td (3D) Tj ET Q'
    st=DecodedStreamObject(); st.set_data(c.encode())
    st.update({N_('/Type'):N_('/XObject'),N_('/Subtype'):N_('/Form'),N_('/BBox'):ArrayObject([FloatObject(0),FloatObject(0),FloatObject(larg),FloatObject(haut)]),
        N_('/Resources'):DictionaryObject({N_('/Font'):DictionaryObject({N_('/F1'):DictionaryObject({N_('/Type'):N_('/Font'),N_('/Subtype'):N_('/Type1'),N_('/BaseFont'):N_('/Helvetica-Bold')})})})})
    return DictionaryObject({N_('/N'):w._add_object(st)})

def remplacer(src, dst, carte, ajouts=()):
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
            annots[idx]=annotation(w,page,old['/Rect'],f,R,n,(0,0,1),str(old['/NM']),old['/AP'])
            print('remplacé',k,f)
    for k,(pg,rect,f,R,n,up,nm) in enumerate(ajouts):
        page=w.pages[pg-1]
        if '/Annots' not in page: page[N_('/Annots')]=ArrayObject()
        ap=apparence_icone(w,rect[2]-rect[0],rect[3]-rect[1])
        page['/Annots'].get_object().append(annotation(w,page,ArrayObject(FloatObject(x) for x in rect),f,R,n,up,nm,ap))
        print('ajouté',pg,nm,f)
    # recopie dans un PDF neuf : seuls les objets encore utilisés (donc pas les anciens modèles) sont gardés
    import io
    from pypdf import PdfReader
    tampon=io.BytesIO(); w.write(tampon); tampon.seek(0)
    w2=PdfWriter(); w2.append(PdfReader(tampon)); w2.write(dst)
