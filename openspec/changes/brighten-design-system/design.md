## Context

- Maquette validée : `/mnt/project-files/design-gai/` (capture avant, maquette ordinateur et mobile).
- Contrastes calculés pour les nouvelles teintes. `ink` donne 12,2:1 sur `coral-tint` et 12,7:1 sur `lagoon-tint`. `ink-muted` donne 5,1 et 5,3. L'icône `brand` donne 4,8 et 4,9. La pastille `coral` avec texte `ink` donne 4,5:1.

## Decisions

### 1. Une classe de teinte unique, `tint-*`
Le filtre `category_icon` renvoie `tint-brand`, `tint-accent`, `tint-coral` ou `tint-lagoon`. La même classe colore la vignette, l'étiquette et la pastille, donc une catégorie garde la même couleur partout. *Alternative écartée* : une classe par composant (`thumb-*`, `tag-*`, `chip-*`), qui triplerait la table.

### 2. Les pastilles sont des liens, pas un champ
Chaque pastille est un lien GET qui garde `q` et `neighborhood`, remplace `category` et retire `page`. « Toutes » retire la catégorie. Le formulaire de recherche garde la catégorie choisie dans un champ caché. Ça fonctionne sans JavaScript, et l'URL reste partageable. La pastille active porte `aria-current="page"`.

### 3. Carte entièrement cliquable par un lien étiré
Le lien du nom de l'objet reçoit un `::after` positionné sur toute la carte, et le titre reste l'unique lien annoncé. Ce n'est fait que dans le catalogue : les cartes de « Mes objets » contiennent d'autres liens (Modifier, Supprimer).

### 4. Bloc soleil sans nouvelle zone `brand`
Le bloc est en `accent-tint`, et le bandeau reste la seule zone `brand` pleine de l'accueil. Le bouton « Ajouter un objet » garde le style principal (`brand`).
