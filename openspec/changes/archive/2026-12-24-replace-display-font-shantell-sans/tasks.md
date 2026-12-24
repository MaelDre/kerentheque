## 1. Choix de la police

- [x] 1.1 Comparer des polices de titre sur une planche reprenant les écrans de l'application
- [x] 1.2 Faire valider Shantell Sans et sa valeur d'informalité (INFM 50)

## 2. Fichiers de police

- [x] 2.1 Télécharger le sous-ensemble « latin » de Shantell Sans publié par Google Fonts (woff2, 146 Ko) et sa licence OFL (choix et téléchargement validés par Maël)
- [x] 2.2 L'enregistrer sous `docs/design/design-system/fonts/ShantellSans-Variable-latin.woff2`, avec la licence sous `fonts/ShantellSans-OFL.txt`
- [x] 2.3 Supprimer `fonts/Outfit-Variable.ttf`
- [x] 2.4 Comparer les tailles : Shantell Sans 146 Ko (woff2, déjà compressé) contre Outfit 108 Ko brut, 57 Ko compressé en gzip par WhiteNoise

## 3. Design system

- [x] 3.1 `tokens.css` : remplacer le `@font-face` d'Outfit par celui de Shantell Sans (graisses 300 à 800), mettre à jour la pile `--font-display` et ajouter `--font-display-variation: "INFM" 50`
- [x] 3.2 `tokens.css` : appliquer `font-variation-settings: var(--font-display-variation)` à `.display` et `.title`, avec les nouvelles graisses (800 et 700) et approches de lettres (-0,01em et 0)
- [x] 3.3 `tokens.json` : mettre à jour l'entrée de police, la pile `display`, les graisses des styles `display` et `title`, et ajouter la valeur d'informalité
- [x] 3.4 `DESIGN.md` : réécrire la section Typographie (Shantell Sans, pourquoi INFM 50, règle « toujours poser `font-variation-settings` avec `--font-display` »)

## 4. Feuilles de style de l'application

- [x] 4.1 `static/css/theme.css` : appliquer le token de variation à `h1, h2`, passer `h1` à 800 / -0,01em et `h2` à 700 / 0
- [x] 4.2 `static/css/site.css` : appliquer le token de variation au compteur, à son libellé et au titre de carte, et passer le libellé et le titre de carte à 700 / 0
- [x] 4.3 Rechercher toutes les occurrences de `--font-display` et `Outfit` dans le dépôt (hors archives OpenSpec) : chaque usage de la police pose la variation, et il ne reste aucune référence à Outfit

## 5. Vérification

- [x] 5.1 Lancer la suite de tests
- [x] 5.2 Vérifier le rendu de l'accueil (bandeau, compteur), du catalogue, d'une fiche d'objet, de « Supprimer mon compte » et de la page 404, à 360px et sur ordinateur : la police est Shantell Sans en INFM 50, les longs titres ne coupent pas de mot, et il n'y a pas de défilement horizontal
- [x] 5.3 Vérifier dans l'onglet réseau du navigateur que la police est servie depuis `/static/design-system/fonts/` et qu'aucune requête ne part vers un service tiers
