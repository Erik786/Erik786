# Agents IA et fiabilité en production

Je suis Eric, fondateur de **[Klaam Studio](https://klaam.ai/)** et ancien directeur technique. J’accompagne les équipes qui veulent connecter des agents IA à leurs documents internes et à leurs logiciels métier, puis vérifier leur comportement en cas de panne.

**[Parler de votre projet sur GitHub](https://github.com/Erik786/Erik786/issues/new?template=project.yml)** · [English](https://github.com/Erik786/Erik786) · Missions à distance en France, en Suisse et aux États-Unis

## Trois incidents à reproduire avant la mise en production

| Problème | Ce que montre la démonstration |
| :--- | :--- |
| [**Une mise à jour ralentit les requêtes en français**](https://github.com/Erik786/Erik786/tree/main/canary) | Sur 2 000 requêtes simulées, la latence au 95ᵉ percentile reste à 400 ms au global. En français, elle passe à 1 200 ms. Le contrôle par langue recommande de revenir à la version précédente. |
| [**Un agent déclenche un remboursement trop tôt**](https://github.com/Erik786/Erik786/tree/main/evals) | La vérification des appels d’outils repère les actions avant validation, les doublons et les erreurs de devise ou d’espace de travail. |
| [**Le CRM enregistre une demande juste avant une panne**](https://github.com/Erik786/Erik786/tree/main/outbox) | Après la reprise, une seule fiche existe. Même si le premier processus revient en ligne, il ne peut plus valider la tâche reprise par un autre. |

Ces démonstrations, développées avec l’aide de l’IA, utilisent des données fictives. Les **23 tests** s’exécutent hors ligne avec Python 3.10 ou plus récent, sans dépendance externe.

```sh
git clone https://github.com/Erik786/Erik786.git
cd Erik786
python3 verify.py
```

## Travailler avec Klaam Studio

J’interviens sur l’évaluation des agents IA, la recherche dans vos documents privés (RAG), les intégrations AWS et le diagnostic d’incidents. À partir d’un exemple de panne et du résultat attendu, je peux livrer un test reproductible, un correctif ciblé et un plan de déploiement.

[Décrire votre besoin en français ou en anglais](https://github.com/Erik786/Erik786/issues/new?template=project.yml) · Les échanges GitHub sont publics. Merci de garder les données clients, journaux et identifiants confidentiels.
