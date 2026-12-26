# PDF 3D du poly (Acrobat Reader)

Ces outils refont les figures 3D du poly de cours, celles qu'on active d'un clic dans
Acrobat Reader sur ordinateur, à partir des **mêmes modèles que le site** : atomes,
rayons, couleurs, liaisons et orientation de départ de la vue « Éclaté ».

Le PDF d'origine n'est pas refait. Chacune de ses 14 annotations 3D est recréée de zéro,
au même endroit et avec la même image avant le clic, avec :

- le modèle 3D (U3D), généré à partir de `structures.js` via `tools/build-ar.py` ;
- la vue de départ : orientation du site, champ de vision de 30°, fond blanc, éclairage
  « Headlamp », rendu « Solide » ;
- l'outil par défaut : **Toupie** (Spin), avec l'instruction
  `runtime.setCurrentTool(runtime.TOOL_NAME_SPIN)`. L'outil Rotation d'Acrobat tourne mal
  de haut en bas ;
- la vue de départ rangée aussi dans le modèle comme vue par défaut (`/VA`, `/DV`). Dans
  l'annotation d'origine de gauche de la page 4, Acrobat ignorait la vue de l'annotation et
  plaçait la caméra au milieu des atomes : recréer l'annotation a réglé le problème.

L'image affichée avant le clic, la mise en page et l'activation au clic restent celles du
PDF d'origine.

## Fichiers

- `idtf.py` : écrit un modèle au format texte IDTF. Chaque partie a son nom (atomes de
  chaque espèce, liaisons, arêtes, sites, polyèdres), ce qui permet de la masquer depuis
  l'arborescence du modèle dans Acrobat.
- `build_all.py` : table des 14 figures (page, annotation → modèle). Contient aussi les
  modèles des sites interstitiels des pages 4 et 5, qui n'existent pas sur le site : sites
  tétraédriques en jaune, octaédriques en rouge, polyèdre orange semi-transparent.
- `nouvelles.py` : modèles des figures du poly qui n'avaient pas de 3D : empilements
  compacts AB, ABA, ABC, ABCA (vus de dessus ou de côté), couches A/B de l'empilement cc,
  maille triple du hc, couches A/B/C dans le cube cfc, modèles en sphères dures (cfc et cc
  coupés par la maille, NaCl en sphères entières), coupes planes de CsCl et NaCl, seconde
  représentation de CaF₂. La liste des cadres sur les pages est dans `AJOUTS()` de
  `build_all.py`. Ces figures ont, avant le clic, une apparence transparente avec un petit cube
  « 3D » en bas à gauche.
- `swap.py` : remplace les modèles et les vues dans le PDF (bibliothèque pypdf).

## Figures redessinées en vectoriel (`figures/`)

Les figures scannées des anciens manuels sont redessinées au trait, à partir de la géométrie exacte
(rayons réels, mêmes conventions que la 3D) : empilements vus de côté, sphères dures du cfc et du cc,
grande figure des sites du hc, sites du cfc (a et b), CsCl, NaCl, ZnS blende et wurtzite, CaF₂ (deux
représentations), diamant, graphite. Les figures qu'Olivier a faites lui-même ne sont pas touchées.

- `scene.py` : petit moteur de dessin (projection cavalière ou orthographique, de l'arrière vers l'avant).
- `figures_poly.py` : une fonction par figure.
- `liste.py` : page, cadre et image remplacée pour chaque figure.
- `compose.py` : supprime les scans du PDF et pose les figures vectorielles à leur place.

## Refaire le PDF

Il faut le convertisseur IDTF → U3D, à compiler une fois à partir de
<https://github.com/ningfei/u3d> (CMake ; ajouter `-DCMAKE_CXX_FLAGS="-std=gnu++98 -w"`
et installer `libjpeg-dev` sous Linux). Il exige la locale `en_US.UTF-8`.

```sh
export IDTF_CONVERTER=/chemin/u3d-inst/bin/IDTFConverter
export LD_LIBRARY_PATH=/chemin/u3d-inst/lib U3D_LIBDIR=/chemin/u3d-inst/lib
cd tools/pdf3d/figures && python3 compose.py ../../../Docs_cours_cristallo_pdf3D_1.pdf poly_vecto.pdf && cd -
python3 tools/pdf3d/build_all.py tools/pdf3d/figures/poly_vecto.pdf poly_refait.pdf
```

Les modèles intermédiaires sont écrits dans un dossier `u3d/` du dossier courant.

Si une structure change sur le site, relancer simplement la commande. Pour une nouvelle
figure 3D dans le PDF, l'ajouter à la table `PLAN` de `build_all.py`, avec le numéro de
page et le nom de l'annotation (`3D1`, `3D2`…).
