Système de design minimal de Kerentheque, l'application de prêt d'objets entre habitants du quartier. Il vise la confiance, la lisibilité et la bonne humeur : fond sable clair, texte marine très contrasté, un bleu océan pour les actions et une touche de sable doré et de corail, en clin d'œil à Lorient.

## Principes de rédaction

- Tutoyer ou vouvoyer, mais un seul registre dans toute l'application. Par défaut : vouvoiement, ton simple et chaleureux, comme un voisin poli.
- Verbes d'action à l'infinitif sur les boutons : « Emprunter », « Proposer un objet », « Confirmer le retrait ».
- Écrire en phrase normale, majuscule initiale seulement. Pas de capitales intégrales, pas d'emoji décoratif.
- Dire qui, quoi, quand, où : « Prêté par Camille, disponible du 12 au 14 octobre ».
- Un message d'erreur dit ce qui s'est passé et comment s'en sortir : « Cet objet est déjà réservé ces jours-là. Choisissez d'autres dates. »

## Couleur

- Fond de page : `surface`. Cartes et champs : `surface-raised`. Zones en retrait (barre de filtres) : `surface-sunken`.
- Texte : `ink` par défaut, `ink-muted` pour l'aide et les lieux.
- Le bleu `brand` porte les actions : un seul bouton principal par écran (fond `brand`, texte `on-brand`) ; les autres actions sont des boutons secondaires (fond `surface-raised`, bordure 2px `brand`, texte `brand`). Les liens sont en `brand`, soulignés.
- `accent` (sable doré) apporte la joie : bouton d'appel sur un fond `brand` (texte `ink`), vague, repère de progression. `coral` est réservé au décor : vague sous le titre de l'accueil, seconde vague du bandeau. Ni l'un ni l'autre ne s'emploie en texte ou en icône seuls.
- Le bandeau d'accueil est un aplat `brand` avec du texte `on-brand` et deux vagues en bas (`accent` puis `coral`). Une seule zone `brand` pleine par écran.
- Le bloc « soleil » de l'accueil (compteur, prochain palier, bouton « Ajouter un objet ») est un aplat `accent-tint` sans bordure : la zone chaleureuse de la page.
- Quatre teintes de catégorie : `brand-tint` (bleu), `accent-tint` (sable), `coral-tint` (corail) et `lagoon-tint` (vert lagune). Chaque catégorie a sa teinte (tableau dans `icons/README.md`), répétée sur sa vignette, son étiquette et sa pastille de filtre ; deux catégories voisines n'ont pas la même. Icône en `brand`, texte en `ink`. La teinte n'est qu'un repère : le nom de la catégorie est toujours écrit.
- `danger` signale une erreur ou une suppression, toujours avec un mot ou une icône : l'état ne doit jamais reposer sur la couleur seule.
- Bordures : `border` pour les cartes, `border-strong` pour tout contrôle interactif (3:1 minimum).
- Focus clavier : anneau plein de 2px en `brand`, décalé de 2px, visible sur toutes les surfaces.

## Typographie

- Deux familles. `display` (Shantell Sans, une écriture manuscrite mise en caractères, chaleureuse et spontanée) pour les titres : styles `display` (800) et `title` (700), jamais en capitales. `sans` (Atkinson Hyperlegible Next, conçue pour la lisibilité des personnes malvoyantes) pour tout le reste.
- Shantell Sans a un axe d'informalité (`INFM`, de 0 sage à 100 spontanée), fixé à 50 : assez de caractère pour l'accueil et le compteur, assez de tenue pour les écrans sérieux (erreur, suppression). Partout où l'on pose `font-family: var(--font-display)`, poser aussi `font-variation-settings: var(--font-display-variation)`, sinon le titre retombe à 0. Ne jamais mettre `wght` dans ce réglage : la graisse passe par `font-weight`.
- Un `display` par écran, `title` pour les sections, `subtitle` pour le nom d'un objet, `body` pour le texte courant.
- `label` pour les boutons et libellés de champs, `small` pour les métadonnées, `caption` seulement pour du secondaire.
- Texte courant jamais sous 16px dans les champs de saisie (évite le zoom automatique sur mobile).
- Les deux polices sont sous licence SIL Open Font License : libres pour un usage commercial ou public, à servir depuis vos propres fichiers (`fonts/`).
- Shantell Sans est servie en sous-ensemble latin (woff2, couvre le français), tel que Google Fonts le publie : c'est l'URL du bloc `/* latin */` de la feuille CSS que renvoie Google Fonts pour `Shantell Sans`. Un caractère hors de ce sous-ensemble s'affiche dans la police de repli.

## Espacement et formes

- Échelle `space-1` à `space-8`, multiples de 4px. Marge latérale mobile : `space-4`.
- Boutons et champs : `radius-md` (12px), hauteur minimale 44px. Cartes, bandeau et barre de filtres : `radius-lg` (18px), padding `space-4`. Étiquettes : `radius-pill`.
- Chaque objet de la liste porte une vignette carrée de 72px en `radius-lg`, sur la teinte de sa catégorie, avec son icône à 36px. Sous le nom de l'objet, la catégorie est une étiquette `radius-pill` sur la même teinte.
- Motif de la marque : la vague (deux ondulations, bleue et dorée), pour le logo, le bas du bandeau d'accueil et la fin de la jauge de progression.
- Séparer par des filets `border` plutôt que par des ombres ; pas de dégradés.
- Cartes d'objet : filet de 2px `border`, en grille de deux colonnes à partir de 768px. Toute la carte est cliquable, et le nom de l'objet n'est donc pas souligné : la carte suffit à signaler le lien. Dans « Mes objets », où la carte n'est pas cliquable en entier (elle porte les liens Modifier et Supprimer), le nom reste souligné. Au survol, la carte monte de 3px, son filet passe en `brand` et la vignette pivote légèrement ; ces animations sont coupées si l'utilisateur a demandé à réduire les animations.
- Filtre par catégorie : une rangée de pastilles (`radius-pill`, 44px de haut) avec l'icône de la catégorie sur sa teinte, qui défile horizontalement sur mobile. La pastille active est en `ink` avec texte `surface-raised`.

## Accessibilité

- Cibles tactiles de 44px minimum de hauteur.
- Tout texte respecte 4,5:1 sur le fond indiqué dans la note de son token.
- Toute image d'objet a un texte alternatif (« Perceuse sans fil bleue »).

## Logo et icônes

- Pas de logo définitif : le nom de l'application en `title` précédé de la vague (deux ondulations, `brand` et `accent`).
- Un seul jeu d'icônes au trait (dossier `icons/`) : une icône par catégorie d'objet (les 12 catégories du catalogue) et la loupe de recherche. Chaque objet affiche l'icône de sa catégorie dans sa vignette ; tableau des fonds et règles d'usage dans `icons/README.md`.
- Ne pas mélanger avec un autre jeu d'icônes, ni utiliser d'emoji.

## Utilisation dans le code

- Charger `tokens.css` une fois au plus haut niveau de l'application ; il déclare les polices (`fonts/`) et toutes les variables CSS (`var(--brand)`, `var(--space-4)`, `var(--radius-lg)`, `var(--font-display)`…).
- Ne jamais écrire une couleur, une taille ou un rayon en dur : utiliser le token correspondant. Les classes `.display`, `.title`, `.subtitle`, `.body`, `.label`, `.small`, `.caption` appliquent les styles de texte.
- Ne pas charger de framework CSS qui redéfinit les boutons, champs ou arrondis (type Pico) sans les surcharger par les tokens.
- `tokens.json` contient les mêmes valeurs avec leur note d'usage.
- `icons/` contient les icônes SVG des 12 catégories et la loupe ; les utiliser via `<img>` ou en import d'asset, avec les fonds de vignette indiqués dans `icons/README.md`.
