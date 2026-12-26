<a href="https://klaam.ai/"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/eric-fr.svg" width="100%" alt="Eric G. — Ingénierie des systèmes IA et fondateur de Klaam Studio"></a>

**[Parler de votre projet sur GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** &nbsp; · &nbsp; [Klaam Studio](https://klaam.ai/) &nbsp; · &nbsp; [Tests Python et Docker](https://github.com/Erik786/Erik786/actions/workflows/verify.yml) &nbsp; · &nbsp; [English version](https://github.com/Erik786/Erik786)

Je conçois des agents IA et je teste les conséquences de leurs erreurs. Chez **[Klaam Studio](https://klaam.ai/)**, nous utilisons [une trentaine d’agents spécialisés](https://klaam.ai/work/agent-fleet/). Ils partagent un graphe de connaissances et échangent des messages via NATS. Ils peuvent proposer du code, mais chaque modification doit être relue avant d’intégrer la branche `main`.

## Projets du studio

**[Solventis](https://klaam.ai/work/solventis/) · Suisse** &nbsp; *Produit interne en développement*  
Cinq agents interviennent dans le recouvrement de factures de santé. Une machine à états et un moteur de règles écrit en Rust déterminent quelle action est autorisée à chaque étape.

**[LeFinancement.re](https://klaam.ai/work/lefinancement-re/) · France** &nbsp; *Mission client*  
Pour ce réseau de courtiers réunionnais, le studio a intégré un [assistant IA](https://klaam.ai/work/ayo/) au parcours des emprunteurs, développé une application iOS pour les apporteurs d’affaires et connecté SharePoint et Outlook.

**[Frame](https://klaam.ai/work/frame/) · États-Unis** &nbsp; *Mission client*  
Des démonstrations interactives permettent aux visiteurs de tester les fonctions IA d’un outil de productivité directement sur le site de la jeune entreprise.

## Déploieriez-vous cette version ?

Dans cette simulation, le temps de réponse au 95ᵉ percentile reste à **400 ms** d’une version à l’autre. En répartissant les 2 000 requêtes par langue, on découvre un problème.

<a href="https://github.com/Erik786/Erik786/tree/main/canary"><img src="https://raw.githubusercontent.com/Erik786/Erik786/main/media/p95-fr.svg" width="100%" alt="La nouvelle version affiche une latence p95 de 400 ms au global, 400 ms en anglais et 1 200 ms en français. Le seuil est de 800 ms."></a>

**Je reviendrais à la version précédente.** Les requêtes en français ne représentent que 10 % du trafic. Leur latence p95 a triplé et leur taux d’échec est passé de 1 % à 10 %. [Reproduire le diagnostic](https://github.com/Erik786/Erik786/tree/main/canary) ou [reproduire une erreur d’arrondi et vérifier le correctif](https://github.com/Erik786/Erik786/blob/main/canary/BOUNDARY.md).

### Trois autres cas à reproduire

- **[Évaluation d’agents](https://github.com/Erik786/Erik786/tree/main/evals)** · Un agent annonce un remboursement réussi. Les traces simulées permettent de repérer une validation manquante, un doublon ou une erreur de devise.
- **[Recherche documentaire bilingue](https://github.com/Erik786/Erik786/tree/main/retrieval)** · Un document indique 24 heures, l’autre 48. Le programme sélectionne les textes applicables à la date et à l’espace de travail, cite les deux sources et signale le désaccord.
- **[Fiabilité des API](https://github.com/Erik786/Erik786/tree/main/outbox)** · Le CRM enregistre un ticket juste avant une panne. Après la relance de la requête, le test vérifie qu’il n’existe qu’un seul ticket.

<details>
<summary><strong>Lancer les quatre exemples et les 35 tests</strong> · Python 3.10+ · Bibliothèque standard</summary>

Ces exemples développés avec l’aide de l’IA utilisent des données fictives. Après le clonage, les vérifications fonctionnent hors ligne, sans clé API ni modèle externe.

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

J’interviens en français et en anglais sur **l’évaluation d’agents IA, la recherche dans vos documents internes et les intégrations AWS**. Décrivez ce que le système doit faire et l’erreur qu’il ne doit jamais commettre.

**[Présenter votre projet sur GitHub ↗](https://github.com/Erik786/Erik786/issues/new?template=project.yml)**  
Cet échange est public. Merci de garder confidentiels les noms, données clients, journaux et identifiants.
