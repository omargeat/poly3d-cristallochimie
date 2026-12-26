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
- `liens.py` : rend chaque symbole 3D cliquable vers la page de la structure sur le site (liens placés sous les figures 3D : dans Acrobat, un symbole posé sur une figure lance toujours la 3D) (avec l'ancre `#<vue>` qui ouvre
  directement la vue « Poly » correspondante, ex. `cfc.html#cfc_compact`). Lancé à la fin de `build_all.py` ; table `CIBLE`.

## Figures redessinées en vectoriel (`figures/`)

Les figures scannées des anciens manuels sont redessinées au trait, à partir de la géométrie exacte
(rayons réels, mêmes conventions que la 3D) : empilements vus de côté, sphères dures du cfc et du cc,
grande figure des sites du hc, sites du cfc (a et b), CsCl, NaCl, ZnS blende et wurtzite, CaF₂ (deux
représentations), diamant, graphite. En décembre 2026, les dernières figures en image (JPEG ou bitmap) ont aussi été redessinées
à l'identique, pour être nettes partout (aperçu du Mac, navigateurs) : mailles simple et triple du hc (p1), maille cfc et couches A/B/C
(p2), maille cc (p3), prismes des sites du hc (p4), tableau périodique des électronégativités (p10, `figs2.py` et `couleurs_p10.json`).
Il ne reste en image que le QR code de la page 1.

- `scene.py` : petit moteur de dessin (projection cavalière ou orthographique, de l'arrière vers l'avant).
- `figures_poly.py` : une fonction par figure.
- `liste.py` : page, cadre et image remplacée pour chaque figure.
- `compose.py` : supprime les scans du PDF et pose les figures vectorielles à leur place.

## Installer une fois

1. Python 3 avec `pip install numpy pypdf pymupdf matplotlib scikit-image`, et node.
2. Le convertisseur IDTF → U3D, à compiler à partir de <https://github.com/ningfei/u3d> :
   ```sh
   git clone https://github.com/ningfei/u3d && cd u3d && mkdir build && cd build
   cmake .. -DCMAKE_INSTALL_PREFIX=$HOME/u3d-inst -DCMAKE_CXX_FLAGS="-std=gnu++98 -w"   # Linux : installer libjpeg-dev avant
   make -j4 install
   ```
   Il exige la locale `en_US.UTF-8` (Linux : `locale-gen en_US.UTF-8`).

## Refaire le PDF : mode d'emploi

```sh
export IDTF_CONVERTER=$HOME/u3d-inst/bin/IDTFConverter U3D_LIBDIR=$HOME/u3d-inst/lib
cd tools/pdf3d
# 1. figures vectorielles à la place des scans (à partir du PDF d'origine d'Olivier, avec ses figures 3D)
(cd figures && python3 compose.py <PDF d'origine du poly> ../poly_vecto.pdf)
# 2. figures 3D : les 14 d'origine refaites et les 14 nouvelles ajoutées (build_all.py prend poly_vecto.pdf s'il existe)
python3 build_all.py Docs_cours_cristallo_pdf3D.pdf <PDF d'origine du poly>
```

Les modèles intermédiaires sont écrits dans un dossier `u3d/` du dossier courant. Le résultat publié est `pdf/Docs_cours_cristallo_pdf3D.pdf`.

## Cas courants

- **Une structure change sur le site** (`structures.js`) : relancer l'étape 2. Penser aussi aux modèles des boutons
  « Poly » du site : `python3 tools/build-vues.py`, puis augmenter `VUES_VERSION` dans `poly3d.js`.
- **Une figure vectorielle est à retoucher** : sa fonction est dans `figures/figures_poly.py`, son cadre dans `figures/liste.py` ;
  relancer les étapes 1 et 2. Les sphères dures cfc et cc sont calculées par lancer de rayons (`figures/compact_rt.py`).
- **Une page du poly bouge** (texte ajouté, figure déplacée) : mettre à jour les cadres (`liste.py`, `AJOUTS()`, `ECHELLE`,
  `ICONES`, `TEXTES` dans `build_all.py`), relancer, puis **refaire le scanner du site** : il repère les figures par leur place
  sur la page (`pdftoppm -r 72 -gray -png <poly final> pages/p`, puis `NREF=1800 node tools/build-reco.js pages`, et augmenter
  le numéro `?v=` de tous les fichiers du site).
- **Une nouvelle figure 3D** : l'ajouter à `AJOUTS()` (page, cadre en points, modèle dans `nouvelles.py`, vue de départ).
- **Vérifier** : ouvrir le PDF dans Acrobat Reader, cliquer chaque figure et la faire tourner ; comparer les figures
  vectorielles aux anciennes (une page par figure, ancienne à gauche et nouvelle à droite, comme la planche de décembre 2026).
