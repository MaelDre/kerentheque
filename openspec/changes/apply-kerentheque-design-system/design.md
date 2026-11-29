## Context

- Le design system vit dans `design-system/` et il est servi tel quel sous `static/design-system/` (`STATICFILES_DIRS`, source unique). `base.html` charge `tokens.css`, puis Pico, puis `theme.css` (le pont entre les tokens et les variables `--pico-*`), puis `site.css` (les composants Kerentheque).
- Pico définit lui-même les boutons, les champs, la barre de progression et **une loupe** sur les `input[type=search]`. Le champ `q` du catalogue est un `SearchInput` : Pico y dessine déjà une icône, qui ne vient pas du jeu d'icônes du design system.
- Les catégories sont des lignes en base (`Category` : `name`, `position`, `is_active`). Les 12 catégories d'origine sont créées par la migration `0002`, et l'admin peut en ajouter d'autres.
- Les fichiers statiques passent par `CompressedManifestStaticFilesStorage` (whitenoise) : les `url()` relatives des CSS sont réécrites au `collectstatic`.
- Le nouveau design system a été vérifié par calcul. Tous les textes atteignent au moins 4,5:1 sur leur fond : `brand`/`surface-raised` 5,9, `brand`/`brand-tint` 4,9, `brand`/`accent-tint` 4,8, `on-brand`/`brand` 5,9, `ink`/`accent` 8,8, `ink-muted`/`surface-sunken` 5,5. `border-strong` atteint au moins 3:1 sur toutes les surfaces (3,9 sur `surface-sunken`, son pire cas).

## Goals / Non-Goals

**Goals :**
- Appliquer les nouveaux tokens et les nouveaux composants avec le moins de changements possible dans les gabarits : la plupart des effets passent par les variables CSS.
- Garder intactes toutes les exigences d'accessibilité de `ui-foundation`.

**Non-Goals :**
- Remplacer Pico ou réécrire les CSS.
- Ajouter un champ « icône » aux catégories ou une interface d'administration des icônes.
- Afficher des vignettes ailleurs que dans les listes (fiche d'un objet, demandes de contact).
- Utiliser `coral` : le design system le réserve au décor, et aucun écran n'en a besoin pour l'instant.

## Decisions

### 1. Remplacer `design-system/` à l'identique, sans le retoucher
On copie les dossiers de `_elements_de_travail/kerentheque-design-system/design-system/` dans `design-system/` : tokens, DESIGN.md et `icons/`. Les polices sont identiques et restent en place. Toute adaptation à Pico reste dans `theme.css`.
*Pourquoi* : le dossier reste une copie fidèle de la source, et la prochaine version pourra encore être appliquée par simple remplacement. *Alternative écartée* : retoucher `tokens.css` pour Pico, ce qui ferait diverger le dossier de sa source.

### 2. Boutons secondaires : variables Pico et bordure de 2px
Dans `theme.css`, `--pico-secondary*` pointe vers `brand` : texte et bordure en `brand`, fond `surface-raised`, survol en `brand-tint`. La bordure de 2px passe par `--pico-border-width` sur `.secondary` seulement : le reste de Pico garde 1px. Les règles `.secondary.danger` existantes gardent la priorité et restent inchangées.
*Pourquoi* : tous les boutons secondaires (Annuler, Filtrer, Refuser, Se connecter) changent d'un coup, sans toucher aux gabarits.

### 3. La vague en SVG en ligne, dans un gabarit partagé
Un seul gabarit, `templates/includes/wave.html`, dessine deux ondulations en `<path>`. Les couleurs viennent de classes CSS (`stroke: var(--brand)` / `var(--accent)`), et le SVG porte `aria-hidden="true"` et `focusable="false"`. Une variable de gabarit choisit la variante : `logo` (deux couleurs), `band` (une seule couleur, `accent`, pour le bas du bandeau, à longueur d'onde fixe et rognée à la largeur, pour ne pas s'étirer sur grand écran) ou `marker` (petite, au bout de la jauge).
*Pourquoi* : un SVG en ligne peut lire les variables CSS, donc aucune couleur n'est écrite en dur, conformément au design system. Un `<img>` figerait les couleurs. *Alternative écartée* : un fichier SVG par variante, avec des couleurs en dur à dupliquer.

### 4. Catégorie → icône : un filtre de gabarit indexé par le nom
`items/templatetags/category_icons.py` contient une table `{nom de catégorie: (fichier, fond)}` reprise du tableau de `icons/README.md`. Le filtre renvoie le chemin statique de l'icône et la classe de fond (`thumb-brand` ou `thumb-accent`). Un nom absent de la table renvoie `autre.svg` / `thumb-accent`. La vignette est un gabarit partagé, `items/category_thumb.html`, inclus dans `item_card.html` et `mine.html` : `<span class="thumb …"><img src alt="" width="32" height="32"></span>`.
*Pourquoi* : il n'y a ni migration, ni champ à saisir dans l'admin, et la table reste lisible. Les 12 catégories sont stables, et le repli sur « Autre » couvre les ajouts. *Alternative écartée* : un champ `icon` sur `Category`. Il obligerait à écrire une migration de données et à choisir l'icône dans l'admin, pour un gain nul aujourd'hui.

### 5. Bandeau d'accueil : la classe `project-banner` est conservée
Le bandeau garde la classe `project-banner`. Son style passe à fond `brand`, texte `on-brand`, `radius-lg`, `overflow: hidden`, avec la vague `band` en bas. Le bouton perd `secondary` et prend la classe `call` : fond et bordure `accent`, texte `ink`, survol légèrement assombri par `color-mix`, comme les autres survols de `theme.css`.
*Pourquoi* : les tests et le reste de la page s'appuient déjà sur cette classe, et il suffit de changer un mot dans le gabarit.

### 6. Focus dans une zone `brand` : anneau `on-brand`
Un anneau `brand` décalé de 2px serait invisible sur un fond `brand`. Dans `.project-banner`, la règle `:focus-visible` prend donc `outline-color: var(--on-brand)`, qui offre 5,9:1 sur `brand`. Cette exception est inscrite dans la spec `ui-foundation`.
*Alternative écartée* : un anneau `ink`, qui n'offre que 2,4:1 sur `brand`, en dessous du seuil de 3:1.

### 7. Loupe de recherche : on remplace l'icône de Pico
Dans `theme.css`, on redéclare `background-image: url("../design-system/icons/recherche.svg")` (taille 18px) avec le même sélecteur que Pico, chargé après lui. Le chemin relatif est réécrit par whitenoise (vérifié au `collectstatic`). Pico gère déjà le positionnement et la marge intérieure. On ne passe pas par la variable `--pico-icon-search` : une `url()` relative placée dans une variable CSS se résout selon le navigateur, ce qui est moins sûr.
*Pourquoi* : on évite deux loupes superposées, et il n'y a aucun gabarit à toucher. *Alternative écartée* : une `<img>` positionnée à la main à côté du champ.

### 8. Jauge du palier
`--pico-progress-background-color` passe à `brand-tint` et `--pico-progress-color` à `brand`. La barre est placée dans un conteneur flex suivi d'une vague `marker` (en `accent`) côté cible. Les repères « 0 / N » restent dessous. L'élément `<progress>` et son `aria-label` ne changent pas.

### 9. Logo
Dans `base.html`, le lien `.brand` contient la vague `logo` puis le texte « Kerentheque ». Le nom accessible du lien reste donc « Kerentheque », puisque le SVG est masqué aux lecteurs d'écran. La page 500, autonome, reçoit un en-tête minimal avec ce seul logo (sans menu ni dépendance au contexte de la requête), pour respecter l'exigence « sur toutes les pages ».

## Risks / Trade-offs

- [Renommer une catégorie dans l'admin lui fait perdre son icône dédiée] → Elle prend alors « Autre », ce qui ne casse rien. La table est commentée pour rappeler ce lien.
- [Les icônes ont une couleur fixe (`#0d6c93`) dans leurs fichiers] → C'est voulu par le design system. Si `brand` change un jour, il faudra régénérer les icônes. Cette limite est notée en tête du filtre.
- [Un style de Pico non surchargé garde l'ancien vert, par exemple l'icône « valide » des champs] → Une recherche de `#1d6b5a`, `rgb(76` et `--pico-*` non surchargés est faite pendant l'application. Une revue visuelle de chaque page est aussi prévue.
- [La bordure de 2px agrandit les boutons secondaires de 2px] → La hauteur minimale de 44px est conservée. On vérifie l'alignement de « Se connecter » dans le menu, qui a fait l'objet d'un correctif récent (`69a1101`).
- [L'accueil compte désormais une grande zone colorée et un bouton principal] → La règle « une seule zone `brand` pleine par écran » est respectée : ni le compteur ni le palier ne passent en aplat.

## Migration Plan

Aucune donnée n'est concernée. Le déploiement suit le chemin normal : push, build Railway, `collectstatic`. Pour revenir en arrière, il suffit d'un `git revert` du commit, puisqu'aucune migration n'est à défaire.
