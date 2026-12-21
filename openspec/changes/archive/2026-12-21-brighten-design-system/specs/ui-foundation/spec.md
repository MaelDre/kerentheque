## ADDED Requirements

### Requirement: Animations décoratives facultatives
Les animations purement décoratives, comme le soulèvement d'une carte ou la rotation d'une vignette au survol, MUST être désactivées lorsque l'utilisateur a demandé à réduire les animations dans son système. Les informations et les actions MUST rester accessibles sans aucune animation.

#### Scenario: Animations réduites
- **WHEN** un visiteur dont le système demande de réduire les animations survole une carte d'objet
- **THEN** la carte ne bouge pas, et seul son filet change de couleur
