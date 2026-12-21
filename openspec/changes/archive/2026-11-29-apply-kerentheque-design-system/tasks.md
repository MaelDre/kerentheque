## 1. Filet de sécurité

- [x] 1.1 Lancer `uv run --env-file .env python manage.py test` sur `main` et noter le résultat de référence (tout doit passer)
- [x] 1.2 Faire des captures de référence de l'accueil, d'une fiche objet, de « Mes objets », du formulaire d'objet et de la connexion, à 360px et sur ordinateur, pour comparer après

## 2. Design system

- [x] 2.1 Copier `tokens.css`, `tokens.json`, `DESIGN.md` et le dossier `icons/` de `_elements_de_travail/kerentheque-design-system/design-system/` vers `design-system/`, sans retouche (les polices sont inchangées)
- [x] 2.2 Vérifier que `/static/design-system/icons/bricolage.svg` est bien servi en local (runserver)

## 3. Pont Pico (`static/css/theme.css`)

- [x] 3.1 Boutons secondaires : faire pointer les variables `--pico-secondary*` vers `brand` (texte et bordure), fond `surface-raised`, survol `brand-tint`, et appliquer une bordure de 2px aux seuls `.secondary` ; vérifier que `.secondary.danger` est inchangé
- [x] 3.2 Remplacer `--pico-icon-search` par l'icône `recherche.svg` du design system (url relative `../design-system/icons/recherche.svg`)
- [x] 3.3 Focus : dans `.project-banner`, prendre `outline-color: var(--on-brand)` pour l'anneau `:focus-visible`
- [x] 3.4 Chercher dans `theme.css`, `site.css` et les gabarits les couleurs écrites en dur ou les restes de l'ancien vert (`#1d6b5a`, `#e3a72f`…) et les remplacer par des tokens

## 4. Vague (motif de marque)

- [x] 4.1 Créer `templates/includes/wave.html` : un SVG en ligne à deux ondulations, avec `aria-hidden="true"` et `focusable="false"`, et des couleurs portées par des classes CSS. Variantes `logo`, `band` et `marker`
- [x] 4.2 Ajouter dans `site.css` les styles `.wave` (couleurs par `var(--brand)` / `var(--accent)`, tailles par variante)
- [x] 4.3 Logo : dans `base.html`, insérer la vague `logo` avant « Kerentheque » dans le lien `.brand`, aligner les deux et vérifier que l'alignement du bouton « Se connecter » de l'en-tête tient toujours

## 5. Vignettes de catégorie

- [x] 5.1 Créer `items/templatetags/__init__.py` et `category_icons.py`, avec la table des 12 catégories → (fichier, fond) reprise de `icons/README.md`, le repli `autre.svg` / fond `accent-tint`, et un commentaire sur le lien avec le nom de la catégorie
- [x] 5.2 Créer `items/templates/items/category_thumb.html` : une vignette de 64px en `radius-md`, avec l'icône à 32px et `alt=""`
- [x] 5.3 Inclure la vignette dans `item_card.html` et dans `mine.html`, et mettre en page la carte (vignette à gauche, texte à droite, sans débordement à 360px)
- [x] 5.4 Ajouter dans `site.css` les styles `.thumb`, `.thumb-brand` (`brand-tint`) et `.thumb-accent` (`accent-tint`)

## 6. Accueil

- [x] 6.1 Bandeau : dans `catalog.html`, remplacer la classe `secondary` du bouton par `call` et ajouter la vague `band` en bas ; dans `site.css`, passer `.project-banner` en fond `brand`, texte `on-brand`, `radius-lg`, et créer `.call` (fond et bordure `accent`, texte `ink`, survol par `color-mix`)
- [x] 6.2 Jauge : dans `home_stats.html`, envelopper `<progress>` avec une vague `marker` côté cible ; dans `site.css`, passer le fond de la jauge à `brand-tint` et le remplissage à `brand`, sans toucher à l'`aria-label`
- [x] 6.3 Vérifier que l'accueil compte une seule zone `brand` pleine (le bandeau) et un seul bouton principal (« Ajouter un objet »)

## 7. Tests automatisés

- [x] 7.1 Adapter `config/tests.py` (`ProjectBannerTests`) : le bouton du bandeau porte `class="call"` et non `secondary`, et le bandeau contient une vague `aria-hidden="true"`
- [x] 7.2 Tester le filtre de catégorie : les 12 catégories d'origine renvoient chacune leur fichier et leur fond, et un nom inconnu renvoie `autre.svg`
- [x] 7.3 Tester le catalogue : une entrée affiche l'icône de sa catégorie avec `alt=""`, et le nom de la catégorie reste en texte ; une catégorie créée dans le test, absente de la table, affiche `autre.svg`
- [x] 7.4 Tester « Mes objets » : chaque entrée affiche une vignette
- [x] 7.5 Tester l'en-tête : le lien `.brand` contient la vague `aria-hidden="true"` et le texte « Kerentheque », sur une page normale et sur la page 404
- [x] 7.6 Lancer toute la suite de tests : tout doit passer

## 8. Revue visuelle et accessibilité

- [x] 8.1 Comparer avec les captures du 1.2 (360px et ordinateur) : aucun débordement horizontal, des boutons et des champs d'au moins 44px de haut, des secondaires bordés de bleu sur 2px
- [x] 8.2 Au clavier : vérifier que l'anneau de focus est visible partout, y compris en blanc sur le bouton du bandeau
- [x] 8.3 Vérifier qu'une seule loupe apparaît dans le champ de recherche et qu'elle vient bien du design system
- [x] 8.4 Vérifier les pages qui n'ont pas changé de gabarit : messages flash (succès et erreur), pastilles de statut des demandes, confirmations de suppression (style danger), menu « Mon compte », pages 404 et 500
- [x] 8.5 Lancer `collectstatic` en local avec le stockage manifeste pour vérifier que les `url()` des CSS sont bien réécrites, sans erreur de fichier manquant
