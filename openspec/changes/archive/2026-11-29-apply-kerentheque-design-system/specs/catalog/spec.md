## ADDED Requirements

### Requirement: Vignette de catégorie
Dans la liste du catalogue et dans la liste « Mes objets », chaque objet MUST afficher une vignette carrée contenant l'icône de sa catégorie. Chacune des 12 catégories d'origine MUST avoir sa propre icône. Une catégorie sans icône dédiée, par exemple une catégorie créée plus tard depuis l'administration, MUST afficher l'icône « Autre ». La vignette est décorative : le nom de la catégorie MUST rester écrit en texte à côté, et l'icône MUST être ignorée par les lecteurs d'écran.

#### Scenario: Objet d'une catégorie connue
- **WHEN** un visiteur ouvre le catalogue et qu'un objet de la catégorie « Jardinage » y figure
- **THEN** l'entrée de cet objet affiche la vignette avec l'icône de jardinage, et le mot « Jardinage » est écrit à côté

#### Scenario: Catégorie sans icône dédiée
- **WHEN** un objet appartient à une catégorie ajoutée depuis l'administration, sans icône dédiée
- **THEN** son entrée affiche la vignette avec l'icône « Autre », et le nom de sa catégorie est écrit à côté

#### Scenario: Liste « Mes objets »
- **WHEN** un membre ouvre la liste de ses objets
- **THEN** chaque objet affiche la vignette de sa catégorie

#### Scenario: Lecteur d'écran
- **WHEN** un visiteur parcourt le catalogue avec un lecteur d'écran
- **THEN** la vignette n'est pas annoncée, et la catégorie est lue une seule fois, à partir du texte
