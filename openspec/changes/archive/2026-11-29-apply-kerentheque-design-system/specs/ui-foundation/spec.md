## MODIFIED Requirements

### Requirement: Identité visuelle commune
Le système MUST afficher toutes ses pages avec les couleurs, les polices et les formes définies par le design system de l'application. Les titres MUST utiliser la police de titre du design system et le texte courant sa police de lecture. Les polices MUST être servies par l'application elle-même, sans appel à un service tiers.

L'en-tête de chaque page MUST afficher le nom de l'application précédé du motif de la marque, la vague. Ce motif est décoratif : il MUST être ignoré par les lecteurs d'écran, et le nom de l'application reste écrit en texte. Les icônes de l'interface MUST provenir du seul jeu d'icônes du design system. Elles MUST être servies par l'application elle-même, et les emoji MUST NOT être employés comme icônes.

#### Scenario: Ouverture d'une page quelconque
- **WHEN** un visiteur ouvre n'importe quelle page du site, y compris les pages d'erreur 404 et 500
- **THEN** la page s'affiche avec le fond, les couleurs de texte et les polices du design system

#### Scenario: Aucune requête vers un service de polices tiers
- **WHEN** une page est chargée
- **THEN** toutes les polices et toutes les icônes proviennent du domaine de l'application

#### Scenario: Logo de l'en-tête
- **WHEN** un visiteur ouvre n'importe quelle page du site
- **THEN** l'en-tête affiche la vague suivie du nom « Kerentheque », et le lien vers l'accueil a pour nom accessible « Kerentheque »

### Requirement: Focus clavier visible
Tout élément interactif MUST afficher, lorsqu'il reçoit le focus au clavier, un anneau plein de 2px, décalé de 2px de l'élément. Cet anneau MUST être visible sur toutes les surfaces du design system. Il est dans la couleur principale, sauf dans une zone pleine de la couleur principale, où il MUST prendre la couleur du texte clair posé sur cette zone, pour rester visible.

#### Scenario: Navigation au clavier
- **WHEN** un visiteur parcourt une page avec la touche Tab
- **THEN** l'élément qui a le focus est entouré d'un anneau visible, et un seul élément à la fois porte cet anneau

#### Scenario: Focus dans le bandeau d'accueil
- **WHEN** un visiteur atteint au clavier le bouton du bandeau de l'accueil, posé sur la couleur principale
- **THEN** l'anneau de focus est de couleur claire et présente un contraste d'au moins 3:1 avec le fond du bandeau

### Requirement: Hiérarchie des actions
Chaque page MUST présenter au plus une action principale, mise en avant dans la couleur principale. Dans une liste d'éléments indépendants, comme les demandes reçues, cette limite s'applique à chaque élément. Les autres actions MUST être présentées comme des actions secondaires : fond clair, bordure et texte dans la couleur principale. La navigation générale MUST NOT utiliser le style d'action principale. Les actions qui suppriment des données MUST être présentées avec le style « danger » et un libellé qui nomme explicitement la suppression.

Une page MUST comporter au plus une zone pleine dans la couleur principale. Dans cette zone, une action peut être présentée comme un bouton d'appel, avec un fond couleur sable doré et un texte foncé. Ce bouton d'appel MUST NOT être employé hors d'une zone de la couleur principale, et il ne compte pas comme l'action principale de la page.

#### Scenario: Formulaire avec annulation
- **WHEN** un membre affiche le formulaire d'ajout ou de modification d'un objet
- **THEN** le bouton d'enregistrement est la seule action principale, et le lien « Annuler » est présenté comme une action secondaire

#### Scenario: Page de connexion
- **WHEN** un visiteur non connecté ouvre la page de connexion
- **THEN** le bouton d'envoi du lien de connexion est la seule action principale de la page, et le lien « Se connecter » de l'en-tête n'utilise pas le style principal

#### Scenario: Confirmation de suppression
- **WHEN** un membre arrive sur l'écran de confirmation de suppression d'un objet ou de son compte
- **THEN** le bouton de suppression est présenté avec le style « danger » et un libellé qui nomme la suppression, et le lien « Annuler » est une action secondaire

#### Scenario: Réponse à une demande reçue
- **WHEN** un membre consulte une demande de contact en attente qu'il a reçue
- **THEN** « Accepter » est l'action principale et « Refuser » une action secondaire

#### Scenario: Apparence d'une action secondaire
- **WHEN** une page affiche une action secondaire, par exemple « Annuler » ou « Filtrer »
- **THEN** le bouton a un fond clair, une bordure et un texte dans la couleur principale, et son texte présente un contraste d'au moins 4,5:1 avec son fond

#### Scenario: Bouton d'appel dans le bandeau d'accueil
- **WHEN** un visiteur affiche la page d'accueil
- **THEN** le bouton du bandeau, posé sur la zone de la couleur principale, est un bouton d'appel sable doré à texte foncé
- **AND** aucune autre zone pleine de la couleur principale n'est affichée sur la page
