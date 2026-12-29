## Why

Le quartier est la seule localisation publique des objets, mais il n'apparaît que sous forme de texte, objet par objet. Un visiteur ne voit pas d'un coup d'œil où se trouvent les objets, ni comment ils se répartissent entre Lorient et les communes voisines. Une carte des 10 zones rend cette répartition visible, donne un moyen plus direct de filtrer par quartier et montre, sur la page de présentation, que le projet est déjà actif sur le territoire.

## What Changes

- Nouveau plan schématique des 10 zones de Kerentheque : les 5 quartiers officiels de Lorient et les 5 communes voisines (Caudan, Lanester, Larmor-Plage, Ploemeur, Quéven). Il est cadré sur Lorient, et les communes sont coupées au bord du cadre. Chaque zone affiche un nom court et un nombre d'objets.
- Les formes sont calculées une seule fois à partir des contours officiels publiés sous Licence Ouverte 2.0 (Ville de Lorient pour les quartiers, IGN ADMIN EXPRESS pour les communes), puis versionnées dans le dépôt. Le navigateur ne charge aucune ressource externe et aucun JavaScript. La source est citée sous la carte.
- Le plan est accompagné d'un équivalent texte (une liste des quartiers avec leur nombre), qui sert aux lecteurs d'écran, au clavier et aux petits écrans.
- Catalogue : la carte apparaît sous la liste. Elle compte les objets de la page affichée et suit tous les filtres. Cliquer sur une zone filtre par quartier en gardant la recherche et la catégorie. Cliquer sur la zone déjà sélectionnée retire ce filtre.
- Page « Le projet » : la carte montre le nombre total d'objets disponibles par quartier. Cliquer sur une zone ouvre le catalogue filtré sur ce quartier.
- Administration : chaque quartier reçoit une « zone de la carte », choisie parmi les zones dessinées. C'est elle qui relie un quartier en base à sa forme sur le plan.

## Capabilities

### New Capabilities
- `neighborhood-map` : le plan des quartiers commun aux pages qui l'affichent. Il couvre les zones dessinées, les nombres affichés, la correspondance entre zones et quartiers, l'équivalent texte, la signalisation du quartier sélectionné et la mention des sources.

### Modified Capabilities
- `catalog` : ajout de la carte de répartition des objets de la page sous la liste, avec filtrage par clic.
- `project-presentation` : ajout de la carte du nombre d'objets par quartier sur la page « Le projet ».
- `moderation` : un administrateur peut associer chaque quartier à une zone de la carte.

## Impact

- **Données** : nouveau champ facultatif et unique sur `Neighborhood` (la zone de la carte, sous forme d'identifiant officiel), avec sa migration. En prod, les 10 quartiers devront être associés à leur zone dans l'admin après le déploiement.
- **Code** : un module de calcul des nombres par quartier, des gabarits partagés pour la carte, la vue et le gabarit du catalogue, et une vue dédiée pour la page « Le projet », qui est aujourd'hui une `TemplateView` statique. S'y ajoutent le formulaire d'admin des quartiers et les données de démonstration, alignées sur les 10 vraies zones.
- **Fichiers ajoutés** : la géométrie du plan (fichier de données versionné) et le script qui l'a produite (bibliothèque standard Python uniquement, jamais exécuté en prod).
- **Dépendances** : aucune nouvelle dépendance, ni Python ni JavaScript. Aucun appel à un service tiers depuis le navigateur, donc aucune modification de la politique de confidentialité.
