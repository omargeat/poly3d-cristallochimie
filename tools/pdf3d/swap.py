"""Remplace les modèles U3D des annotations 3D du poly par ceux du site, avec la vue de départ du site."""
import sys, math, numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject, ArrayObject, FloatObject, DictionaryObject

def vue(R, n=(1,.5,.4)):
    n=np.array(n,float); n/=np.linalg.norm(n); z=-n
    up=np.array([0,0,1.]); y=up-up.dot(z)*z; y/=np.linalg.norm(y); x=np.cross(y,z)
    co=R/math.sin(math.radians(15))*1.02; pos=co*n
    return [*x,*y,*z,*pos], co

def remplacer(src, dst, carte):  # carte: {(page, NM): (fichier_u3d, rayon, n)}
    w=PdfWriter(clone_from=src)
    for pi,page in enumerate(w.pages):
        for a in page.get('/Annots',[]):
            a=a.get_object()
            if a.get('/Subtype')!='/3D': continue
            k=(pi+1,str(a['/NM']))
            if k not in carte: continue
            f,R,n=carte[k]
            s=DecodedStreamObject(); s.set_data(open(f,'rb').read())
            s[NameObject('/Type')]=NameObject('/3D'); s[NameObject('/Subtype')]=NameObject('/U3D')
            js=DecodedStreamObject(); js.set_data(b'runtime.setCurrentTool(runtime.TOOL_NAME_SPIN);')
            s[NameObject('/OnInstantiate')]=w._add_object(js)
            s=s.flate_encode()
            a[NameObject('/3DD')]=w._add_object(s)
            v=a['/3DV'].get_object(); c2w,co=vue(R,n)
            v[NameObject('/C2W')]=ArrayObject(FloatObject(round(x,6)) for x in c2w)
            v[NameObject('/CO')]=FloatObject(round(co,4))
            v[NameObject('/RM')]=DictionaryObject({NameObject('/Type'):NameObject('/3DRenderMode'),NameObject('/Subtype'):NameObject('/Solid')})
            print('remplacé',k,f)
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    w.write(dst)
