"""Remplace les figures 3D du poly par les modèles du site : pour chaque annotation 3D d'origine,
on crée une annotation neuve au même endroit, avec la même image avant le clic, le nouveau modèle,
la vue de départ du site (rangée aussi dans le modèle comme vue par défaut) et l'outil Toupie."""
import math, uuid, numpy as np
from pypdf import PdfWriter
from pypdf.generic import (DecodedStreamObject, NameObject, ArrayObject, FloatObject, NumberObject,
                           DictionaryObject, TextStringObject, BooleanObject)

N_=NameObject
def vue(R, n=(1,.5,.4)):
    n=np.array(n,float); n/=np.linalg.norm(n); z=-n
    up=np.array([0,0,1.]); y=up-up.dot(z)*z; y/=np.linalg.norm(y); x=np.cross(y,z)
    co=R/math.sin(math.radians(15))*1.02; pos=co*n
    return [*x,*y,*z,*pos], co

def dico_vue(R,n):
    c2w,co=vue(R,n)
    return DictionaryObject({
        N_('/Type'):N_('/3DView'), N_('/XN'):TextStringObject('Vue du site'), N_('/IN'):TextStringObject(str(uuid.uuid4())),
        N_('/MS'):N_('/M'), N_('/C2W'):ArrayObject(FloatObject(round(x,6)) for x in c2w), N_('/CO'):FloatObject(round(co,4)),
        N_('/P'):DictionaryObject({N_('/Subtype'):N_('/P'),N_('/FOV'):NumberObject(30),N_('/PS'):N_('/Min')}),
        N_('/BG'):DictionaryObject({N_('/Subtype'):N_('/SC'),N_('/C'):ArrayObject([FloatObject(1)]*3)}),
        N_('/LS'):DictionaryObject({N_('/Type'):N_('/3DLightingScheme'),N_('/Subtype'):N_('/Headlamp')}),
        N_('/RM'):DictionaryObject({N_('/Type'):N_('/3DRenderMode'),N_('/Subtype'):N_('/Solid')})})

def remplacer(src, dst, carte):  # carte: {(page, NM): (fichier_u3d, rayon, n)}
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
            v=w._add_object(dico_vue(R,n))
            js=DecodedStreamObject(); js.set_data(b'runtime.setCurrentTool(runtime.TOOL_NAME_SPIN);')
            s=DecodedStreamObject(); s.set_data(open(f,'rb').read())
            s.update({N_('/Type'):N_('/3D'),N_('/Subtype'):N_('/U3D'),N_('/OnInstantiate'):w._add_object(js),
                      N_('/VA'):ArrayObject([v]),N_('/DV'):NumberObject(0)})
            new=DictionaryObject({N_('/Type'):N_('/Annot'),N_('/Subtype'):N_('/3D'),N_('/Rect'):old['/Rect'],
                N_('/F'):NumberObject(68),N_('/NM'):old['/NM'],N_('/Contents'):TextStringObject('3D Model'),
                N_('/Border'):ArrayObject([NumberObject(0)]*3),N_('/AP'):old['/AP'],N_('/P'):page.indirect_reference,
                N_('/3DD'):w._add_object(s.flate_encode()),N_('/3DV'):v,
                N_('/3DA'):DictionaryObject({N_('/A'):N_('/XA'),N_('/D'):N_('/PC'),N_('/TB'):BooleanObject(False)})})
            annots[idx]=w._add_object(new)
            print('remplacé',k,f)
    # recopie dans un PDF neuf : seuls les objets encore utilisés (donc pas les anciens modèles) sont gardés
    import io
    from pypdf import PdfReader
    tampon=io.BytesIO(); w.write(tampon); tampon.seek(0)
    w2=PdfWriter(); w2.append(PdfReader(tampon)); w2.write(dst)
