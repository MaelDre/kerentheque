## 1. Maquette

- [x] 1.1 Capturer l'accueil actuel (ordinateur et mobile) et maquetter les évolutions sur le vrai thème
- [x] 1.2 Faire valider la maquette

## 2. Design system

- [x] 2.1 Ajouter `coral-tint` et `lagoon-tint` à `tokens.css` et `tokens.json`, avec leurs notes de contraste
- [x] 2.2 Mettre à jour DESIGN.md (teintes de catégorie, bloc soleil, pastilles, cartes, corail en décor)
- [x] 2.3 Mettre à jour la table des teintes dans `icons/README.md` (quatre teintes, voisines différentes)

## 3. Code

- [x] 3.1 `category_icons.py` : classes `tint-*` et nouvelle table des teintes
- [x] 3.2 Vignette 72px, étiquette `category_tag.html`, cartes en grille, carte cliquable et survol (avec `prefers-reduced-motion`)
- [x] 3.3 Pastilles de catégorie (`category_chips.html`, vue `category_chips`), catégorie en champ caché dans le formulaire
- [x] 3.4 Bloc soleil dans `home_stats.html` et `site.css`
- [x] 3.5 Vagues corail : sous le titre et dans le bandeau
- [x] 3.6 Arrondi `radius-md` pour le champ de recherche et la liste des quartiers

## 4. Vérification

- [x] 4.1 Adapter les tests existants et en ajouter pour les pastilles, le champ caché et l'alternance des teintes
- [x] 4.2 Vérifier le rendu à 390px et sur ordinateur, sans défilement horizontal
