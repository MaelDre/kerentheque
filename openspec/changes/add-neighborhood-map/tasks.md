## 1. Géométrie du plan

- [x] 1.1 Écrire `scripts/build_neighborhood_map.py` (bibliothèque standard uniquement) : téléchargement des 5 quartiers de Lorient (opendata56) et des 5 communes (IGN ADMIN EXPRESS via la Géoplateforme), projection, simplification Douglas-Peucker, coordonnées entières, table manuelle des noms courts et des positions de libellés
- [x] 1.2 Choisir le cadre (`viewBox`) centré sur Lorient et générer `items/data/neighborhood_map.json`
- [x] 1.3 Contrôle visuel du rendu : les 5 quartiers de Lorient sont entiers, chaque commune garde la place de son nom court et de son nombre, aucun trou n'est visible entre zones voisines (sinon, repli sur mapshaper) ; le fichier pèse moins d'environ 15 Ko
- [x] 1.4 Vérifier la provenance des contours des communes et confirmer le libellé de la mention des sources (source basculée sur la Géoplateforme IGN : l'API Découpage administratif est sous ODbL)

## 2. Association quartier ↔ zone

- [x] 2.1 Ajouter `Neighborhood.map_key` (`CharField(max_length=20, unique=True, null=True, blank=True)`) et sa migration
- [x] 2.2 Ajouter à `NeighborhoodAdmin` un formulaire dont le champ zone est une liste fermée construite à partir du fichier JSON (« code — nom complet » et un choix vide), avec un message d'erreur clair si la zone est déjà utilisée
- [x] 2.3 Tests : association, refus d'une zone déjà associée, plusieurs quartiers sans zone acceptés, association conservée après un renommage

## 3. Module et gabarit de la carte

- [x] 3.1 Créer `items/neighborhood_map.py` : `load_zones()` (lecture unique du JSON), `counts_for_items()`, `counts_for_queryset()` et `build_map(counts, selected, url_for)`
- [x] 3.2 Créer le gabarit `items/neighborhood_map.html` : `<figure>` et sa légende, SVG intégré `aria-hidden`/`focusable="false"`, zones `<a tabindex="-1">` avec `<title>`, nom court et nombre, équivalent texte en `<ul>` avec `aria-current` et « (sélectionné) », mention des sources
- [x] 3.3 Ajouter les styles à `static/css/site.css` : remplissage uniforme, état sélectionné (contour épais et nom en gras), zone non associée neutre, contraste du texte d'au moins 4,5:1, SVG en pleine largeur
- [x] 3.4 Tests du module : nombre 0 affiché, zone non associée sans nombre ni lien, quartier sans zone présent seulement dans la liste, quartier désactivé sans lien et listé seulement si son nombre est supérieur à 0, ordre de la liste, aucune URL externe ni `<script>` dans le rendu

## 4. Catalogue

- [x] 4.1 Dans la vue `catalog`, calculer les nombres de la page, le quartier sélectionné et les liens (retrait de `page` et de `neighborhood`, lien de retrait pour le quartier sélectionné, aucun lien pour un quartier désactivé)
- [x] 4.2 Inclure la carte sous la liste, après la pagination, avec la légende « Répartition des objets de cette page », et ne pas l'afficher quand la page est vide
- [x] 4.3 Tests : somme égale au nombre d'objets de la page, nombres limités à la page 2, lien qui garde la recherche et la catégorie et revient en page 1, lien du quartier sélectionné qui retire le filtre, carte qui suit le filtre par quartier, carte absente sans résultat

## 5. Page « Le projet »

- [x] 5.1 Remplacer la `TemplateView` par une vue `project` dans `items/views.py`, en gardant le nom d'URL `project`
- [x] 5.2 Ajouter la carte des totaux à la fin de la section « Comment ça marche ? », avec sa phrase d'introduction et des liens vers le catalogue filtré
- [x] 5.3 Tests : totaux sans les objets supprimés ni ceux des comptes suspendus, liens vers `?neighborhood=<pk>`, mêmes nombres connecté ou non, aucun pseudo dans la page

## 6. Données de démonstration et finitions

- [x] 6.1 Mettre à jour `load_demo_data` avec les 10 vrais noms de zones et leur `map_key`, et y rattacher les membres de démonstration
- [x] 6.2 Vérifier dans le navigateur, sur ordinateur et sur mobile : survol (nom complet), navigation au clavier dans la liste (anneau de focus), clics sur les zones, page sans JavaScript
- [x] 6.3 Lancer toute la suite de tests
- [x] 6.4 Préparer la note de déploiement : associer les 10 quartiers à leur zone dans l'admin de prod, puis vérifier que la somme de la page « Le projet » est égale au compteur de l'accueil
