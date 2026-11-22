# Éthique 360 · six angles, des mécanismes concrets

SceneLine n'ajoute pas l'éthique après coup : chaque angle du cahier des charges correspond à un
**comportement du code**, visible dans l'interface. Chaque étape affiche en tête les angles qu'elle sollicite,
et la page **Éthique 360** de l'application relie chaque engagement à l'endroit où le vérifier.

```mermaid
flowchart LR
    subgraph E1["1 · Analyse"]
      D1[Données] --- R1[Droits] --- C1[Cultures] --- P1[Planète]
    end
    subgraph E2["2 · Produits"]
      CR2[Créateurs] --- C2[Cultures] --- R2[Droits] --- D2[Données]
    end
    subgraph E3["3 · Génération"]
      CR3[Créateurs] --- R3[Droits] --- P3[Planète]
    end
    subgraph E4["4 · Intégration"]
      T4[Transparence] --- CR4[Créateurs] --- R4[Droits]
    end
    E1 --> E2 --> E3 --> E4
```

---

## 1 · Les créateurs : *qui garde la main ?*

| Mécanisme | Où dans le code |
|---|---|
| Rien n'est modifié sans l'accord du producteur : Accepter, Refuser, Ajuster, Retenir, Choisir une autre surface | [`producer_review/decisions.py`](../src/producer_review/decisions.py) · `decide()` |
| Un intervalle écarté pour un **avis** (score, visibilité, gêne pour l'action) peut être retenu par le producteur, avec une confirmation **enregistrée** ; un titre, une scène protégée ou l'absence de surface ne le peuvent **jamais** | [`server/app.py`](../src/server/app.py) · `hard_rejection()` |
| Le producteur exclut des catégories et des intervalles, et déclare le contexte | [`video_analyzer/context.py`](../src/video_analyzer/context.py) |
| Chaque décision est **attribuée, datée et liée à la révision complète par une empreinte SHA-256 vérifiée**, dans un journal | [`producer_review/revision_digest.py`](../src/producer_review/revision_digest.py) · `digest()` |
| La vidéo originale n'est **jamais modifiée** ; une révision modifiée après approbation doit être décidée à nouveau | [`integration/render.py`](../src/integration/render.py) |
| Les règles de décision sont du code lisible, pas le texte libre d'un modèle | [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) · `classify()` |

## 2 · Les droits : *consentement, droits d'auteur, droit à l'image*

| Mécanisme | Où dans le code |
|---|---|
| **Deux autorisations obligatoires** à l'import (traiter l'œuvre ; envoyer des images à Gemini), horodatées | [`video_analyzer/context.py`](../src/video_analyzer/context.py), [`web/index.html`](../src/web/index.html) |
| Chaque visuel de produit exige une **provenance et une licence déclarées** | [`product_matcher/catalog.py`](../src/product_matcher/catalog.py) |
| Envoi à Kling : **accord par placement**, vérifié côté serveur | [`generation/kling.py`](../src/generation/kling.py) · `start()` |
| Le relevé rappelle qu'il ne remplace pas les obligations légales de signalement | [`integration/render.py`](../src/integration/render.py) |

## 3 · Les données : *d'où viennent-elles, où vont-elles ?*

| Mécanisme | Où dans le code |
|---|---|
| Plans et images sont calculés **en local**, comme la transcription du français ; vers Gemini ne partent que des images échantillonnées, le dialogue voisin et, **si le producteur choisit la darija ou l'arabe**, la piste audio à transcrire | [`video_analyzer/analyze.py`](../src/video_analyzer/analyze.py), [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) |
| Les **scènes protégées ne sont jamais envoyées** à la recherche de surface | [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) |
| Le modèle utilisé, le nombre d'appels et d'images envoyées sont **affichés** | `metrics` dans `sceneline.json` |
| La clé Kling de SceneLine reste **sur le serveur**, jamais affichée ni dans un journal ni dans le dépôt (une clé personnelle reste **en mémoire**) ; le plan n'est servi que par un lien aléatoire éphémère | [`generation/kling.py`](../src/generation/kling.py), [`server/app.py`](../src/server/app.py) · `before_request` |
| Tous les fichiers restent dans le dossier du projet | `output/web-runs/<id>/` |

## 4 · Cultures et langues : *quelles cultures le modèle met-il en avant, ou efface-t-il ?*

| Mécanisme | Où dans le code |
|---|---|
| **Cultural Integrity Guard** : cinq critères (historique, culturel, narratif, sensibilité, intention artistique), risque faible / moyen / élevé, justification pour chacun | [`cultural_guard/guard.py`](../src/cultural_guard/guard.py) · `assess()` |
| Scènes sacrées, traditionnelles, commémoratives, sensibles, titres et génériques **protégés** : aucun placement | [`cultural_guard/guard.py`](../src/cultural_guard/guard.py) · `assess_scene()` |
| **Cohérence géographique** : le lieu est déclaré, chaque produit porte une origine et des marchés visés ; un produit hors marché est écarté | [`cultural_guard/guard.py`](../src/cultural_guard/guard.py) · `geographic()` |
| **La darija tunisienne est transcrite pour de vrai** : réplique d'origine en caractères arabes et traduction française, au lieu d'un français inventé par un modèle qui ne la comprend pas | [`video_analyzer/transcribe.py`](../src/video_analyzer/transcribe.py) |
| **La langue parlée ne décide jamais du pays** de l'histoire : une œuvre francophone peut se passer à Tunis, Dakar ou Montréal | [`cultural_guard/guard.py`](../src/cultural_guard/guard.py) · `setting_country()` |
| Une scène est protégée seulement au moment sensible, pas sur tout le thème de l'œuvre | prompt de scènes, [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) |

## 5 · La transparence : *le public sait-il ce qui a été généré ?*

| Mécanisme | Où dans le code |
|---|---|
| Pictogramme **« P »** de placement dans le lecteur pendant toute la durée du placement (« Placement virtuel · [Produit] » au survol), discret pour ne pas gêner le spectateur | [`web/compare.js`](../src/web/compare.js) |
| **Relevé des modifications** : produit, intervalle, empreinte, approbateur, date, outil, audio, avertissements, `generated_by_sceneline: false` | [`integration/render.py`](../src/integration/render.py) |
| Repères jaunes sur la frise : où la vidéo a été modifiée | [`web/compare.js`](../src/web/compare.js) |
| Chaque proposition explique **pourquoi** cette surface, ce produit, ce risque | [`web/products.js`](../src/web/products.js) |
| L'application dit aussi **ce qu'elle ne fait pas** (page Éthique 360) | [`web/ethics.js`](../src/web/ethics.js) |

## 6 · La planète : *quel coût énergétique pour quel bénéfice ?*

| Mécanisme | Où dans le code |
|---|---|
| **Aucune génération spéculative** : une vidéo n'est générée que pour un placement approuvé, un par un | [`generation/kling.py`](../src/generation/kling.py), [`generation/kit.py`](../src/generation/kit.py) |
| Le travail lourd est **local** ; le modèle léger traite les appels nombreux ; le modèle complet ne sert qu'au contexte | [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) |
| Un appel par intervalle, **scores mis en cache** : un nouveau sponsor ne recalcule que les paires nouvelles | [`product_matcher/matching.py`](../src/product_matcher/matching.py) |
| Les scènes protégées et les intervalles exclus ne coûtent aucun appel | [`video_analyzer/understand.py`](../src/video_analyzer/understand.py) |
| Le nombre d'appels et d'images envoyées est affiché | `metrics` |

---

## En une phrase
> **L'IA propose. Le créateur décide. Le spectateur est informé.**
