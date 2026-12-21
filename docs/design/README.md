# Design

Ce dossier rassemble tout ce qui définit l'expérience et l'apparence de Kerentheque.

## Organisation

| Chemin | Contenu |
| --- | --- |
| [`design-system/`](design-system/) | Le design system : règles d'usage ([`DESIGN.md`](design-system/DESIGN.md)), tokens (`tokens.css`, `tokens.json`), polices et icônes ([`icons/README.md`](design-system/icons/README.md)). |
| [`maquettes/`](maquettes/) | Maquettes et prototypes HTML qui ont servi de référence visuelle. |

À venir, au fil des besoins :

- **Principes UX** : ce qui guide les choix d'interface (confiance, lisibilité, accessibilité).
- **Parcours** : les parcours clés (s'inscrire, proposer un objet, demander un prêt).
- **Conventions UI** : les composants de l'application et leur usage.

## Le design system est servi par l'application

`design-system/` n'est pas que de la documentation : Django le sert tel quel sous
`/static/design-system/` (voir `STATICFILES_DIRS` dans `config/settings.py`). Les templates
chargent `tokens.css`, les polices et les icônes depuis ce dossier.

Conséquences :

- C'est la **source unique** du design system : on le modifie ici, pas dans une copie.
- Renommer ou déplacer un fichier de `design-system/` casse l'application : vérifier les
  références dans `templates/`, `static/css/` et `items/templatetags/category_icons.py`.
- Ne pas exclure `docs/` du build Docker (`.dockerignore`) : `collectstatic` en a besoin.
- Les autres fichiers de `docs/design/` (comme ce README ou les maquettes) ne sont pas servis.
