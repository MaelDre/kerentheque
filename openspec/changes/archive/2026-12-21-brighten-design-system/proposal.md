## Why

Le design system Kerentheque (bleu océan, sable, vague) est appliqué, mais l'accueil reste sage : deux teintes seulement pour douze catégories, un compteur et un palier dans deux cartes blanches séparées, une liste déroulante pour choisir la catégorie, des cartes d'objet toutes semblables. On veut un design plus attractif, plus gai, sans perdre les garanties d'accessibilité. La maquette validée par Maël le 21 décembre 2026 sert de référence.

## What Changes

- **Design system** : deux nouveaux tokens de teinte, `coral-tint` (#ffe1d9) et `lagoon-tint` (#d5f2e3, vert lagune). Chaque catégorie reçoit l'une des quatre teintes (`brand-tint`, `accent-tint`, `coral-tint`, `lagoon-tint`), sans que deux voisines partagent la même. `coral` sert désormais de décor sur l'accueil. DESIGN.md, tokens.json et `icons/README.md` sont mis à jour.
- **Bloc « soleil »** : le compteur d'objets, le prochain palier et le bouton « Ajouter un objet » sont regroupés dans une seule zone `accent-tint`, sans bordure. Le compteur passe en gros chiffre, la jauge est plus épaisse et finit par une vague corail, et la pastille « Bientôt atteint » passe en corail.
- **Pastilles de catégorie** : la liste déroulante « Catégorie » est remplacée par une rangée de pastilles cliquables, avec icône et teinte, qui défile à l'horizontale sur mobile. Les liens gardent la recherche et le quartier. Le formulaire garde la catégorie choisie dans un champ caché.
- **Cartes d'objet** : elles s'affichent en grille de deux colonnes à partir de 768px. La vignette passe à 72px. La catégorie devient une étiquette teintée, et toute la carte est cliquable. Au survol, la carte se soulève et la vignette pivote ; rien ne bouge si les animations sont réduites.
- **Décor** : une vague corail sous le titre de l'accueil et une seconde vague corail dans le bandeau.
- **Correction** : le champ de recherche et la liste des quartiers reprennent l'arrondi `radius-md` des autres champs, au lieu d'une forme de pilule.

## Capabilities

### New Capabilities

_Aucune._

### Modified Capabilities

- `catalog` : le filtre par catégorie se fait par des pastilles. Chaque catégorie a une teinte, répétée sur la vignette, l'étiquette et la pastille. Le compteur et le palier sont regroupés dans un même bloc.
- `ui-foundation` : les animations décoratives respectent la préférence « réduire les animations ».

## Impact

- **Fichiers** : `design-system/{tokens.css,tokens.json,DESIGN.md,icons/README.md}`, `static/css/site.css`, `templates/includes/wave.html`, `items/views.py`, `items/templatetags/category_icons.py`, `items/templates/items/{catalog,home_stats,item_card,category_thumb,mine}.html`, plus les nouveaux `category_chips.html` et `category_tag.html`.
- **Tests** : les classes de teinte passent de `thumb-*` à `tint-*`, et la catégorie s'affiche en étiquette plutôt qu'en texte « Catégorie · ». On ajoute des tests pour les pastilles, le champ caché et l'alternance des teintes.
- **Données, dépendances, déploiement** : rien.
- **Source du design system** : `design-system/` n'est plus une copie exacte de `_elements_de_travail/kerentheque-design-system/`. La source doit recevoir les mêmes ajouts avant toute prochaine copie.
