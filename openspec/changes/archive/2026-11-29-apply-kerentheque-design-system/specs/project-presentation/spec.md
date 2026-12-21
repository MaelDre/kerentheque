## MODIFIED Requirements

### Requirement: Bandeau de présentation sur l'accueil
La page d'accueil MUST afficher, pour tout visiteur, un bandeau qui met en avant le projet par une phrase courte et propose un bouton menant à la page « Le projet ». Le bandeau est un aplat de la couleur principale avec un texte clair, terminé en bas par la vague décorative de la marque. Le bandeau MUST rester léger : une seule phrase, un seul bouton, sans photo ni illustration autre que la vague. La vague MUST être ignorée par les lecteurs d'écran.

Le bouton du bandeau MUST être présenté comme un bouton d'appel sable doré à texte foncé. Il MUST NOT reprendre le style de l'action principale, qui reste le bouton « Ajouter un objet » du bloc du prochain palier. Le bandeau MUST NOT être affiché sur les autres pages.

#### Scenario: Affichage du bandeau
- **WHEN** un visiteur, connecté ou non, ouvre la page d'accueil
- **THEN** un bandeau de la couleur principale présente le projet en une phrase et propose un bouton menant à `/le-projet/`

#### Scenario: Hiérarchie des actions préservée
- **WHEN** un visiteur affiche la page d'accueil
- **THEN** le bouton du bandeau est présenté comme un bouton d'appel sable doré, « Filtrer » est une action secondaire, et « Ajouter un objet » est la seule action principale de la page

#### Scenario: Contraste du bandeau
- **WHEN** un visiteur affiche le bandeau
- **THEN** la phrase présente un contraste d'au moins 4,5:1 avec le fond du bandeau, et le texte du bouton un contraste d'au moins 4,5:1 avec le fond du bouton

#### Scenario: Bandeau limité à l'accueil
- **WHEN** un visiteur ouvre une autre page que l'accueil, par exemple le détail d'un objet ou la page « Le projet »
- **THEN** aucun bandeau de présentation n'est affiché
