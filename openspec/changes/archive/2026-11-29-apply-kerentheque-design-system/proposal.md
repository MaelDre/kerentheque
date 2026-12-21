## Why

Le design system actuel est une base neutre (nom de travail « Prêt commun », vert unique, aucun logo ni icône). Une nouvelle version propre à Kerentheque a été préparée (`_elements_de_travail/kerentheque-design-system/`). Elle reprend l'identité de Lorient (bleu océan, sable doré, corail), ajoute un motif de marque (la vague) et un jeu d'icônes par catégorie. L'objectif est de l'appliquer à toute l'application sans perdre les garanties d'accessibilité déjà en place : contrastes, focus, cibles tactiles et état jamais porté par la seule couleur.

## What Changes

- Remplacer `design-system/` (tokens.css, tokens.json, DESIGN.md) par la nouvelle version. Les couleurs passent du vert au bleu océan, le fond devient sable clair, les arrondis sont plus généreux (6/12/18px). Trois nouveaux tokens : `accent-tint`, `coral` et la nouvelle valeur d'`accent`. Les polices restent les mêmes.
- Ajouter le dossier `design-system/icons/` : 12 icônes de catégorie et la loupe de recherche.
- Boutons secondaires : le fond reste `surface-raised`, mais ils prennent une bordure de 2px et un texte en `brand`, au lieu de la bordure `border-strong` et du texte `ink`. Les liens restent en `brand` et sont soulignés.
- Logo : le nom « Kerentheque » de l'en-tête est précédé de la vague (deux ondulations, `brand` et `accent`).
- Catalogue et « Mes objets » : chaque objet de la liste affiche une vignette carrée de 64px avec l'icône de sa catégorie, sur un fond `brand-tint` ou `accent-tint`.
- Recherche du catalogue : une loupe s'affiche à gauche du champ texte.
- **BREAKING (spec)** : le bandeau de présentation de l'accueil devient un aplat `brand`. Il garde le texte en `on-brand` et reçoit une vague `accent` en bas. Son bouton « Découvrir le projet » devient un bouton d'appel doré (`accent`, texte `ink`). Les règles actuelles « sans image » et « bouton secondaire » sont donc remplacées.
- Jauge du prochain palier : remplissage `brand` sur fond `brand-tint`, terminée par la vague.
- Ajuster `theme.css` (le pont entre les tokens et Pico) et `site.css` pour n'utiliser que les nouveaux tokens.

## Capabilities

### New Capabilities

_Aucune._

### Modified Capabilities

- `ui-foundation` : l'identité visuelle commune inclut désormais le logo-vague et un jeu d'icônes unique. Le style des actions secondaires est précisé (bordure et texte `brand`). La hiérarchie des actions admet un « bouton d'appel » doré, réservé aux zones `brand`, et limite chaque écran à une seule zone `brand` pleine.
- `catalog` : chaque objet de la liste affiche l'icône de sa catégorie dans une vignette, avec une icône par défaut pour une catégorie inconnue. Le champ de recherche affiche une loupe.
- `project-presentation` : le bandeau de l'accueil devient un aplat de la couleur principale, avec une vague décorative et un bouton d'appel doré. La règle « sans image » ne vise plus que les photos et illustrations, pas les motifs de marque. Le scénario de hiérarchie des actions de l'accueil est corrigé : depuis l'ajout du compteur, l'action principale est « Ajouter un objet ».

## Impact

- **Fichiers** : `design-system/*` (remplacés, plus `icons/`), `static/css/theme.css`, `static/css/site.css`, `templates/base.html`, `items/templates/items/{catalog,item_card,home_stats,mine}.html`. Un nouveau filtre de gabarit associe une catégorie à son icône et à son fond (`items/templatetags/`).
- **Tests** : `config/tests.py` vérifie aujourd'hui que le bouton du bandeau porte la classe `secondary` : ce test est à adapter. Il faut aussi ajouter des tests pour l'association catégorie → icône et pour la présence des vignettes.
- **Données** : aucune migration. Les icônes sont associées aux 12 catégories par leur nom, et une catégorie ajoutée plus tard depuis l'admin prend `autre.svg`.
- **Dépendances** : aucune nouvelle dépendance. La vague est un SVG en ligne, les icônes sont des fichiers statiques servis par l'application.
- **Déploiement** : rien de particulier. `collectstatic` récupère les nouveaux fichiers au build Railway.
