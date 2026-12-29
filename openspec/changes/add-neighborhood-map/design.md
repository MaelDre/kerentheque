## Context

Voir `proposal.md` pour la motivation. État actuel qui contraint l'approche :

- La localisation d'un objet est celle de son propriétaire : `Item → owner → Neighborhood`. `Neighborhood` n'a qu'un nom, un ordre et un indicateur `is_active`, sans aucune donnée géographique.
- Le site est rendu côté serveur (Django 5.2, Pico CSS). Il ne charge aucune ressource externe, et son seul JavaScript est `protected-email.js`. La politique de confidentialité n'annonce aucun tiers côté navigateur.
- Le catalogue applique ses filtres l'un après l'autre ([items/views.py](../../../items/views.py)), pagine par 20 et charge déjà `owner__neighborhood` avec `select_related`. Le filtre par quartier n'accepte que les quartiers actifs : une valeur refusée invalide tout le formulaire et fait tomber tous les filtres.
- La page « Le projet » est une `TemplateView` sans contexte.
- Les contours officiels existent sous Licence Ouverte 2.0 :
  - quartiers de Lorient : jeu « Découpage géographique des quartiers – Ville de Lorient », export GeoJSON opendata56.fr (`decoupage-des-quartiers-ville-de-lorient`), champs `nom` et `cle_interop` (`56121_01` à `56121_05`) ;
  - communes : IGN ADMIN EXPRESS (couche `ADMINEXPRESS-COG-CARTO.LATEST:commune`), servi en GeoJSON par le service WFS de la Géoplateforme IGN (`data.geopf.fr/wfs/ows`), codes INSEE Caudan 56036, Lanester 56098, Larmor-Plage 56107, Ploemeur 56162, Quéven 56185. L'API Découpage administratif (`geo.api.gouv.fr`) sert les mêmes formes IGN, mais à partir d'une compilation publiée sous ODbL, parce qu'elle mêle des données OpenStreetMap pour l'outre-mer : on ne l'utilise pas, pour que la mention « IGN — Licence Ouverte 2.0 » reste exacte.
- Ordres de grandeur : les quartiers de Lorient font de 1,8 à 3,9 km², les communes de 8 à 43 km². Les contours bruts totalisent environ 6 000 points.

## Goals / Non-Goals

**Goals :**
- Un plan léger (quelques Ko), servi dans le HTML, sans JavaScript ni requête externe.
- Une seule implémentation de la carte, réutilisée par le catalogue et par la page « Le projet ».
- Une association entre quartier et zone qui résiste aux renommages et aux écarts entre la base locale et la prod.
- Une géométrie reproductible : on doit pouvoir la régénérer si la ville redécoupe ses quartiers.

**Non-Goals :**
- Fond de carte, rues, cours d'eau, zoom ou déplacement.
- Localisation plus fine que le quartier, ou épingles par objet.
- Saisie ou modification des contours depuis l'admin : les zones sont figées dans le dépôt.
- Coloration selon le nombre d'objets (carte choroplèthe) : les zones ont une teinte uniforme, et le nombre est écrit.

## Decisions

### 1. Géométrie : un fichier de données versionné, rendu par un gabarit

Le script de génération produit `items/data/neighborhood_map.json`, qui contient :
- `viewBox` : le cadre ;
- `zones` : pour chaque zone, `key` (identifiant officiel), `name` (nom complet), `short_name`, `d` (chemin SVG en coordonnées entières) et `label_x`/`label_y` (position du nom et du nombre).

Le gabarit parcourt ces zones et y injecte, pour chacune, le nombre, le lien et l'état sélectionné.

*Alternatives écartées :*
- **Un fichier SVG édité à la main, avec des marqueurs à remplacer.** Fragile, car les marqueurs se perdent dès qu'on retouche le dessin, et difficile à tester.
- **Des contours stockés en base et projetés à chaque requête** (l'option D de l'exploration). Ce serait trop pour 10 zones stables, et il faudrait saisir du GeoJSON dans l'admin.

Le fichier JSON reste « statique » au sens de l'option C : on le régénère et on le redéploie quand les zones changent.

### 2. Script de génération versionné, bibliothèque standard uniquement

`scripts/build_neighborhood_map.py` s'exécute à la main, en développement, et jamais en prod. Il :
1. télécharge les 5 quartiers (opendata56) et les 5 communes (WFS de la Géoplateforme IGN) avec `urllib` ;
2. projette les coordonnées en équirectangulaire, avec une correction `cos(latitude)`, ce qui suffit sur 20 km ;
3. simplifie chaque contour avec l'algorithme de Douglas-Peucker, à une tolérance d'environ 15 m ;
4. arrondit les coordonnées à l'entier et écrit le JSON.

Les noms courts et les positions des libellés viennent d'une petite table manuelle dans le script, car le centre géométrique d'une commune coupée par le cadre tombe souvent hors du cadre. Le recadrage passe uniquement par le `viewBox` : un SVG intégré à la page masque ce qui dépasse, donc aucun algorithme de découpage n'est nécessaire.

*Pourquoi le versionner* alors que l'exploration parlait d'un script jetable : ça ne coûte rien (aucune dépendance), et c'est la seule façon de régénérer proprement la carte le jour où les zones changeront.

*Alternative de repli* : mapshaper.org, un outil web sans installation, qui simplifie en préservant la topologie. On s'en sert si la simplification indépendante de chaque contour laisse des trous visibles entre deux zones voisines (voir Risques).

### 3. `Neighborhood.map_key` : identifiant officiel, liste fermée dans l'admin

Le champ est `CharField(max_length=20, unique=True, null=True, blank=True)`. `null=True` est nécessaire pour que plusieurs quartiers sans zone ne violent pas l'unicité. Dans `NeighborhoodAdmin`, un formulaire présente un `ChoiceField` construit à partir des zones du fichier JSON (« 56098 — Lanester »), plus un choix vide.

*Pourquoi pas des `choices` sur le modèle* : chaque changement de la liste des zones produirait une migration. *Pourquoi des identifiants officiels plutôt que des clés inventées* : ils existent déjà, sont stables et vérifiables. *Pourquoi pas le nom ou le pk* : un renommage casserait le lien sans prévenir, et les pk diffèrent entre la base locale et la prod.

### 4. Un module de construction et un gabarit partagés

`items/neighborhood_map.py` fournit trois éléments :
- `load_zones()` : lit le JSON une seule fois et le garde en mémoire au niveau du module ;
- `build_map(counts, selected, url_for)` : renvoie le contexte du gabarit, c'est-à-dire les zones (avec quartier associé, nombre, lien ou absence de lien, état sélectionné) et les entrées de l'équivalent texte (quartiers actifs, et quartiers désactivés dont le nombre est supérieur à 0, dans l'ordre `position, name`) ;
- deux fonctions de comptage :
  - pour le catalogue, `counts_for_items(page.object_list)` fait un `Counter` sur `owner.neighborhood_id`. Les objets de la page sont déjà chargés avec leur quartier, donc aucune requête de plus ;
  - pour la page « Le projet », `counts_for_queryset(Item.objects.available())` fait une agrégation `values("owner__neighborhood").annotate(Count("id"))`, en une seule requête.

`url_for(neighborhood)` est passé par l'appelant, puisque chaque page construit ses liens différemment. Le module se place dans l'application `items`, car il compte des objets, même si `Neighborhood` appartient à `accounts`.

Le gabarit `items/neighborhood_map.html` contient :
- un `<figure>` dont la légende (« Répartition des objets de cette page » ou la phrase de la page projet) est passée en paramètre ;
- un `<svg viewBox=… aria-hidden="true" focusable="false">`. Chaque zone liée y est un `<a href=… tabindex="-1">`, qui contient le `<path>`, un `<title>` (nom complet, affiché au survol) et deux `<text>` (nom court et nombre) ;
- l'équivalent texte en `<ul>`, avec un lien par quartier actif et `aria-current="true"` suivi de « (sélectionné) » pour le quartier sélectionné ;
- la mention des sources en `<small>`.

### 5. Plan masqué aux technologies d'assistance, liste toujours affichée

Les zones restent cliquables à la souris et au doigt, mais elles sont exclues du focus clavier et des lecteurs d'écran. Ces usages passent par la liste. On évite ainsi 10 arrêts de tabulation en double, et des liens SVG dont la restitution par les lecteurs d'écran est inégale. La liste est affichée sur tous les écrans, sans masquage par media query. Sur téléphone, elle compense la petite taille des zones (le Centre-ville fera environ 40 px de large), ce qui respecte l'exigence de cibles tactiles de `ui-foundation`.

### 6. Liens du catalogue : même méthode que les pastilles

On reprend le principe de `category_chips` : copier `request.GET`, retirer `page` et `neighborhood`, puis ajouter `neighborhood=<pk>`, sauf pour le quartier sélectionné, dont le lien retire justement ce filtre. Le quartier sélectionné est `form.cleaned_data["neighborhood"]`. On ne génère aucun lien pour un quartier désactivé : le formulaire le refuserait, et tous les filtres tomberaient.

### 7. Page « Le projet » : une vue fonction

La `TemplateView` de `config/urls.py` est remplacée par une vue `project` dans `items/views.py`. Le nom d'URL `project` ne change pas. La vue passe la carte au gabarit, et les liens pointent vers `{% url 'items:catalog' %}?neighborhood=<pk>`. La carte se place à la fin de la section « Comment ça marche ? ».

### 8. Style

Les règles s'ajoutent à `static/css/site.css` et utilisent les variables de `theme.css` :
- zones : remplissage clair uniforme et contour fin ;
- zone sélectionnée : contour de 3 px et nom en gras, avec un remplissage un peu plus soutenu en complément seulement ;
- zone sans quartier : remplissage neutre, sans nombre ;
- le texte des zones respecte un contraste d'au moins 4,5:1 avec leur remplissage ;
- le SVG occupe toute la largeur disponible (`width: 100%; height: auto`), avec une largeur maximale à fixer.

### 9. Données de démonstration

`load_demo_data` reprend les 10 vrais noms de zones, avec leur `map_key`, afin que la carte soit complète en local. Les membres de démonstration sont rattachés à ces nouveaux noms.

## Risks / Trade-offs

- **Trous ou chevauchements entre zones voisines.** Chaque contour est simplifié séparément, et les quartiers (Ville de Lorient) et les communes (IGN) n'ont pas exactement la même limite commune. → Tolérance basse, contour de 1 à 2 px qui masque les fentes, et contrôle visuel. Si ça reste visible, on passe par mapshaper (simplification qui préserve la topologie).
- **Une commune presque coupée par le cadre** (Caudan déborde largement au nord-est). → On ajuste le cadre, puis on vérifie que chaque zone garde dans le cadre la place pour son nom court et son nombre. Cette vérification est une tâche explicite.
- **Un 0 lu comme « personne ici » dans le catalogue**, puisque les nombres sont limités à la page. → La légende le dit explicitement. Ce choix produit a été fait en connaissance de cause.
- **Après le déploiement, aucune zone n'est encore associée en prod.** → Les zones s'affichent sans nombre ni lien et la liste reste correcte, donc rien ne casse. On associe ensuite les 10 zones dans l'admin (voir le plan de migration).
- **Poids de la page.** Environ 10 chemins de quelques dizaines de points, soit quelques Ko sur deux pages. C'est acceptable. Si le fichier dépasse environ 15 Ko, on augmente la tolérance de simplification.
- **Redécoupage officiel des quartiers par la ville.** → On relance le script, on vérifie les positions des libellés, puis on redéploie.
- **Libellé de la mention des sources.** → Vérifié à l'implémentation : les contours des communes viennent directement d'IGN ADMIN EXPRESS (Licence Ouverte 2.0) via la Géoplateforme, et non plus de l'API Découpage administratif (compilation sous ODbL). La mention « Contours : Ville de Lorient, IGN — Licence Ouverte 2.0 » est donc exacte.

## Migration Plan

1. Déployer, ce qui applique la migration qui ajoute le champ nullable, sans effet sur les données existantes.
2. Dans l'admin de prod, associer chacun des 10 quartiers à sa zone.
3. Vérifier la carte sur la page « Le projet » : la somme des nombres est égale au total du compteur de l'accueil.

Retour arrière : revenir au commit précédent. La migration est réversible, puisqu'elle ne fait qu'ajouter une colonne.
