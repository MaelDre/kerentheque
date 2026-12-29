## Purpose

Montre sur un plan schématique comment les objets se répartissent entre les quartiers de Lorient et les communes voisines. Le même plan sert aux pages qui l'affichent, et chaque zone permet d'ouvrir le catalogue filtré sur son quartier.

## ADDED Requirements

### Requirement: Plan schématique des zones
Le système MUST afficher un plan des 10 zones couvertes par Kerentheque :
- les 5 quartiers de Lorient : « Centre-ville », « Keroman - Merville - Nouvelle ville », « Kervénanec - Le Ter - Lanveur », « Keryado - Saint-Armel - Kerfichant - Le Bourgneuf » et « Bois-du-château - Le Rouho - Le Manio - Kerentrech » ;
- les 5 communes voisines : Caudan, Lanester, Larmor-Plage, Ploemeur et Quéven.

Les formes MUST reprendre les contours officiels, simplifiés. Le plan MUST être cadré sur Lorient : les 5 quartiers de Lorient y sont entièrement visibles, et les communes voisines peuvent être coupées par le bord du cadre. Chaque zone MUST garder, dans le cadre, une surface suffisante pour afficher son nom court et son nombre d'objets. Chaque zone MUST afficher un nom court (par exemple « Keryado ») et, au survol, son nom complet.

Le plan MUST être servi dans le HTML de la page. Il MUST NOT charger de ressource depuis un autre domaine (fond de carte, bibliothèque, police) et MUST NOT nécessiter JavaScript.

#### Scenario: Affichage du plan
- **WHEN** un visiteur affiche une page qui contient la carte
- **THEN** il voit les 10 zones, chacune avec son nom court, et les 5 quartiers de Lorient entièrement dans le cadre

#### Scenario: Nom complet au survol
- **WHEN** un visiteur survole la zone « Keryado » avec la souris
- **THEN** le nom complet « Keryado - Saint-Armel - Kerfichant - Le Bourgneuf » s'affiche

#### Scenario: Aucune ressource externe
- **WHEN** un visiteur affiche une page qui contient la carte
- **THEN** le navigateur n'émet aucune requête vers un autre domaine que celui de Kerentheque pour afficher la carte

#### Scenario: Navigateur sans JavaScript
- **WHEN** un visiteur dont JavaScript est désactivé affiche une page qui contient la carte
- **THEN** la carte, ses nombres et ses liens fonctionnent comme avec JavaScript

### Requirement: Correspondance entre zones et quartiers
Chaque zone du plan MUST correspondre à au plus un quartier, celui auquel un administrateur l'a associée. Une zone associée à un quartier MUST afficher le nombre d'objets de ce quartier, y compris quand ce nombre est 0. Une zone associée à aucun quartier MUST s'afficher sans nombre et sans lien. Un quartier associé à aucune zone MUST figurer dans l'équivalent texte, mais pas sur le plan.

Une zone associée à un quartier actif MUST être un lien. Une zone associée à un quartier désactivé MUST afficher son nombre, mais MUST NOT être un lien, puisqu'un quartier désactivé n'est plus proposé comme filtre du catalogue.

#### Scenario: Zone sans objet
- **WHEN** la zone « Quéven » est associée à un quartier actif qui n'a aucun objet à compter
- **THEN** la zone affiche 0 et reste un lien

#### Scenario: Zone non associée
- **WHEN** aucun quartier n'est associé à la zone « Caudan »
- **THEN** la zone « Caudan » s'affiche sans nombre et ne réagit pas au clic

#### Scenario: Quartier sans zone
- **WHEN** un quartier actif n'est associé à aucune zone
- **THEN** il apparaît avec son nombre dans l'équivalent texte, et aucune zone du plan ne le représente

#### Scenario: Quartier désactivé
- **WHEN** un quartier désactivé, encore choisi par des membres qui ont des objets, est associé à une zone
- **THEN** la zone affiche le nombre d'objets de ce quartier mais n'est pas un lien

### Requirement: Équivalent texte de la carte
Le système MUST accompagner le plan d'une liste qui donne, pour chaque quartier actif dans l'ordre d'affichage des quartiers, son nom complet et son nombre d'objets. Un quartier désactivé MUST figurer dans cette liste seulement si son nombre d'objets est supérieur à 0. Dans cette liste, chaque quartier actif MUST être un lien vers la même adresse que sa zone. Cette liste MUST être lisible par les lecteurs d'écran et utilisable au clavier.

Le plan MUST être ignoré par les lecteurs d'écran et MUST NOT recevoir le focus au clavier : la liste suffit à ces usages, et on évite ainsi de doubler chaque lien.

#### Scenario: Lecteur d'écran
- **WHEN** un visiteur qui utilise un lecteur d'écran atteint la carte
- **THEN** il entend la liste des quartiers avec leur nombre d'objets, et pas le contenu du plan

#### Scenario: Navigation au clavier
- **WHEN** un visiteur parcourt la carte avec la touche Tab
- **THEN** le focus passe par les liens de la liste, avec un anneau de focus visible, et jamais par les zones du plan

### Requirement: Quartier sélectionné signalé
Quand une page indique un quartier sélectionné, la zone de ce quartier MUST être mise en évidence par un contour plus épais et par son nom court en gras, et non par la seule couleur. Dans l'équivalent texte, l'entrée de ce quartier MUST être signalée aux lecteurs d'écran (`aria-current`) et MUST porter une mention textuelle de la sélection.

#### Scenario: Quartier filtré
- **WHEN** une page affiche la carte avec le quartier « Centre-ville » sélectionné
- **THEN** la zone « Centre-ville » a un contour plus épais et un nom en gras, et son entrée dans la liste est marquée comme sélectionnée, en texte et pour les lecteurs d'écran

### Requirement: Mention des sources
Le système MUST afficher sous chaque carte la mention « Contours : Ville de Lorient, IGN — Licence Ouverte 2.0 », qui cite l'origine des contours comme l'exige leur licence.

#### Scenario: Lecture de la mention
- **WHEN** un visiteur affiche une page qui contient la carte
- **THEN** il lit, sous la carte, la mention des sources des contours et de leur licence
