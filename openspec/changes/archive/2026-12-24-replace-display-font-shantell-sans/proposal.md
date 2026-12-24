## Why

La police des titres, Outfit, est une géométrique ronde bien construite mais neutre : elle ne dit rien du quartier ni du prêt entre voisins. Maël l'a jugée sans personnalité. Plusieurs polices ont été comparées sur une planche reprenant les vrais écrans de l'application (bandeau, compteur, cartes d'objet, écran « Supprimer mon compte ? »). Shantell Sans a été retenue le 24 décembre 2026, avec un réglage d'informalité de 50.

## What Changes

- **Police de titre** : Shantell Sans remplace Outfit pour la famille `display` du design system. Elle reste auto-hébergée (licence SIL OFL), dans `docs/design/design-system/fonts/`.
- **Informalité fixée à 50** : Shantell Sans a un axe variable `INFM`, qui va d'une écriture sage (0) à une écriture spontanée (100). La valeur 50 est appliquée partout où la police de titre est utilisée. C'est un compromis : assez de caractère pour l'accueil et le compteur, assez de tenue pour les écrans sérieux (erreurs, suppression).
- **Graisses** : `display` passe de 700 à 800 et `title` de 600 à 700. Le compteur reste à 800, la graisse maximale de la police. L'approche des lettres est assouplie (-0,01em pour `display`, 0 pour `title`). Ce sont les réglages validés sur la planche.
- **Design system** : `tokens.css`, `tokens.json` et la section Typographie de `DESIGN.md` décrivent la nouvelle police, sa valeur d'informalité et ses graisses.
- **Retrait** : le fichier `Outfit-Variable.ttf` et sa déclaration `@font-face` sont supprimés.

## Capabilities

### New Capabilities

_Aucune._

### Modified Capabilities

_Aucune._ La spec `ui-foundation` exige déjà que les titres utilisent « la police de titre du design system », servie par l'application elle-même, sans nommer de police. Cette exigence reste vraie avec Shantell Sans. Le change est marqué `skip_specs: true`.

## Impact

- **Fichiers** : `docs/design/design-system/{tokens.css,tokens.json,DESIGN.md}`, `docs/design/design-system/fonts/` (ajout de Shantell Sans, retrait d'Outfit), `static/css/theme.css` (titres h1, h2), `static/css/site.css` (compteur, libellé du compteur, titre de carte d'objet).
- **Poids de page** : le fichier variable de Shantell Sans porte plusieurs axes, il pèsera sans doute plus lourd qu'Outfit (108 Ko). À mesurer. Le convertir en `woff2` ou en extraire un sous-ensemble demanderait un outil (fonttools), donc une nouvelle dépendance : c'est hors périmètre, sauf décision contraire.
- **Mise en page** : Shantell Sans paraît plus large qu'Outfit sur la planche. Certains longs titres (« Politique de confidentialité ») peuvent passer sur une ligne de plus sur mobile.
- **Tests, données, dépendances Python, déploiement** : rien. Les tests vérifient le chargement de `tokens.css`, pas le nom de la police.
