<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/ai-fr.svg" width="100%" alt="Eric G. — Agents IA, RAG et évaluation, fondateur de Klaam Studio"></a>

**[Parler de votre projet IA ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [Tests Python et Docker](https://github.com/Erik786/Erik786/actions/workflows/verify.yml) &nbsp; · &nbsp; [English version](https://github.com/Erik786/Erik786)

Je développe des **agents IA qui s’appuient sur des documents privés et agissent via des API**. Je définis ce que chaque agent peut lire, les actions qui exigent une validation et les contrôles à effectuer sur ses appels d’outils.

## Systèmes multi-agents, RAG privé et évaluation

**[Orchestration multi-agents](https://klaam.ai/work/agent-fleet/)**  
Chez Klaam Studio, nous pilotons **une trentaine d’agents spécialisés**. Ils communiquent via NATS et partagent un graphe de connaissances dans Neo4j. Des superviseurs limitent les dépenses et chaque modification du code doit être relue avant sa fusion.

**[RAG privé et graphes de connaissances](https://klaam.ai/work/private-knowledge/)**  
Avec LangGraph, PostgreSQL et Neo4j, je relie les agents aux connaissances internes. Je sépare les documents par client et par métier. Pour la recherche bilingue, je filtre les textes par espace de travail et date d’application avant de les classer. Même un texte très pertinent peut être périmé.

**[Évaluation des LLM et des appels d’outils](https://github.com/Erik786/Erik786/tree/main/evals)**  
Je vérifie les paramètres, l’ordre des validations et le résultat de chaque action. Dans un test, l’agent corrige le montant d’un remboursement mais se trompe de facture. Le taux de réussite reste identique. L’évaluateur repère la nouvelle erreur.

## Quand un système RAG doit-il s’abstenir ?

Un salarié demande sous quel délai signaler du matériel endommagé. Les procédures française et anglaise sont toutes deux en vigueur, mais elles indiquent des délais différents.

<a href="https://github.com/Erik786/Erik786/tree/main/retrieval"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/policy-fr.svg" width="100%" alt="IT-12, section 3, indique 24 heures. OPS-08, section 1.3, indique 48 heures. Le système cite les deux textes sans choisir de délai."></a>

Mon [test de recherche documentaire](https://github.com/Erik786/Erik786/blob/main/retrieval/test_retrieve.py) vérifie que la décision reste identique lorsqu’on inverse l’ordre des textes. Le système cite les deux sources et laisse la question du délai ouverte.

### Comment je teste les agents avant le déploiement

- **[Appels d’outils](https://github.com/Erik786/Erik786/tree/main/evals)** · Rejouer six scénarios de remboursement en français et en anglais pour repérer une action prématurée, un doublon et une erreur d’espace de travail et de devise.
- **[Reprise après incident](https://github.com/Erik786/Erik786/tree/main/outbox)** · Simuler une panne après l’enregistrement d’un ticket dans le CRM. Relancer la requête avec le même identifiant et vérifier qu’un seul ticket existe.
- **[Évaluation multilingue](https://github.com/Erik786/Erik786/tree/main/canary)** · Analyser 2 000 requêtes simulées par langue. La latence au 95ᵉ percentile triple en français alors qu’elle reste à 400 ms au global.

Ces quatre exemples développés avec l’aide de l’IA utilisent des données fictives, des traces d’exécution et une recherche lexicale. Ils testent des décisions précises hors ligne, sans interroger de modèle.

<details>
<summary><strong>Lancer les quatre exemples et les 35 tests</strong> · Python 3.10+ · Bibliothèque standard</summary>

Clonez le dépôt et lancez les vérifications sans clé API.

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 verify.py
```

Pour lancer les tests dans un conteneur après le clonage, construisez l’image depuis la racine du dépôt. Les tests utilisent un compte sans privilèges et créent les fichiers SQLite temporaires dans `/tmp`.

```sh
docker build -t erik786-checks .
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=64m erik786-checks
```

[Lire le script de vérification](https://github.com/Erik786/Erik786/blob/main/verify.py) · [Consulter les résultats Python et Docker](https://github.com/Erik786/Erik786/actions/runs/51936275493)

</details>

## Travailler avec moi

J’accompagne les équipes qui souhaitent orchestrer plusieurs agents, construire un système RAG privé ou évaluer leurs LLM en français et en anglais. Décrivez une décision que votre agent doit prendre et ce qui pourrait la rendre risquée.

**[Présenter votre projet IA sur GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Cet échange est public. Merci de garder confidentiels les noms, données clients, journaux et identifiants.
