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

## Plans (hkl)

Sur chaque structure, le bouton « Plan (hkl) » affiche un plan réticulaire choisi avec trois indices de Miller (de −3 à 3),
en transparence dans la maille, avec ses points d'intersection avec les axes et les atomes qu'il contient.
« Famille » montre tous les plans parallèles qui traversent la maille, « De face » oriente la vue perpendiculairement au plan.
Pour un indice négatif, l'origine est déplacée au sommet voisin (O′), comme on le fait à la main.
Pour les mailles hexagonales, on garde la notation à trois indices (hkl).

## Scanner une figure du poly

- `scanner.html` et `scanner.js` : la page qui ouvre la caméra.
- `reco.js` : la reconnaissance de la page visée (points d'intérêt, appariement, vérification géométrique), sans bibliothèque externe.
- `reco-data.js` : les points de repère des pages du poly, produits par `tools/build-reco.js` à partir du PDF du cours.

## Numéro de version des fichiers

Les pages appellent leurs fichiers avec un numéro (`poly3d.js?v=12`). Il faut l'augmenter partout à chaque modification,
sinon un téléphone peut garder une ancienne version en mémoire et afficher une page à moitié à jour.

## Ajouter une structure

1. Ajouter une fiche dans `structures.js`.
2. Copier une page existante (par exemple `nacl.html`) sous le nom `<id>.html` et y changer `data-structure`.
