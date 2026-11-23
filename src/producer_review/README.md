# `producer_review/` · Propositions et décisions traçables

> **Rien n'est modifié sans l'accord du producteur**, et chaque accord est traçable.

## Fichier

| Fichier | Rôle |
|---|---|
| [`decisions.py`](decisions.py) | Crée et révise les propositions à partir de l'appariement, enregistre les décisions, applique les ajustements |
| [`revision_digest.py`](revision_digest.py) | Calcule et vérifie l'empreinte canonique d'une révision, avec compatibilité des anciennes décisions |
| [`broadcast.py`](broadcast.py) | Conseils au producteur avant diffusion (étape 4) : repères sur la loi et la santé du public, calculés par des règles fixes, et mention santé proposée dans le lecteur |

## Le cycle d'une proposition

```mermaid
stateDiagram-v2
    [*] --> en_attente : appariement
    en_attente --> approuvee : Accepter
    en_attente --> refusee : Refuser
    en_attente --> ajustement_demande : Ajuster (décaler, réduire, changer de produit ou d'intervalle)
    ajustement_demande --> en_attente : nouvelle révision
    approuvee --> en_attente : Proposer une modification
    refusee --> en_attente : Proposer une modification
```

## Traçabilité
- Chaque décision enregistre **l'approbateur, la date, le commentaire** et l'**empreinte SHA-256 complète** de la
  révision décidée : produit, intervalle, mode, taille, surface, région et alignement temporel.
- Une décision n'est reconnue comme valide que si son empreinte correspond encore au contenu de la révision.
- Les anciennes décisions à empreinte tronquée restent lisibles grâce à la version 1 du calcul.
- Une révision modifiée après approbation **n'hérite pas** de l'accord : elle doit être décidée à son tour.
- Chaque proposition garde son **origine** (placement de l'étape 1, score, raison) et l'historique complet.
- Un refus ne déclenche aucun rendu ; seule une révision approuvée peut être générée et intégrée.

📖 Détails : [docs/etapes/2-produits-et-guard.md](../../docs/etapes/2-produits-et-guard.md)
