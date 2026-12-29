## ADDED Requirements

### Requirement: Association d'un quartier à une zone de la carte
Le système MUST permettre aux administrateurs d'associer un quartier à une zone de la carte, ou de retirer cette association. La zone se choisit dans la liste des zones dessinées, présentées par leur nom complet. Le système enregistre l'identifiant officiel de la zone : la clé d'interopérabilité de la Ville de Lorient pour un quartier de Lorient (par exemple `56121_01`), le code INSEE pour une commune (par exemple `56098`). Une zone MUST NOT pouvoir être associée à plus d'un quartier. Un quartier MUST pouvoir n'être associé à aucune zone.

#### Scenario: Association d'une zone
- **WHEN** un administrateur associe le quartier « Lanester » à la zone « Lanester » et enregistre
- **THEN** la carte affiche le nombre d'objets du quartier « Lanester » dans la zone « Lanester »

#### Scenario: Zone déjà associée
- **WHEN** un administrateur tente d'associer à un quartier une zone déjà associée à un autre quartier
- **THEN** l'enregistrement est refusé avec un message indiquant que cette zone est déjà utilisée

#### Scenario: Renommage d'un quartier associé
- **WHEN** un administrateur renomme un quartier associé à une zone
- **THEN** la zone reste associée à ce quartier et la carte affiche toujours son nombre d'objets
