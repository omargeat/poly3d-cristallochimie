# Poly3D Cristallochimie

Visionneuse 3D des structures cristallines du cours de cristallochimie de L2 (Aix-Marseille Université).
Elle fonctionne dans le navigateur d'un téléphone, d'une tablette ou d'un ordinateur, sans installation.

Site : https://omargeat.github.io/poly3d-cristallochimie/

## Organisation

- `structures.js` : les fiches des structures (réseau, positions, rayons). C'est le seul fichier à modifier pour corriger une valeur.
- `poly3d.js` : le moteur commun (dessin, projections, cotes, gestes). Aucune bibliothèque externe.
- `poly3d.css` : la mise en page commune.
- `index.html` : la page d'accueil, qui liste les fiches.
- `<id>.html` : une page par structure, qui ne contient que le nom de la fiche à afficher.

## Figures du poly

Sur certaines fiches, la ligne « Poly » propose, à côté de la maille, les autres figures 3D du cours :
empilements AB, ABA, ABC, ABCA, tangence a = 2R du hc, couches A, B, C dans le cube cfc, couches du cc, sphères dures cfc et cc,
plan diagonal de CsCl, face de NaCl, petits cubes de F⁻ de CaF₂. Ce sont les mêmes modèles que les figures 3D du PDF du cours.

- `vues/<nom>.glb` : les modèles, produits par `python3 tools/build-vues.py` (à partir de `tools/pdf3d/nouvelles.py`). Augmenter ensuite `VUES_VERSION` dans `poly3d.js`.
- `lib/vues.js` : leur affichage (three.js), chargé seulement quand l'étudiant touche un de ces boutons.
- `vues` dans une fiche de `structures.js` : la liste des boutons (fichier, nom, direction de vue de départ).

## Plans (hkl)

Sur chaque structure, le bouton « Plan (hkl) » affiche un plan réticulaire choisi avec trois indices de Miller (de −3 à 3),
en transparence dans la maille, avec ses points d'intersection avec les axes et les atomes qu'il contient.
« Famille » montre tous les plans parallèles qui traversent la maille, « De face » oriente la vue perpendiculairement au plan.
Pour un indice négatif, l'origine est déplacée au sommet voisin (O′), comme on le fait à la main.
Pour les mailles hexagonales, on garde la notation à trois indices (hkl).

## Scanner une figure du poly

- `scanner.html` et `scanner.js` : la page qui ouvre la caméra ; dès qu'une figure est reconnue, elle ouvre la fiche de la structure (caméra éteinte).
- `reco.js` : la reconnaissance de la page visée (points d'intérêt, appariement, vérification géométrique), sans bibliothèque externe.
- `reco-data.js` : les points de repère des pages du poly, produits par `tools/build-reco.js` à partir du PDF du cours
  (version de décembre 2026 à figures vectorielles : `NREF=1800 node tools/build-reco.js <pages à 72 dpi>`).

## Réalité augmentée du téléphone

Sur téléphone et tablette, le bouton « Voir en réalité augmentée » pose la maille devant l'étudiant, qui tourne autour en se déplaçant.
Le site passe la main à l'outil de réalité augmentée intégré au téléphone : AR Quick Look sur iPhone et iPad ; sur Android, la réalité augmentée tourne dans Chrome (WebXR), par `lib/ar-android.js` et three.js (`lib/three-ar.min.js`, licence MIT). La maille flotte devant le téléphone sans attendre qu'une surface soit repérée ; un doigt la tourne, deux doigts la zooment.
Rien à installer côté étudiant (sur Android, Chrome demande « Services Google Play pour la RA » s'il manque). L'outil de l'application Google (Scene Viewer) n'est pas utilisé : il refuse de s'ouvrir sur certains téléphones (Galaxy S22).

- `ar/<id>.usdz` (iPhone, iPad) et `ar/<id>.glb` (Android) : la maille en vue « Éclaté », 20 cm d'arête (30 cm au plus pour les mailles allongées). Produits par `tools/build-ar.py`.
- `POLY3D_AR` dans `structures.js` : les structures qui ont ce bouton. Pour une nouvelle structure : fabriquer ses deux fichiers, puis ajouter son nom à cette liste.

Pour refaire les fichiers après une modification d'une fiche : `pip install usd-core numpy`, puis `python3 tools/build-ar.py nacl`
(sans argument : toutes les structures). Augmenter ensuite `AR_VERSION` dans `poly3d.js`.

## Numéro de version des fichiers

Les pages appellent leurs fichiers avec un numéro (`poly3d.js?v=22`). Il faut l'augmenter partout à chaque modification,
sinon un téléphone peut garder une ancienne version en mémoire et afficher une page à moitié à jour.

## Ajouter une structure

1. Ajouter une fiche dans `structures.js`.
2. Copier une page existante (par exemple `nacl.html`) sous le nom `<id>.html` et y changer `data-structure`.

## Licences

- **Code** (fichiers `.js`, `.html`, `.css`, `.py`) : licence MIT, voir `LICENSE`.
- **Contenu pédagogique** (fiches des structures dans `structures.js`, modèles 3D du dossier `ar/`) : licence CC BY 4.0, voir `LICENSE-CONTENU.md`.
  Réutilisation libre, à condition de citer « Olivier Margeat, Aix-Marseille Université ».
- `lib/three-ar.min.js` : bibliothèque three.js, licence MIT de ses auteurs (`lib/LICENSE-three`).
