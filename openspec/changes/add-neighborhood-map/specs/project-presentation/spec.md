## ADDED Requirements

### Requirement: Carte des objets par quartier
La page « Le projet » MUST afficher la carte des quartiers dans la section « Comment ça marche ? », après les étapes du fonctionnement. La carte MUST être présentée par une phrase qui indique qu'elle montre où se trouvent les objets déjà proposés. Elle MUST compter tous les objets disponibles du catalogue (non supprimés, propriétaire actif), indépendamment de toute recherche ou de tout filtre. Elle MUST afficher le même résultat pour un visiteur connecté ou non. Aucun quartier n'y est sélectionné.

Le lien de chaque zone et de chaque entrée de l'équivalent texte MUST mener au catalogue filtré sur ce quartier.

#### Scenario: Totaux par quartier
- **WHEN** le catalogue contient 12 objets disponibles au Centre-ville et 4 à Quéven, ainsi qu'un objet supprimé au Centre-ville
- **THEN** la carte de la page « Le projet » affiche 12 sur le Centre-ville et 4 sur Quéven

#### Scenario: Accès au catalogue d'un quartier
- **WHEN** un visiteur clique sur la zone « Lanester » de la page « Le projet »
- **THEN** il arrive sur la première page du catalogue, filtré sur Lanester, sans recherche ni catégorie

#### Scenario: Visiteur non connecté
- **WHEN** un visiteur non connecté ouvre la page « Le projet »
- **THEN** il voit la carte avec les mêmes nombres qu'un membre connecté, et aucun pseudo n'apparaît dans la page
