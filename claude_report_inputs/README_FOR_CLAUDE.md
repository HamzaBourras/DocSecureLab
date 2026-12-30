# Package de génération du rapport LaTeX

Ce dossier regroupe les sources à transmettre à Claude pour générer le rapport technique
DocSecure Lab en LaTeX et, si souhaité, son PDF compilé.

## Métadonnées académiques

- Membres : Asaad FETHALLAH & Hamza BOURRAS
- Filière : II-CCN3
- Module : Sécurité des systèmes distribués
- Professeur : Abdelmajid BOUSSELHAM
- Année universitaire : 2026/2027

## Contenu

- `Projet1_CCN_SDIA.pdf` : sujet et consignes du projet.
- `docs/` : rapport, méthodologie, registre, matrice ASVS, modèle de menace et preuves.
- `captures/` : captures V1 (`LAB-00` à `LAB-13`) et captures V2 de non-régression à placer dans
  les sections avant/après correspondantes.
- `README.md`, `PROJECT_CONTEXT.md`, `planning.md` et `files_documentation.md` : contexte
  complémentaire.

## Élément à ajouter manuellement

Ajoute dans ce dossier l'image du logo ENSET, par exemple sous le nom
`logo_ENSET.png`. Demande à Claude de l'utiliser sur la page de garde.

## Règles pour le rapport

- Ne rien inventer et conserver les résultats et limites des documents fournis.
- Ne pas déclarer une conformité ASVS globale.
- Indiquer que l'audit a été réalisé uniquement sur l'environnement local.
- Ne jamais afficher de mot de passe, cookie, token JWT complet ou secret.
- Considérer `docs/AUDIT_REPORT.md`, `docs/evidence/v2/` et `planning.md` comme l'état final le
  plus récent ; les rapports V1 conservés dans `docs/evidence/` sont des références historiques.
- Intégrer le tableau avant/après de `docs/evidence/v2/v2_before_after_matrix.md`, les résultats
  ASVS de `docs/ASVS_MATRIX.md` et les captures `V2-*` dans les sections appropriées.
- Générer le code LaTeX et compiler aussi un PDF si l'environnement le permet.
