# Prompt final — génération du rapport technique DocSecure Lab

Tu es chargé de générer le rapport technique final du projet **DocSecure Lab** à partir de tous
les fichiers présents dans ce dossier.

## 1. Informations académiques obligatoires

- Membres : **Asaad FETHALLAH & Hamza BOURRAS**
- Filière : **II-CCN3**
- Module : **Sécurité des systèmes distribués**
- Professeur : **Abdelmajid BOUSSELHAM**
- Année universitaire : **2026/2027**
- Établissement : **ENSET Mohammedia**
- Logo : utiliser l'image `logo.png` fournie dans ce dossier sur la page de garde.

## 2. Mission

Lis d'abord intégralement :

1. `Projet1_CCN_SDIA.pdf` — sujet officiel et consignes prioritaires ;
2. `planning.md` — organisation des phases et état d'avancement ;
3. `PROJECT_CONTEXT.md` — périmètre, décisions et limites du laboratoire ;
4. `docs/AUDIT_REPORT.md` — rapport technique source V1/V2 ;
5. `docs/AUDIT_METHODOLOGY.md` — méthodologie d'audit ;
6. `docs/AUDIT_FINDINGS_REGISTER.md` — registre des huit scénarios ;
7. `docs/ASVS_MATRIX.md` — exigences ASVS sélectionnées et validation V2 ;
8. `docs/evidence/v2/v2_before_after_matrix.md` et `docs/evidence/v2/v2_validation_summary.md` ;
9. `docs/SECURITY_SCENARIOS.md`, `docs/THREAT_MODEL.md`, `docs/ARCHITECTURE.md` et `docs/API.md` ;
10. les preuves et rapports dans `docs/evidence/` ;
11. toutes les images dans `captures/`.

Rédige **deux rapports académiques complémentaires**, en **français**, sérieux, clairs et
techniquement précis :

1. un **rapport technique** correspondant au livrable 10.2 ;
2. un **rapport d'audit de sécurité** correspondant au livrable 10.3.

Ne les fusionne pas en un seul PDF, sauf si le professeur demande explicitement un document
unique. Le rapport technique peut renvoyer au rapport d'audit pour éviter de dupliquer les
preuves, mais les deux PDFs doivent rester autonomes et clairement identifiés.

Le PDF officiel est l'autorité finale pour les sections, le contenu attendu, la numérotation et
les critères d'évaluation. Si le PDF exige une section qui n'est pas explicitement mentionnée
dans les fichiers Markdown, ajoute-la. Ne supprime aucune section exigée par le sujet.

## 3. Contraintes de vérité et de sécurité

- N'invente aucun résultat, outil, test, capture, branche, commit, score ou vulnérabilité.
- Distingue toujours clairement la **V1 vulnérable** de la **V2 corrigée**.
- Ne présente jamais une alerte automatique comme une vulnérabilité confirmée sans corrélation
  avec une preuve manuelle ou une preuve de code.
- Indique que toutes les opérations ont été réalisées exclusivement sur l'environnement local
  autorisé `127.0.0.1`, avec des comptes et données fictifs.
- Ne révèle jamais de mot de passe, cookie, secret `.env`, clé, jeton JWT complet ou valeur
  sensible. Les commandes et extraits doivent être expurgés.
- Ne déclare pas une conformité globale à OWASP ASVS. Présente uniquement les exigences
  sélectionnées, leur statut justifié et leurs limites.
- Conserve les limites importantes : HTTP local ne permettant pas de valider HSTS de production,
  absence de coffre-fort externe dans ce laboratoire, stack Python/FastAPI au lieu de Spring Boot
  si le sujet le demande comme écart, et portée limitée des scans.

## 4. Structure attendue des deux rapports

Respecte la structure et la numérotation imposées par `Projet1_CCN_SDIA.pdf`.

### 4.1 Rapport technique — livrable 10.2

Après la page de garde, ce rapport doit présenter les quatorze éléments demandés par l'énoncé :

1. Contexte et objectifs ;
2. Architecture applicative ;
3. Fonctionnalités développées ;
4. Modélisation des menaces ;
5. Méthodologie d'audit ;
6. Résultats Burp Suite ;
7. Résultats OWASP ZAP ;
8. Résultats Semgrep ;
9. Résultats Schemathesis ;
10. Matrice de vérification ASVS ;
11. Vulnérabilités confirmées ;
12. Corrections implémentées ;
13. Validation des protections ;
14. Conclusion.

Ajoute si utile un résumé, des mots-clés, le périmètre, les limites, STRIDE, les versions V0/V1/V2
et le tableau avant/après, mais ne supprime aucune des quatorze rubriques de l'énoncé.

### 4.2 Rapport d'audit de sécurité — livrable 10.3

Ce rapport doit être centré sur les vulnérabilités confirmées. Pour chaque vulnérabilité LAB-01 à
LAB-08, inclure obligatoirement :

- identifiant ;
- catégorie OWASP ;
- endpoint ou composant concerné ;
- description ;
- scénario de reproduction ;
- preuve technique ;
- impact ;
- gravité ;
- correction ;
- résultat après correction.

Commence ce rapport par une synthèse de l'audit, le périmètre, les règles d'engagement et une
table récapitulative des huit vulnérabilités. Termine par la synthèse avant/après, les risques
résiduels et la conclusion.

### 4.3 Éléments communs

Les deux rapports doivent reprendre les mêmes faits, commits, résultats et captures. Les chiffres
et statuts doivent être identiques dans les deux documents. Le rapport technique peut fournir une
vue globale et le rapport d'audit les fiches détaillées.

Pour chaque fiche LAB-01 à LAB-08, inclure, lorsque disponible :

- identifiant et titre ;
- composant/endpoint concerné ;
- description technique ;
- cause racine dans le code/configuration ;
- préconditions ;
- scénario de reproduction V1, sans secret ;
- impact et actifs concernés ;
- gravité justifiée ;
- mapping OWASP pertinent et mapping ASVS ;
- preuve(s) et capture(s) V1 ;
- correction appliquée en V2 ;
- résultat du retest V2 ;
- recommandation et test de non-régression.

## 5. Captures et preuves à intégrer

Utilise les images réelles du dossier `captures/`, sans en inventer ni en modifier le contenu.
Place chaque image dans la section pertinente avec une légende descriptive et une référence dans
le texte.

### Preuves V1

Intègre les captures `LAB-00` à `LAB-13` dans les sections Burp, Semgrep, Schemathesis et ZAP,
ainsi que dans les fiches LAB concernées. Les captures V1 doivent être explicitement étiquetées
« V1 — avant correction ».

### Preuves V2

Intègre les captures suivantes dans les sections de retest et du tableau avant/après :

- `V2-LAB-01_idor_denied.png` ;
- `V2-LAB-03_user_admin_denied.png` ;
- `V2-LAB-04_sqli_scoped.png` ;
- `V2-LAB-05_xss_escaped_no_alert.png` ;
- `V2-LAB-08_actuator_removed_404.png` ;
- `V2-LAB-11_zap_post_fix_no_alerts.png`.

Explique clairement que la capture XSS V2 montre la charge affichée comme texte, sans exécution,
et que la capture ZAP V2 affiche un scan terminé à 100 % avec `New Alerts: 0`.

## 6. Résultats à restituer fidèlement

Présente les résultats historiques V1 et les résultats de non-régression V2 à partir des fichiers
de preuve, sans les mélanger.

Pour V2, restitue notamment :

- backend : `44 passed, 8 deselected` ;
- frontend : typecheck et build Docker réussis ;
- Docker Compose : backend, frontend et PostgreSQL sains ;
- Semgrep V2 : 0 finding bloquant sur 39 fichiers et 156 règles ;
- Schemathesis V2 : 350/350 cas non authentifiés, 326/326 USER et 327/327 ADMIN réussis ;
- smoke tests : contrôles d'accès inter-utilisateurs `403`, routes ADMIN USER `403`, CORS hostile
  `400`, JWT altéré `401`, actuator `404`, validation invalide `422` sans traceback ;
- ZAP V2 : scan actif à 100 %, 3703 requêtes affichées, `New Alerts: 0`.

Pour les résultats V1, utilise les rapports et captures historiques fournis dans
`docs/evidence/` et marque-les explicitement comme résultats avant correction.

## 7. ASVS

Inclue une section ASVS couvrant au minimum les cinq familles demandées :

- authentification ;
- contrôle d'accès ;
- validation des entrées et encodage ;
- sessions et tokens ;
- configuration de sécurité.

Utilise `docs/ASVS_MATRIX.md` comme source de vérité. Reproduis un tableau lisible avec : ID,
exigence, statut V1, statut V2, justification et preuve. Conserve les statuts `PARTIAL`,
`LIMITED` et `NOT APPLICABLE` lorsqu'ils sont justifiés ; ne transforme pas une limite en succès.

## 8. Qualité LaTeX et PDF

Génère un projet LaTeX compilable, de préférence avec une structure propre :

- `main.tex` ;
- dossier `figures/` ou `images/` contenant les captures et le logo ;
- bibliographie si nécessaire ;
- `report.pdf` ou `DocSecureLab_Rapport.pdf`.

Exigences de mise en page :

- page de garde professionnelle ;
- table des matières, liste des figures et liste des tableaux ;
- titres et sous-titres numérotés ;
- tableaux lisibles, éventuellement en orientation paysage ;
- légendes et références croisées pour chaque capture ;
- aucune image coupée ou illisible ;
- gestion correcte des caractères français et des longues URLs/code ;
- pagination et en-têtes/pieds de page cohérents.

Compile effectivement le LaTeX et corrige les erreurs jusqu'à obtenir un PDF. Vérifie que toutes
les images existent, que les références croisées sont résolues et que le PDF s'ouvre correctement.
Si la compilation PDF n'est pas possible dans ton environnement, fournis au minimum tout le projet
LaTeX compilable et indique précisément la commande à exécuter.

## 9. Livrables finaux à fournir

Fournis :

1. `rapport_technique.tex` et `Rapport_Technique_DocSecureLab.pdf` ;
2. `rapport_audit_securite.tex` et `Rapport_Audit_Securite_DocSecureLab.pdf` ;
3. tous les fichiers auxiliaires nécessaires à la compilation ;
4. un dossier `figures/` ou `images/` partagé si cela simplifie la compilation ;
5. éventuellement une archive ZIP autonome contenant les deux projets/sources, les images et les
   deux PDFs.

Avant de terminer, effectue une dernière vérification : toutes les exigences du PDF officiel sont
citées ou traitées, les quatorze rubriques du rapport technique sont présentes, les huit fiches du
rapport d'audit sont présentes, le tableau avant/après est présent, la section ASVS est présente,
les captures V1/V2 sont correctement placées, les deux PDFs compilent et aucun secret n'apparaît
dans les rapports.
