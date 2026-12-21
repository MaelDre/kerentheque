Icônes au trait des 12 catégories d'objets de Kerentheque, plus la loupe de recherche. Format commun : SVG 24 × 24, trait de 2px, bouts et angles arrondis, sans remplissage.

- Chaque icône est un SVG à encre unique : `<img>` ne permet pas de changer sa couleur. Les 12 icônes de catégorie sont tracées en `brand` (`#0d6c93`), la loupe en `ink-muted` (`#4f6272`). Pour une autre couleur, ajouter une copie du fichier, ne pas filtrer l'image.
- Les icônes de catégorie se posent dans une vignette carrée de 72px (`radius-lg`), affichées à 36px, sur la teinte de leur catégorie : `brand-tint`, `accent-tint`, `coral-tint` ou `lagoon-tint`. La même teinte sert de fond à l'étiquette de catégorie des cartes et à la pastille du filtre ; dans la pastille, l'icône est à 20px dans un rond `surface-raised`. Texte alternatif vide (`alt=""`) : le nom de la catégorie est écrit à côté.
- La loupe se pose à 18px à gauche du champ de recherche, sur `surface-raised`.
- Une catégorie inconnue ou nouvelle prend l'icône `autre.svg`. Pour en ajouter une, dessiner dans le même style et choisir une teinte différente de celles de ses voisines dans la liste.

| Catégorie | Fichier | Teinte |
| --- | --- | --- |
| Bricolage | `bricolage.svg` | `accent-tint` |
| Jardinage | `jardinage.svg` | `lagoon-tint` |
| Cuisine | `cuisine.svg` | `coral-tint` |
| Maison | `maison.svg` | `brand-tint` |
| Sport et loisirs | `sport-loisirs.svg` | `lagoon-tint` |
| Camping et plein air | `camping-plein-air.svg` | `accent-tint` |
| Enfants | `enfants.svg` | `coral-tint` |
| Jeux | `jeux.svg` | `brand-tint` |
| Livres et films | `livres-films.svg` | `accent-tint` |
| Électronique | `electronique.svg` | `brand-tint` |
| Fête et réception | `fete-reception.svg` | `coral-tint` |
| Autre | `autre.svg` | `lagoon-tint` |
