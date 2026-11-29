## 1. Correction CSS

- [x] 1.1 Dans `static/css/site.css`, à côté de la règle `body > header nav`, annuler la marge haute des boutons du menu du haut (`body > header nav [role="button"] { margin-top: 0; }`), avec un commentaire expliquant la marge négative héritée de Pico

## 2. Vérification

- [x] 2.1 En largeur ≥ 1024 px, déconnecté, vérifier que le texte « Se connecter » est sur la même ligne que le texte « Le projet » (même position verticale mesurée) et que le bouton garde une hauteur ≥ 44 px
- [x] 2.2 Connecté, vérifier que le menu (« Le projet », « Prêter un objet », « Mon compte ») n'a pas bougé
- [x] 2.3 En largeur 360 px, vérifier que le menu (passé à la ligne) reste correct, sans défilement horizontal
- [x] 2.4 Lancer la suite de tests existante pour s'assurer qu'aucune régression n'est introduite
