## MODIFIED Requirements

### Requirement: Filtres par catégorie et par quartier
Le système MUST permettre de filtrer le catalogue par catégorie et par quartier du propriétaire. Les filtres et la recherche texte MUST pouvoir être combinés, et ils sont conservés dans l'URL pour qu'une recherche puisse être partagée.

La catégorie MUST se choisir par une rangée de pastilles : une pastille « Toutes », puis une pastille par catégorie active, avec son icône et sa teinte. Chaque pastille MUST être un lien qui garde la recherche texte et le quartier, et revient à la première page. La pastille de la sélection en cours MUST être signalée aux lecteurs d'écran (`aria-current`) et pas seulement par la couleur. La recherche texte et le quartier MUST garder la catégorie choisie quand on les soumet. Sur un écran étroit, la rangée MUST défiler horizontalement sans élargir la page.

#### Scenario: Combinaison de filtres
- **WHEN** un visiteur filtre sur la catégorie « Bricolage » et le quartier « Centre » avec la recherche « scie »
- **THEN** seuls les objets de bricolage du quartier Centre contenant « scie » sont affichés

#### Scenario: Choix d'une catégorie par pastille
- **WHEN** un visiteur qui a cherché « scie » clique sur la pastille « Jardinage »
- **THEN** le catalogue affiche les objets de jardinage contenant « scie », et la pastille « Jardinage » est marquée comme sélection en cours

#### Scenario: Retour à toutes les catégories
- **WHEN** un visiteur clique sur la pastille « Toutes »
- **THEN** le filtre de catégorie est retiré, et la recherche et le quartier sont conservés

#### Scenario: Recherche après choix d'une catégorie
- **WHEN** un visiteur a choisi la pastille « Cuisine » puis soumet une recherche texte
- **THEN** le résultat reste limité à la catégorie « Cuisine »

## ADDED Requirements

### Requirement: Teinte de catégorie
Chaque catégorie MUST avoir une teinte du design system, et la même teinte MUST colorer sa vignette, son étiquette dans les cartes d'objet et sa pastille de filtre. Deux catégories voisines dans l'ordre du catalogue MUST NOT avoir la même teinte. La teinte reste un repère : le nom de la catégorie MUST toujours être écrit.

#### Scenario: Même couleur partout
- **WHEN** un visiteur voit un objet de la catégorie « Cuisine » dans le catalogue
- **THEN** la vignette, l'étiquette « Cuisine » de la carte et la pastille « Cuisine » ont la même teinte

#### Scenario: Catégorie sans teinte dédiée
- **WHEN** un objet appartient à une catégorie ajoutée depuis l'administration
- **THEN** il prend l'icône et la teinte de la catégorie « Autre », et son nom est écrit dans l'étiquette
