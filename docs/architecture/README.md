# Architecture

Ce dossier explique **comment** l'application est construite et **pourquoi** elle l'est ainsi.

## Ce qu'on y range

- **Vue d'ensemble** (`overview.md`, à écrire) : les briques (Django, SQLite, Pico CSS, déploiement Railway),
  les applications Django et leurs responsabilités, les flux principaux.
- **ADR** (*Architecture Decision Records*) dans `adr/` : une décision structurante par fichier.

## Format d'un ADR

Fichier court nommé `adr/NNNN-titre-court.md` (numérotation continue, jamais réutilisée) :

```markdown
# NNNN. Titre de la décision

- Date : AAAA-MM-JJ
- Statut : proposée | acceptée | remplacée par NNNN

## Contexte
Le problème et les contraintes du moment.

## Décision
Le choix retenu.

## Alternatives rejetées
Les autres options et pourquoi elles ont été écartées.
```

Un ADR accepté ne se réécrit pas : si la décision change, on en écrit un nouveau qui remplace l'ancien.
