## Context

- La police de titre est déclarée une seule fois dans `docs/design/design-system/tokens.css` (`@font-face` et variable `--font-display`). Django sert ce dossier sous `/static/design-system/`.
- Elle est utilisée à six endroits : les classes `.display` et `.title` de `tokens.css`, les titres `h1` et `h2` (`static/css/theme.css`), le gros chiffre du compteur et son libellé, et le titre des cartes d'objet (`static/css/site.css`).
- Shantell Sans est une police variable à plusieurs axes : graisse (`wght`, 300 à 800), informalité (`INFM`), rebond (`BNCE`) et espacement (`SPAC`). Par défaut, `INFM` vaut 0. La graisse se règle avec `font-weight`. Les autres axes ne se règlent qu'avec `font-variation-settings`.
- En production, WhiteNoise (`CompressedManifestStaticFilesStorage`) renomme les fichiers statiques avec une empreinte et les compresse (gzip, brotli). Les fichiers `.ttf` sont compressés, contrairement aux `.woff2`, qui le sont déjà.
- Référence visuelle : la planche comparative du 24 décembre 2026 (Outfit face à Shantell Sans en INFM 0, 50 et 100).

## Goals / Non-Goals

**Goals:**
- Une seule source pour la valeur d'informalité : la changer plus tard ne doit toucher qu'une ligne.
- Le rendu des titres dans l'application correspond à la colonne « INFM 50 » de la planche.

**Non-Goals:**
- Convertir les polices en `woff2` ou en extraire un sous-ensemble : il faudrait fonttools, donc une nouvelle dépendance.
- Utiliser les axes `BNCE` (rebond) et `SPAC` (espacement), ou la version italique.
- Toucher à la police de lecture (Atkinson Hyperlegible Next) ou à l'échelle des tailles.

## Decisions

### 1. Un token `--font-display-variation`, appliqué à chaque usage de la police de titre
`tokens.css` déclare `--font-display-variation: "INFM" 50;` à côté de `--font-display`. Chaque règle qui pose `font-family: var(--font-display)` pose aussi `font-variation-settings: var(--font-display-variation)`. Cela concerne `.display`, `.title`, `h1, h2`, `.item-counter-number`, `.item-counter-label` et `.item-card h3`.

*Pourquoi* : la valeur vit à un seul endroit, et les deux propriétés vont toujours ensemble, ce qui est facile à relire.
*Alternatives écartées* :
- Le descripteur `font-variation-settings` dans `@font-face` : il réglerait la police une fois pour toutes, mais les navigateurs le prennent mal en charge.
- Une version statique de la police figée à INFM 50 : il faudrait fonttools pour la produire, et on perdrait la possibilité de changer la valeur sans régénérer le fichier.

*Point d'attention* : on ne met jamais `"wght"` dans ce token. La graisse reste pilotée par `font-weight`, sinon les graisses par style ne s'appliqueraient plus.

### 2. Sous-ensemble latin publié par Google Fonts, en `.woff2`
Le fichier variable officiel (`ShantellSans[BNCE,INFM,SPAC,wght].ttf`, dépôt `google/fonts`, `ofl/shantellsans`) pèse 1,25 Mo, car il couvre aussi le cyrillique et le vietnamien. On sert à la place le sous-ensemble « latin » que Google Fonts publie sur `fonts.gstatic.com` (version v13, 146 Ko). Il garde les axes variables, dont `INFM`, et couvre le français : accents, Œœ, guillemets, apostrophe typographique, €. Il est enregistré sous `fonts/ShantellSans-Variable-latin.woff2`, et sa licence sous `fonts/ShantellSans-OFL.txt`.

*Pourquoi ce choix (décidé par Maël le 24 décembre 2026)* : un fichier aussi léger qu'Outfit, sans nouvel outil.
*Contrepartie* : ce fichier est dérivé par Google et ne se régénère pas depuis la source officielle. Pour une nouvelle version, on reprend l'URL du sous-ensemble « latin » dans la feuille CSS que Google Fonts renvoie pour `Shantell Sans`. La source est notée dans `DESIGN.md`. Un caractère hors de ce sous-ensemble s'affiche dans la police de repli.
*Alternatives écartées* :
- le fichier officiel complet : 12 fois plus lourd qu'Outfit ;
- un sous-ensemble sur mesure produit avec fonttools : plus léger, mais un outil et une étape de plus.

*Pourquoi la licence* : l'OFL demande que la licence accompagne la police quand on la redistribue, et servir la police depuis le site en est une. Atkinson n'a pas encore la sienne dans le dossier ; c'est à régler à part.

### 3. Graisses et approche de lettres reprises de la planche

| Usage | Avant (Outfit) | Après (Shantell Sans) |
|---|---|---|
| `display` / `h1` | 700, -0,02em | 800, -0,01em |
| `title` / `h2` / libellé du compteur / titre de carte | 600, -0,01em | 700, 0 |
| Compteur | 800, -0,03em | 800, -0,03em (inchangé) |

Les tailles et les hauteurs de ligne ne changent pas.

### 4. Pile de repli : `"Shantell Sans", "Segoe UI", system-ui, sans-serif`
On retire « Avenir Next », choisi pour sa proximité avec Outfit, qui ne ressemble pas à Shantell Sans. Aucune police système ne lui ressemble : le repli vise seulement une sans-serif propre pendant le chargement (`font-display: swap`).

### 5. Outfit est supprimée, pas conservée
Aucune autre référence ne l'utilise, et la garder ajouterait un fichier mort de 108 Ko. L'historique git suffit pour revenir en arrière.

## Risks / Trade-offs

- [Un usage de la police de titre oublie `font-variation-settings`, et ce titre s'affiche en INFM 0, plus sage que les autres] → Rechercher toutes les occurrences de `--font-display` dans le CSS, puis vérifier visuellement l'accueil, une carte d'objet et une page d'erreur.
- [Le fichier variable pèse plus lourd qu'Outfit, car il porte quatre axes] → Mesurer sa taille, brute et compressée en brotli. Si l'écart est gênant, proposer séparément le passage en `woff2` ou en sous-ensemble (dépendance à valider).
- [Police plus large : un long titre passe sur une ligne de plus sur mobile] → Vérifier à 360px de large les titres les plus longs (« Politique de confidentialité », « À qui vos coordonnées sont transmises »). Une ligne de plus est acceptable, un mot coupé ne l'est pas.
- [Le ton informel dessert les écrans sérieux] → Le risque a été jugé acceptable à INFM 50 sur la planche (encadré « Supprimer mon compte ? »). Le token permet de baisser la valeur en une ligne.

## Migration Plan

Il n'y a que des fichiers statiques à modifier. Le déploiement Railway habituel suffit : `collectstatic` produit de nouveaux noms à empreinte, donc les navigateurs ne garderont pas l'ancienne police en cache. Retour arrière : `git revert` du commit, puis redéploiement.
