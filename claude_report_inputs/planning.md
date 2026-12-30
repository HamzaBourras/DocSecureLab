# **Planning général du projet DocSecure Lab**

Le projet sera organisé en **8 phases principales**, depuis la finalisation du développement jusqu'à la préparation de la soutenance.

## **1. Planning global des phases**

1. **Phase 1 — Finalisation et validation de l'application fonctionnelle (V0)**
   - Finalisation du développement P2.1 à P2.7.
   - Correction des anomalies restantes.
   - Validation des tests Backend, Frontend et Integration.
   - Vérification fonctionnelle des rôles USER et ADMIN.
   - Validation de l'architecture et de la documentation technique.
2. **Phase 2 — Préparation du laboratoire vulnérable (V1)**
   - Définition des vulnérabilités à introduire.
   - Association des vulnérabilités aux scénarios LAB-01 à LAB-08.
   - Préparation des comptes et données fictives.
   - Introduction des vulnérabilités intentionnelles.
   - Tests de reproductibilité des vulnérabilités.
   - Conservation d'une version V1 vulnérable de référence.
3. **Phase 3 — Préparation du rapport technique**
   - Contexte et objectifs.
   - Architecture applicative.
   - Fonctionnalités développées.
   - Modélisation des menaces (STRIDE).
   - Méthodologie d'audit.
   - Préparation des sections destinées aux résultats des outils et à la matrice ASVS.
4. **Phase 4 — Audit offensif et analyse des résultats**
   - Audit manuel avec Burp Suite Community.
   - Analyse avec OWASP ZAP.
   - Analyse statique avec Semgrep.
   - Tests API avec Schemathesis.
   - Vérification des exigences OWASP ASVS.
   - Exploitation contrôlée et collecte des preuves.
   - Confirmation et classification des vulnérabilités.
5. **Phase 5 — Rédaction des fiches de vulnérabilités et du rapport d'audit**
   - Description de chaque vulnérabilité.
   - Localisation dans le code.
   - Scénario d'exploitation.
   - Preuves et captures d'écran.
   - Gravité, impact et recommandations.
   - Consolidation des résultats dans le rapport technique global.
6. **Phase 6 — Remédiation et sécurisation de l'application (V2)**
   - Création d'une branche Git par vulnérabilité.
   - Correction des vulnérabilités.
   - Ajout de tests de non-régression.
   - Vérification des protections.
   - Pull Requests et revue du code.
   - Intégration des corrections dans la branche commune.
   - Validation globale de V2.
7. **Phase 7 — Finalisation des livrables**
   - Finalisation du rapport technique.
   - Comparaison des résultats avant/après correction.
   - Validation de la matrice ASVS.
   - Préparation des preuves finales.
   - Organisation du dépôt GitHub.
   - Vérification de la cohérence de tous les livrables.
8. **Phase 8 — Préparation de la démonstration et de la soutenance**
   - Choix d'un scénario principal de démonstration.
   - Préparation de la démonstration V1 (exploitation).
   - Présentation de l'impact de la vulnérabilité.
   - Présentation de la correction dans V2.
   - Vérification de la correction.
   - Création de la présentation PowerPoint.
   - Préparation de la soutenance et répétition.

## **2. Répartition du travail entre les deux personnes**

Je recommande une répartition équilibrée : chacun prend en charge la moitié des vulnérabilités, mais certaines tâches restent communes.

## **Personne 1**

Responsable de 4 vulnérabilités

- Participation à la validation de V0 et à la création de V1.
- Audit de 4 vulnérabilités attribuées.
- Exploitation et collecte des preuves.
- Rédaction des 4 fiches de vulnérabilités.
- Correction des 4 vulnérabilités.
- Tests de non-régression et Pull Requests.
- Contribution au rapport technique global.

## **Personne 2**

Responsable de 4 vulnérabilités

- Participation à la validation de V0 et à la création de V1.
- Audit des 4 autres vulnérabilités attribuées.
- Exploitation et collecte des preuves.
- Rédaction des 4 fiches de vulnérabilités.
- Correction des 4 vulnérabilités.
- Tests de non-régression et Pull Requests.
- Contribution au rapport technique global.

## **Travail commun**

- Conception et validation de V0 et V1.
- Modélisation STRIDE et méthodologie d'audit.
- Exécution et analyse des outils de sécurité.
- Consolidation du rapport d'audit.
- Validation finale de V2.
- Préparation du scénario de démonstration.
- Création du PowerPoint et répétition de la soutenance.

## **3. Organisation des livrables**

Voici les principaux livrables à produire tout au long du projet.

| Livrable                          | Contenu                                           |
| --------------------------------- | ------------------------------------------------- |
| L1 — Application V0               | Application fonctionnelle de référence            |
| L2 — Application V1               | Application volontairement vulnérable             |
| L3 — Rapport technique et d'audit | Les 14 sections demandées                         |
| L4 — Fiches de vulnérabilités     | 8 fiches détaillées avec preuves                  |
| L5 — Application V2               | Application corrigée et sécurisée                 |
| L6 — Preuves d'audit              | Captures Burp, ZAP, Semgrep, Schemathesis         |
| L7 — Matrice ASVS                 | Exigences et résultats de vérification            |
| L8 — Présentation PowerPoint      | Présentation du projet et démonstration           |
| L9 — Dépôt GitHub final           | Code, branches, documentation, tests et livrables |

## **4. Cycle de traitement de chaque vulnérabilité**

Pour garantir une méthode identique entre les deux personnes, chaque vulnérabilité doit suivre ce cycle :

1

Identifier la vulnérabilité dans V1

2

Reproduire et exploiter le problème

3

Collecter les preuves et mesurer l'impact

4

Rédiger la fiche d'audit

5

Créer une branche Git dédiée

6

Corriger la vulnérabilité

7

Ajouter et exécuter les tests de non-régression

8

Créer une Pull Request et faire la revue

9

Intégrer la correction dans V2

**Attention à l'organisation Git :** conservez V1 comme référence vulnérable immuable. Faites les corrections sur des branches dédiées, puis intégrez-les dans `develop`. Ne fusionnez dans `main` qu'après validation complète de V2.

**Résultat attendu :** vous aurez une application fonctionnelle V0, une version vulnérable V1, un rapport d'audit documenté, une version sécurisée V2 et une présentation PowerPoint avec une démonstration concrète avant/après.

## **5. État d'avancement de la campagne actuelle**

- Phases 1 à 4 : réalisées, avec V0/V1, audit Burp/ZAP/Semgrep/Schemathesis et preuves V1.
- Phase 5 : fiches et registre structurés dans `docs/AUDIT_FINDINGS_REGISTER.md`, avec les
  scénarios, impacts, preuves et recommandations conservés dans le rapport technique.
- Phase 6 : réalisée sur `fix/v2-security` ; corrections LAB-01 à LAB-08, branches dédiées,
  tests de non-régression et balayage ZAP post-correction terminés.
- Phase 7 : en cours ; comparaison V1/V2, matrice ASVS et paquet `claude_report_inputs/` sont
  en préparation finale avant génération du rapport LaTeX/PDF.
- Phase 8 : à préparer après validation du rapport et des livrables finaux.
