/* Poly3D Cristallochimie : « Figures du poly » — modèles 3D des figures du cours qui ne sont pas une maille
   (empilements, couches, sphères dures coupées par la maille, coupes…), identiques aux figures 3D du PDF.
   Fichiers vues/<nom>.glb produits par tools/build-vues.py. Chargé seulement quand l'étudiant touche un de ces boutons.
   Vue sans perspective (comme les projections du site) ; un doigt tourne, deux doigts zooment et pivotent. */
import {WebGLRenderer,Scene,PerspectiveCamera,HemisphereLight,DirectionalLight,Group,Vector3,Quaternion,GLTFLoader} from './three-ar.min.js';

const FOV=2, LOIN=1.12/Math.tan(FOV*Math.PI/360);   // caméra très lointaine à champ étroit : pratiquement sans perspective

export function creer(stage){
  const toile=document.createElement('canvas'); toile.className='vue3d'; toile.setAttribute('aria-label','Figure du poly en trois dimensions');
  stage.appendChild(toile);
  const renderer=new WebGLRenderer({canvas:toile,alpha:true,antialias:true});
  renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
  const scene=new Scene(), camera=new PerspectiveCamera(FOV,1,LOIN-3,LOIN+3);
  camera.position.set(0,0,LOIN); camera.lookAt(0,0,0);
  scene.add(new HemisphereLight(0xffffff,0x8a9099,1.9));
  const lampe=new DirectionalLight(0xffffff,1.5); lampe.position.set(.4,.6,1); scene.add(lampe);   // éclairage fixe par rapport à l'écran
  const pivot=new Group(); scene.add(pivot);
  const cache={}, loader=new GLTFLoader();
  let zoom=1, courant=null, jeton=0;

  function taille(){const w=stage.clientWidth, h=stage.clientHeight; if(!w||!h) return;
    renderer.setSize(w,h,false); camera.aspect=w/h;
    camera.zoom=zoom*Math.min(1,w/h);                 // le modèle (rayon 1) tient dans le plus petit côté
    camera.updateProjectionMatrix(); dessiner();}
  function dessiner(){renderer.render(scene,camera);}
  const ro=window.ResizeObserver?new ResizeObserver(taille):null; if(ro) ro.observe(stage); else window.addEventListener('resize',taille);

  // orientation de départ : n = direction vers l'observateur, up = haut de l'écran, dans le repère du site (z en haut)
  function orienter(n,up){
    const g=p=>new Vector3(p[0],p[2],-p[1]);           // repère du site -> repère du modèle (y en haut)
    const z=g(n).normalize(), y0=g(up), y=y0.sub(z.clone().multiplyScalar(y0.dot(z))).normalize(), x=new Vector3().crossVectors(y,z);
    // rotation qui amène x, y, z sur les axes de l'écran : matrice de lignes x, y, z, convertie en quaternion
    const m=[x.x,x.y,x.z,y.x,y.y,y.z,z.x,z.y,z.z], t=m[0]+m[4]+m[8]; let q;
    if(t>0){const s=.5/Math.sqrt(t+1); q=[(m[7]-m[5])*s,(m[2]-m[6])*s,(m[3]-m[1])*s,.25/s];}
    else if(m[0]>m[4]&&m[0]>m[8]){const s=2*Math.sqrt(1+m[0]-m[4]-m[8]); q=[.25*s,(m[1]+m[3])/s,(m[2]+m[6])/s,(m[7]-m[5])/s];}
    else if(m[4]>m[8]){const s=2*Math.sqrt(1+m[4]-m[0]-m[8]); q=[(m[1]+m[3])/s,.25*s,(m[5]+m[7])/s,(m[2]-m[6])/s];}
    else {const s=2*Math.sqrt(1+m[8]-m[0]-m[4]); q=[(m[2]+m[6])/s,(m[5]+m[7])/s,.25*s,(m[3]-m[1])/s];}
    pivot.quaternion.set(q[0],q[1],q[2],q[3]).normalize();
  }

  function afficher(url,n,up,fin){
    const j=++jeton; toile.hidden=false; zoom=1; orienter(n,up); taille();
    const poser=m=>{ if(j!==jeton) return; if(courant) pivot.remove(courant); courant=m; pivot.add(m); dessiner(); if(fin) fin(true);};
    if(cache[url]) return poser(cache[url]);
    loader.load(url,g=>{cache[url]=g.scene; poser(g.scene);},undefined,()=>{ if(fin) fin(false);});
  }
  function cacher(){jeton++; toile.hidden=true;}

  // gestes, sur cette toile seulement (la maille dessous ne bouge pas)
  const pts=new Map(); let ecart=0, angle=0;
  const deux=()=>[...pts.values()];
  const dist=()=>{const [a,b]=deux(); return Math.hypot(a.x-b.x,a.y-b.y);};
  const ang=()=>{const [a,b]=deux(); return Math.atan2(b.y-a.y,b.x-a.x);};
  const stop=e=>e.stopPropagation();
  toile.addEventListener('pointerdown',e=>{stop(e); pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    try{toile.setPointerCapture(e.pointerId);}catch(_){ } if(pts.size===2){ecart=dist(); angle=ang();}});
  toile.addEventListener('pointermove',e=>{stop(e); const p=pts.get(e.pointerId); if(!p) return;
    const dx=e.clientX-p.x, dy=e.clientY-p.y; p.x=e.clientX; p.y=e.clientY;
    if(pts.size===2){const d=dist(), a=ang(); let da=a-angle; if(da>Math.PI) da-=2*Math.PI; else if(da<-Math.PI) da+=2*Math.PI;
      if(ecart>0){zoom=Math.max(.5,Math.min(5,zoom*d/ecart));
        pivot.quaternion.premultiply(new Quaternion().setFromAxisAngle(new Vector3(0,0,1),-da));} ecart=d; angle=a; taille(); return;}
    if(pts.size!==1||(!dx&&!dy)) return;
    const l=Math.hypot(dx,dy), ax=new Vector3(dy/l,dx/l,0);
    pivot.quaternion.premultiply(new Quaternion().setFromAxisAngle(ax,l*.008)); dessiner();});
  const fin=e=>{stop(e); pts.delete(e.pointerId); ecart=0;};
  toile.addEventListener('pointerup',fin); toile.addEventListener('pointercancel',fin);
  toile.addEventListener('wheel',e=>{e.preventDefault(); e.stopPropagation(); zoom=Math.max(.5,Math.min(5,zoom*Math.exp(-e.deltaY*.0015))); taille();},{passive:false});

  return {afficher,cacher};
}
