/* Fiches des structures. Pour en ajouter une : copier une fiche, changer les valeurs, créer la page <id>.html.
   Coordonnées réduites dans la maille ; rayons et paramètres a, c en picomètres.
   Maille cubique par défaut ; maille:{type:'hex',c:...} pour une maille hexagonale (a, a, c, 120°).
   Une maille hexagonale a un bouton « Prisme hexagonal » (maille triple), sauf si la fiche définit une autre vue élargie avec etendu:{...}.
   Les rayons de ZnS et CaF₂ sont réduits de 3 à 4 % par rapport aux rayons ioniques tabulés, pour que cation et anion soient tangents.
   libre : vue 3D de départ propre à la fiche (sinon celle de toutes les mailles cubiques ou hexagonales).
   polyedres : centre (un site) ou centres (plusieurs étapes, montrées une par une à chaque clic, avec un compteur sur le bouton ;
     une étape est un centre [x,y,z] ou un groupe de centres [[x,y,z], ...] montrés ensemble).
   vues : boutons « Figures du poly » (modèles vues/<f>.glb faits par tools/build-vues.py ; n = direction de l'observateur, up = haut de l'écran).
   teinte : anion (vert), cation (violet), metal (bleu), carbone (gris). */
(function(){
  // les quatre nœuds du réseau cfc, décalés de (dx,dy,dz)
  function cfc(sp,dx,dy,dz){dx=dx||0;dy=dy||0;dz=dz||0;
    return [[0,0,0],[.5,.5,0],[.5,0,.5],[0,.5,.5]].map(function(p){return [sp,(p[0]+dx)%1,(p[1]+dy)%1,(p[2]+dz)%1];});}

  // page d'accueil : les structures dans l'ordre du poly, regroupées par famille
  window.POLY3D_FAMILLES=[
    {nom:'Structures compactes et pseudo-compactes', ids:['hc','cfc','cc']},
    {nom:'Structures ioniques', ids:['cscl','nacl','zns','wurtzite','caf2']},
    {nom:'Structures covalentes', ids:['diamant','graphite']}
  ];

  // structures qui ont un modèle pour la réalité augmentée du téléphone (fichiers ar/<id>.glb et ar/<id>.usdz, voir tools/build-ar.py)
  window.POLY3D_AR=['cc','cfc','hc','cscl','nacl','zns','wurtzite','caf2','diamant','graphite'];

  window.POLY3D_STRUCTURES=[
    {id:'cc', vues:[{f:'cc_couches',nom:'Couches A et B',n:[0,0,1],up:[0,1,0]},{f:'cc_compact',nom:'Sphères dures',n:[1,.5,.4],up:[0,0,1]}],
     nom:'Cubique centré', formule:'cc', groupe:'Im3̄m',
     resume:'Un atome à chaque sommet et un au centre du cube. Exemple : fer α.',
     a:287, especes:{M:{nom:'Fe',r:124,teinte:'metal'}},
     motif:[['M',0,0,0],['M',.5,.5,.5]],
     liaisons:[['M','M']],
     infos:'Z = 2 · coordinence 8 · compacité 0,68 · tangence selon la diagonale du cube'},

    {id:'cfc', vues:[{f:'empilement_ABCA',nom:'Empilement ABCA',n:[0,-1,0],up:[0,0,1]},{f:'cfc_couches',nom:'Couches A, B, C dans le cube',n:[1,.5,.4],up:[0,0,1]},{f:'cfc_compact',nom:'Sphères dures',n:[1,.5,.4],up:[0,0,1]}],
     nom:'Cubique à faces centrées', formule:'cfc', groupe:'Fm3̄m',
     resume:'Empilement compact ABCABC. Exemple : cuivre.',
     a:362, especes:{M:{nom:'Cu',r:128,teinte:'metal'}},
     motif:cfc('M'),
     polyedres:[{nom:'Site octaédrique',sommets:'M',centres:[[.5,.5,.5],                          // le centre, puis les milieux des 4 arêtes parallèles à x, à y, à z
                 [[.5,0,0],[.5,1,0],[.5,0,1],[.5,1,1]],[[0,.5,0],[1,.5,0],[0,.5,1],[1,.5,1]],[[0,0,.5],[1,0,.5],[0,1,.5],[1,1,.5]]]},
               {nom:'Site tétraédrique',sommets:'M',centres:[[.25,.25,.25],[.75,.25,.25],[.25,.75,.25],[.75,.75,.25],[.25,.25,.75],[.75,.25,.75],[.25,.75,.75],[.75,.75,.75]]}],
     infos:'Z = 4 · coordinence 12 · compacité 0,74 · 4 sites octaédriques, 8 tétraédriques'},

    {id:'hc', vues:[{f:'empilement_ABA',nom:'Empilement ABA',n:[0,-1,0],up:[0,0,1]},{f:'hc_tangence',nom:'Tangence a = 2R',n:[.866,.5,.4],up:[0,0,1]}],
     nom:'Hexagonal compact', formule:'hc', groupe:'P6₃/mmc',
     resume:'Empilement compact ABAB. Exemple : magnésium, avec le rapport c/a idéal.',
     a:321, maille:{type:'hex',c:524}, especes:{M:{nom:'Mg',r:160,teinte:'metal'}},
     motif:[['M',0,0,0],['M',2/3,1/3,.5]],
     polyedres:[{nom:'Site octaédrique',sommets:'M',centres:[[1/3,2/3,.25],[1/3,2/3,.75]]},
               {nom:'Site tétraédrique',sommets:'M',centres:[[2/3,1/3,.125],[2/3,1/3,.875],                   // les 2 sites dans la maille, puis ceux des 4 arêtes verticales, à 3/8 puis à 5/8
                 [[0,0,.375],[1,0,.375],[0,1,.375],[1,1,.375]],[[0,0,.625],[1,0,.625],[0,1,.625],[1,1,.625]]]}],
     infos:'Z = 2 (maille simple) · coordinence 12 · compacité 0,74 · c/a = 1,633'},

    {id:'cscl', vues:[{f:'cscl_plan_diagonal',nom:'Plan diagonal (tangence)',n:[1,-1,0],up:[0,0,1]}],
     nom:'Chlorure de césium', formule:'CsCl', groupe:'Pm3̄m',
     resume:'Réseau cubique simple de Cl⁻, Cs⁺ au centre du cube.',
     a:412, especes:{Cl:{nom:'Cl⁻',r:181,teinte:'anion'},Cs:{nom:'Cs⁺',r:174,teinte:'cation'}},
     motif:[['Cl',0,0,0],['Cs',.5,.5,.5]],
     liaisons:[['Cs','Cl']],
     polyedres:[{nom:'Cube CsCl₈',centre:[.5,.5,.5],sommets:'Cl'}],
     infos:'Z = 1 CsCl par maille · coordinence 8:8'},

    {id:'nacl', vues:[{f:'nacl_plan_face',nom:'Face du cube (tangence)',n:[0,-1,0],up:[0,0,1]}],
     nom:'Chlorure de sodium', formule:'NaCl', groupe:'Fm3̄m',
     resume:'Réseau cfc de Cl⁻, Na⁺ dans tous les sites octaédriques.',
     a:564, especes:{Cl:{nom:'Cl⁻',r:181,teinte:'anion'},Na:{nom:'Na⁺',r:101,teinte:'cation'}},
     motif:cfc('Cl').concat(cfc('Na',.5,.5,.5)),
     liaisons:[['Na','Cl']],
     polyedres:[{nom:'Octaèdre NaCl₆',centre:[.5,.5,.5],sommets:'Cl'}],
     infos:'Z = 4 NaCl par maille · coordinence 6:6'},

    {id:'zns', libre:{n:[.43,-1,.3],up:[0,0,1]}, vues:[{f:'zns_tangence',nom:'Diagonale du cube (tangence)',n:[.43,-1,.3],up:[0,0,1]}],   // vue de départ comme la figure du poly (x à droite, y en profondeur) : mêmes sites Td occupés
     nom:'Sulfure de zinc, blende', formule:'ZnS', groupe:'F4̄3m',
     resume:'Réseau cfc de S²⁻, Zn²⁺ dans un site tétraédrique sur deux.',
     a:541, especes:{S:{nom:'S²⁻',r:177,teinte:'anion'},Zn:{nom:'Zn²⁺',r:57,teinte:'cation'}},
     motif:cfc('S').concat(cfc('Zn',.25,.25,.25)),
     liaisons:[['Zn','S']],
     polyedres:[{nom:'Tétraèdre ZnS₄',centre:[.25,.25,.25],sommets:'S'}],
     infos:'Z = 4 ZnS par maille · coordinence 4:4'},

    {id:'wurtzite', nom:'Sulfure de zinc, wurtzite', formule:'ZnS', groupe:'P6₃mc',
     resume:'Réseau hc de S²⁻, Zn²⁺ dans un site tétraédrique sur deux.',
     a:382, maille:{type:'hex',c:626}, especes:{S:{nom:'S²⁻',r:177,teinte:'anion'},Zn:{nom:'Zn²⁺',r:57,teinte:'cation'}},
     motif:[['S',0,0,0],['S',2/3,1/3,.5],['Zn',0,0,.375],['Zn',2/3,1/3,.875]],
     liaisons:[['Zn','S']],
     polyedres:[{nom:'Tétraèdre ZnS₄',centre:[2/3,1/3,.875],sommets:'S'}],
     infos:'Z = 2 ZnS par maille · coordinence 4:4'},

    {id:'caf2', vues:[{f:'caf2_petits_cubes',nom:'Petits cubes de F⁻',n:[1,.5,.4],up:[0,0,1]}],
     nom:'Fluorine', formule:'CaF₂', groupe:'Fm3̄m',
     resume:'Réseau cfc de Ca²⁺, F⁻ dans tous les sites tétraédriques.',
     a:546, especes:{F:{nom:'F⁻',r:127,teinte:'anion'},Ca:{nom:'Ca²⁺',r:109,teinte:'cation'}},
     motif:cfc('Ca').concat(cfc('F',.25,.25,.25),cfc('F',.75,.75,.75)),
     liaisons:[['Ca','F']],
     polyedres:[{nom:'Tétraèdre FCa₄',centre:[.25,.25,.25],sommets:'Ca'}],
     infos:'Z = 4 CaF₂ par maille · coordinence 8:4'},

    {id:'diamant', nom:'Diamant', formule:'C', groupe:'Fd3̄m',
     resume:'Réseau cfc de carbone, plus un site tétraédrique sur deux occupé par du carbone.',
     a:357, especes:{C:{nom:'C',r:77,teinte:'carbone'}},
     motif:cfc('C').concat(cfc('C',.25,.25,.25)),
     liaisons:[['C','C']],
     polyedres:[{nom:'Tétraèdre CC₄',centre:[.25,.25,.25],sommets:'C'}],
     infos:'Z = 8 · coordinence 4 · compacité 0,34'},

    {id:'graphite', nom:'Graphite', formule:'C', groupe:'P6₃/mmc',
     resume:'Feuillets hexagonaux de carbone empilés ABAB, liés entre eux par des forces de van der Waals.',
     a:246, maille:{type:'hex',c:680}, especes:{C:{nom:'C',r:71,teinte:'carbone'}},
     motif:[['C',0,0,0],['C',1/3,2/3,0],['C',0,0,.5],['C',2/3,1/3,.5]],
     liaisons:[['C','C']],
     etendu:{nom:'Feuillets étendus',hexagone:1.34,aretes:'maille'},
     infos:'Z = 4 · C–C = 142 pm dans le feuillet · 340 pm entre feuillets'}
  ];
})();
