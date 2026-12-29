# Données de test du laboratoire — DocSecure Lab V1

> **Statut** : applicable à la branche `audit/v1-vulnerable`. Toutes les données sont
> **strictement fictives** et destinées uniquement à l'environnement local (`127.0.0.1`).
> Aucun secret réel, aucune donnée personnelle, aucun fichier `.env` n'est versionné.

## 1. Comptes fictifs

Créés ou complétés par le seed idempotent `python -m app.db.seed` (via
`scripts/seed-lab.sh` ou `docker compose exec -T backend python -m app.db.seed`).

| Rôle | Email | Nom d'utilisateur | Mot de passe |
|---|---|---|---|
| `ADMIN` | `admin@lab.test` | `admin` | Valeur locale de `SEED_ADMIN_PASSWORD` dans `.env` (non versionné) |
| `USER` (propriétaire A) | `user.a@lab.test` | `user_a` | Valeur locale de `SEED_USER_A_PASSWORD` dans `.env` (non versionné) |
| `USER` (propriétaire B) | `user.b@lab.test` | `user_b` | Valeur locale de `SEED_USER_B_PASSWORD` dans `.env` (non versionné) |

**Emplacement des mots de passe** : le fichier `.env` local à la racine du dépôt (ignoré par
Git). Les valeurs sont des mots de passe de laboratoire fictifs, jamais des secrets réels.
Pour les consulter localement sans les publier :

```bash
grep -E '^SEED_(USER_A|USER_B|ADMIN)_PASSWORD=' .env | sed 's/=.*/=<valeur locale presente>/'
```

Le seed refuse les mots de passe absents, trop courts (< 12 caractères) ou encore égaux aux
placeholders `CHANGE_ME...` de `.env.example`. Les mots de passe sont hachés en Argon2id
(`$argon2id$...`) et ne sont jamais réécrits par une exécution ultérieure du seed.

**Comptes de test Pytest** : les tests d'intégration utilisent leurs propres comptes éphémères
et le mot de passe fictif `TestPassword-12345!` / les valeurs de `test_seed.py`
(`Seed-Password-A-12345!`, etc.) sur une base PostgreSQL isolée dont le nom contient `test`.
Ces valeurs ne sont pas des secrets réels et ne sont pas utilisées par l'environnement Docker local.

## 2. Documents fictifs seedés

Les identifiants numériques peuvent varier selon l'état de la base ; les fichiers internes sont
déterministes (UUID5) et les documents sont identifiés par leur `title`/`filename`. Le seed crée
7 documents couvrant les 4 types autorisés (`text/plain`, `application/pdf`, `image/png`,
`image/jpeg`).

| Propriétaire | Titre | Fichier d'affichage | Type MIME | Usage laboratoire |
|---|---|---|---|---|
| `user.a@lab.test` | Contrat de prestation — client fictif | `contrat-fictif.txt` | `text/plain` | Recherche légitime (`LAB-04`), lecture propriétaire |
| `user.a@lab.test` | Notes de réunion confidentielles | `notes-reunion.txt` | `text/plain` | Données de `user.a` |
| `user.a@lab.test` | Logo fictif — image PNG | `logo-fictif.png` | `image/png` | Couverture type PNG |
| `user.b@lab.test` | Rapport financier fictif | `rapport-financier.txt` | `text/plain` | Cible `LAB-01`/`LAB-02`/`LAB-04` |
| `user.b@lab.test` | Plan archivé — synthèse PDF | `plan-fictif.pdf` | `application/pdf` | Couverture type PDF |
| `user.b@lab.test` | Photo fictive — image JPEG | `photo-fictive.jpg` | `image/jpeg` | Couverture type JPEG |
| `admin@lab.test` | Procédure interne de laboratoire | `procedure-laboratoire.txt` | `text/plain` | Document du compte administrateur |

Tous les contenus (y compris les images 1×1) sont générés par le code du seed et stockés dans
le volume Docker `uploads` sous un nom UUID. Aucun contenu ne contient de donnée réelle.

### Documents créés pendant les scénarios

Certains scénarios créent leurs propres documents de test pour ne pas altérer les données
seedées de façon irréversible :

- `LAB-05` : créer un document `user.a` dont la `description` contient la charge XSS
  (`<img src=x onerror=alert(document.domain)>`) et un fichier TXT valide ;
- `LAB-02` : créer un document dédié à `user.b` avant de tester la suppression par `user.a`.

Le seed ne **restaure pas** le titre/la description d'un document existant modifié ; pour
revenir à l'état initial d'un document modifié, le supprimer puis relancer le seed (le seed le
recrée avec son contenu déterministe) ou recréer un document de test dédié.

## 3. Reproductibilité et idempotence

Commandes de référence (pile Docker locale démarrée) :

```bash
# Seed initial
bash scripts/seed-lab.sh

# Deuxième exécution : doit afficher utilisateurs créés=0, documents créés=0
bash scripts/seed-lab.sh
```

Comportement garanti :

- 3 comptes uniques (email/username) ; les rôles et états actifs attendus sont rétablis, les
  mots de passe existants ne sont jamais modifiés ;
- 7 documents uniques identifiés par `file_path` UUID5 déterministe ; un fichier manquant est
  réécrit, un fichier existant n'est pas dupliqué ;
- aucune suppression de table, de vue, de volume ou de donnée hors des données de laboratoire.

## 4. Vérification rapide des comptes et documents

```bash
# Connexion des trois comptes (remplacer <MDP_*> par les valeurs locales de .env)
for EMAIL in user.a@lab.test user.b@lab.test admin@lab.test; do
  curl -s -o /dev/null -w "$EMAIL -> HTTP %{http_code}\n" \
    -X POST http://127.0.0.1:18000/api/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"$EMAIL\",\"password\":\"<MDP_*>\"}"
done

# Documents visibles par chaque utilisateur
TOKEN_A=$(curl -s -X POST http://127.0.0.1:18000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"user.a@lab.test","password":"<MDP_A>"}' \
  | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
curl -s http://127.0.0.1:18000/api/documents -H "Authorization: Bearer $TOKEN_A" | python -m json.tool
```

Résultats attendus en V1 : `user.a` voit ses 3 documents, `user.b` les siens (3), `admin` voit
les 7 documents (lecture seule).

## 5. Précautions de réinitialisation

- **Ne jamais exécuter `docker compose down -v`** : cela supprimerait les volumes `pgdata` et
  `uploads` existants.
- `docker compose down` (sans `-v`) arrête les conteneurs en conservant les volumes.
- `scripts/reset-lab.sh` est destructif, demande une confirmation `RESET` et ne doit être utilisé
  que volontairement sur des données de laboratoire dont la perte est acceptée.
- Le seed est idempotent et non destructif ; il est préféré pour restaurer les comptes/documents
  manquants.
- Les tests d'intégration Pytest **tronquent leurs tables** : ils doivent utiliser une base
  PostgreSQL isolée dont le nom contient `test` (garde-fou dans `backend/tests/integration/conftest.py`)
  et jamais la base `docsecure_lab` du volume `pgdata`.
