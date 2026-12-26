"""Modèles du site (vue éclatée) -> IDTF -> U3D pour PDF 3D. Repère du site (z vers le haut), a = 100."""
import sys, os, subprocess, importlib.util, numpy as np
R=os.environ.get('POLY3D_DEPOT', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # racine du dépôt du cours (pour tools/build-ar.py)
b=None
if os.path.exists(R+'/tools/build-ar.py') and os.path.exists(R+'/structures.js'):   # seulement pour le cours
    spec=importlib.util.spec_from_file_location('b',R+'/tools/build-ar.py'); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
CONV=os.environ.get('IDTF_CONVERTER','/home/claude/ext/u3d-inst/bin/IDTFConverter')   # convertisseur IDTF -> U3D (voir README)
A=100.0
NOMS={'aretes':'Aretes de la maille','liaisons':'Liaisons'}

def propre(t): return t.replace('⁺','+').replace('⁻','-').replace('²','2').replace('³','3')

def objets(S):
    at,li,ar,ray=b.geometrie(S)
    c0=np.mean([c for _,c in at],axis=0); P=lambda p:(np.asarray(p)-c0)*A
    out=[]
    for sp,e in S['especes'].items():
        m=[b.sphere(P(c),ray[sp]*A,20) for s,c in at if s==sp]
        if m: out.append(('Atomes '+e['nom'].replace('⁺','+').replace('⁻','-').replace('²','2'),b.rgb(b.TEINTES[e['teinte']]),*b.fusion(m)))
    if li: out.append(('Liaisons',b.rgb(b.LIAISONS),*b.fusion([b.cylindre(P(at[i][1]),P(at[j][1]),.017*A,16) for i,j in li])))
    out.append(('Aretes de la maille',b.rgb(b.ARETES),*b.fusion([b.cylindre(P(p),P(q),.006*A,8) for p,q in ar])))
    return out

def ecrire(objs,chemin):
    objs=[(propre(o[0]),*o[1:]) for o in objs]
    L=['FILE_FORMAT "IDTF"','FORMAT_VERSION 100','']
    I='1 0 0 0\n0 1 0 0\n0 0 1 0\n0 0 0 1'
    for k,(nom,*_) in enumerate(objs):
        L+=[f'NODE "MODEL" {{\nNODE_NAME "{nom}"\nPARENT_LIST {{\nPARENT_COUNT 1\nPARENT 0 {{\nPARENT_NAME "<NULL>"\nPARENT_TM {{\n{I}\n}}\n}}\n}}\nRESOURCE_NAME "M{k}"\n}}']
    L.append(f'RESOURCE_LIST "MODEL" {{\nRESOURCE_COUNT {len(objs)}')
    for k,(nom,c,V,N,F,*_) in enumerate(objs):
        L.append(f'RESOURCE {k} {{\nRESOURCE_NAME "M{k}"\nMODEL_TYPE "MESH"\nMESH {{\nFACE_COUNT {len(F)}\nMODEL_POSITION_COUNT {len(V)}\nMODEL_NORMAL_COUNT {len(N)}\nMODEL_DIFFUSE_COLOR_COUNT 0\nMODEL_SPECULAR_COLOR_COUNT 0\nMODEL_TEXTURE_COORD_COUNT 0\nMODEL_BONE_COUNT 0\nMODEL_SHADING_COUNT 1\nMODEL_SHADING_DESCRIPTION_LIST {{\nSHADING_DESCRIPTION 0 {{\nTEXTURE_LAYER_COUNT 0\nSHADER_ID 0\n}}\n}}')
        L.append('MESH_FACE_POSITION_LIST {\n'+'\n'.join('%d %d %d'%tuple(t) for t in F)+'\n}')
        L.append('MESH_FACE_NORMAL_LIST {\n'+'\n'.join('%d %d %d'%tuple(t) for t in F)+'\n}')
        L.append('MESH_FACE_SHADING_LIST {\n'+'\n'.join('0' for _ in F)+'\n}')
        L.append('MODEL_POSITION_LIST {\n'+'\n'.join('%.4f %.4f %.4f'%tuple(v) for v in V)+'\n}')
        L.append('MODEL_NORMAL_LIST {\n'+'\n'.join('%.4f %.4f %.4f'%tuple(n) for n in N)+'\n}\n}\n}')
    L.append('}')
    L.append(f'RESOURCE_LIST "SHADER" {{\nRESOURCE_COUNT {len(objs)}')
    for k in range(len(objs)): L.append(f'RESOURCE {k} {{\nRESOURCE_NAME "S{k}"\nSHADER_MATERIAL_NAME "Mat{k}"\nSHADER_ACTIVE_TEXTURE_COUNT 0\n}}')
    L.append('}')
    L.append(f'RESOURCE_LIST "MATERIAL" {{\nRESOURCE_COUNT {len(objs)}')
    for k,(nom,c,*r) in enumerate(objs):
        op=r[3] if len(r)>3 else 1.0
        a=' '.join('%.4f'%(x*.35) for x in c); d=' '.join('%.4f'%x for x in c)
        L.append(f'RESOURCE {k} {{\nRESOURCE_NAME "Mat{k}"\nMATERIAL_AMBIENT {a}\nMATERIAL_DIFFUSE {d}\nMATERIAL_SPECULAR 0.25 0.25 0.25\nMATERIAL_EMISSIVE 0 0 0\nMATERIAL_REFLECTIVITY 0.3\nMATERIAL_OPACITY {op}\n}}')
    L.append('}')
    for k,(nom,*_) in enumerate(objs):
        L.append(f'MODIFIER "SHADING" {{\nMODIFIER_NAME "{nom}"\nPARAMETERS {{\nSHADER_LIST_COUNT 1\nSHADER_LIST_LIST {{\nSHADER_LIST 0 {{\nSHADER_COUNT 1\nSHADER_NAME_LIST {{\nSHADER 0 NAME: "S{k}"\n}}\n}}\n}}\n}}\n}}')
    open(chemin,'w').write('\n'.join(L)+'\n')

if __name__=='__main__':
    S_all=b.fiches()
    for id_ in sys.argv[1:]:
        S=next(s for s in S_all if s['id']==id_); o=objets(S)
        ecrire(o,id_+'.idtf')
        r=subprocess.run([CONV,'-input',id_+'.idtf','-output',id_+'.u3d'],capture_output=True,text=True,cwd=os.environ.get('U3D_LIBDIR') if os.path.isdir(os.environ.get('U3D_LIBDIR','')) else None)
        tout=np.vstack([x[2] for x in o]); print(id_, [x[0] for x in o], os.path.getsize(id_+'.u3d')//1024 if os.path.exists(id_+'.u3d') else r.stdout[-300:]+r.stderr[-300:], 'rayon', round(float(np.linalg.norm(tout,axis=1).max()),1))
