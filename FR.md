<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/ai-fr.svg" width="100%" alt="Eric G. — Agents IA, RAG et évaluation. Fondateur de Klaam Studio."></a>

**[Explorer le labo RAG ↗](https://github.com/Erik786/Erik786/tree/main/agent-lab)** &nbsp; · &nbsp; [Contact sur GitHub](https://github.com/Erik786/Erik786/issues/new?template=project.yml) &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [English](https://github.com/Erik786/Erik786)

Je conçois des **systèmes multi-agents, des solutions de RAG privé et des évaluations de LLM**. Chez Klaam Studio, nous pilotons [une trentaine d’agents spécialisés](https://klaam.ai/work/agent-fleet/). Je définis comment ils partagent leurs connaissances, quand ils peuvent appeler un outil et quelles décisions exigent une validation humaine.

## Que cache un score de 24 sur 30 ?

J’ai comparé cinq méthodes de recherche sur 30 notes de frais fictives en français et en anglais. Pour réussir, il faut la bonne décision **et** la liste exacte des sources applicables. BM25 enrichi d’un lexique bilingue et MiniLM multilingue réussissent chacun 24 cas. Seuls 22 succès sont communs.

<a href="https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/score-fr.svg" width="100%" alt="BM25 enrichi et MiniLM réussissent chacun 24 cas sur 30. Les résultats diffèrent sur les cas 6, 18, 22 et 26."></a>

MiniLM rate **une contradiction** entre deux règles et envoie **quatre dossiers** à tort en validation humaine. Le lexique rate **deux contradictions** et envoie **deux dossiers** à tort. Avant de choisir une méthode, j’évaluerais le coût de chaque erreur pour l’équipe.

<details>
<summary><strong>Testez le cas 21</strong> · Un salarié paie 18 € pour stationner à la gare. Les cinq méthodes transmettent la demande pour validation. Ont-elles réussi ?</summary>

**Les cinq échouent.** Elles citent le plafond de 85 € applicable au billet de train. Le stationnement est plafonné à 18 €. Les deux règles aboutissent ici à la même décision. À 18,01 €, l’erreur change le résultat.

[Examiner les cinq traces](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md#q21) · [Voir le cas du parking de l’hôtel à 18,01 €](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md#q22)

</details>

**[Examiner les 150 prédictions](https://github.com/Erik786/Erik786/blob/main/agent-lab/REPORT.md)** · [Code de classement](https://github.com/Erik786/Erik786/blob/main/agent-lab/benchmark.py) · [Exécution de MiniLM](https://github.com/Erik786/Erik786/actions/runs/51939134059) · [56 tests automatisés](https://github.com/Erik786/Erik786/actions/runs/51939346482)

## Comment je conçois les agents

**[Orchestration et mémoire partagée](https://klaam.ai/work/agent-fleet/)**  
J’utilise NATS pour les échanges entre agents et Neo4j pour les connaissances partagées. Chaque agent a un rôle défini. Des superviseurs limitent les dépenses et chaque modification du code doit être relue avant sa fusion.

**[RAG privé et graphes de connaissances](https://klaam.ai/work/private-knowledge/)**  
Je relie LangGraph à PostgreSQL et Neo4j. Je filtre les documents par client et date d’application avant de les classer, puis je recherche les contradictions avant toute action. [Examiner un test d’abstention bilingue](https://github.com/Erik786/Erik786/tree/main/retrieval).

**[Validation humaine et appels d’outils](https://github.com/Erik786/Erik786/blob/main/agent-lab/gate.py)**  
L’accord porte sur un montant, des sources et une version précise de la demande. Un changement d’un centime invalide la validation. Dans la simulation SQLite, relancer la demande approuvée ne crée aucun doublon.

**[Évaluation des LLM et mise en production](https://github.com/Erik786/Erik786/tree/main/evals)**  
Je vérifie l’ordre et les paramètres des appels d’outils, puis les résultats par langue. Sur [2 000 requêtes simulées](https://github.com/Erik786/Erik786/tree/main/canary), la latence au 95ᵉ percentile triple en français, mais reste à 400 ms au global.

<details>
<summary><strong>Reproduire le comparatif et les contrôles d’approbation</strong> · Python 3.11+ · Hors ligne</summary>

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 -B verify.py
cd agent-lab
python3 -B -m unittest discover
python3 -B benchmark.py --scores scores.json
python3 -B demo.py --simulate-approval
```

[Recalculer les représentations vectorielles sur CPU](https://github.com/Erik786/Erik786/tree/main/agent-lab#recompute-embeddings-on-cpu) · [Tester la reprise d’une requête API](https://github.com/Erik786/Erik786/tree/main/outbox)

Ces exemples conçus avec l’aide de l’IA utilisent des données fictives. Le laboratoire combine un modèle de représentation vectorielle et des règles déterministes. Il ne mesure pas la génération de texte et n’exécute aucun paiement.

</details>

## Travailler avec moi

J’interviens en français et en anglais sur l’architecture multi-agents, le RAG privé et l’évaluation. Décrivez une décision que votre agent doit prendre et l’erreur qu’il ne doit jamais commettre.

**[Présenter votre projet IA sur GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Les échanges sont publics. Merci de garder confidentiels les noms, données clients, journaux et identifiants.
