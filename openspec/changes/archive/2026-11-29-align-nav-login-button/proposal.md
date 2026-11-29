## Why

Dans le menu du haut (visiteur non connecté), le texte du bouton « Se connecter » est environ 5 px plus haut que le texte du lien « Le projet » placé juste à sa gauche. Le décalage se voit au premier coup d'œil, sur toutes les pages, et donne une impression de finition bâclée.

## What Changes

- Aligner verticalement le texte du bouton « Se connecter » sur celui du lien « Le projet » dans le menu du haut.
- Aucun changement de libellé, de taille de bouton (≥ 44 px conservé), de comportement ni de disposition mobile.

Cause identifiée (mesurée dans Chrome) : le bouton est un lien `<a role="button">`. Pico CSS lui applique donc la règle des liens du menu (`nav li :where(a, [role=link])`), qui met une marge négative de 12 px en haut **et** en bas. La règle Pico propre aux boutons du menu (`nav li [role=button]`) remet ensuite à zéro la marge du bas, mais pas celle du haut. Résultat : une marge asymétrique qui remonte le bouton d'environ 5,5 px.

## Capabilities

### New Capabilities

_Aucune._

### Modified Capabilities

_Aucune — correction purement visuelle, aucune exigence de spec ne change (`skip_specs: true`)._

## Impact

- `static/css/site.css` : une règle qui annule la marge haute des boutons du menu du haut.
- Aucun template, aucune vue, aucune dépendance touchés.
