## ADDED Requirements

### Requirement: Carte de répartition des objets de la page
Le catalogue MUST afficher la carte des quartiers sous la liste des objets, après la pagination. La carte MUST compter uniquement les objets de la page affichée, avec tous les filtres en cours, y compris le filtre par quartier. La somme des nombres de la carte MUST donc être égale au nombre d'objets de la page. La carte MUST être présentée par la légende « Répartition des objets de cette page », pour qu'un 0 ne soit pas lu comme « aucun objet dans ce quartier ».

Le lien de chaque zone et de chaque entrée de l'équivalent texte MUST appliquer le filtre de ce quartier, garder la recherche texte et la catégorie, et revenir à la première page. Le quartier choisi dans le filtre MUST être le quartier sélectionné de la carte. Le lien du quartier sélectionné MUST retirer le filtre par quartier, en gardant la recherche texte et la catégorie.

Quand la page ne contient aucun objet, la carte MUST NOT être affichée.

#### Scenario: Répartition de la page
- **WHEN** un visiteur affiche une page du catalogue qui contient 3 objets du Centre-ville et 2 objets de Lanester
- **THEN** sous la liste, la carte affiche 3 sur le Centre-ville, 2 sur Lanester et 0 sur les autres zones associées à un quartier

#### Scenario: Carte limitée à la page en cours
- **WHEN** un visiteur passe de la page 1 à la page 2 du catalogue
- **THEN** la carte compte uniquement les objets de la page 2

#### Scenario: Filtrage par clic sur une zone
- **WHEN** un visiteur qui a cherché « scie » dans la catégorie « Bricolage » clique sur la zone « Ploemeur »
- **THEN** le catalogue affiche la première page des objets de bricolage de Ploemeur contenant « scie », et Ploemeur est le quartier sélectionné de la carte

#### Scenario: Retrait du filtre par clic sur le quartier sélectionné
- **WHEN** un visiteur qui a filtré sur Ploemeur avec la recherche « scie » clique sur la zone « Ploemeur »
- **THEN** le filtre par quartier est retiré, la recherche « scie » et la catégorie sont conservées, et le catalogue revient à la première page

#### Scenario: La carte suit le filtre par quartier
- **WHEN** un visiteur filtre le catalogue sur le Centre-ville
- **THEN** la zone « Centre-ville » est le quartier sélectionné et affiche le nombre d'objets de la page, et les autres zones associées affichent 0

#### Scenario: Aucun résultat
- **WHEN** une recherche ne renvoie aucun objet
- **THEN** le catalogue affiche son message « aucun objet ne correspond » et n'affiche pas la carte
