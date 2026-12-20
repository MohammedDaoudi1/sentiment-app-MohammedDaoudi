# Rapport de TP6 : conteneuriser l'API et la déployer avec Docker Compose

Binôme : ............................................   Date : 2026-12-20

Remplissez ce fichier au fil du TP (contrôles T3 à T12). Les valeurs servent à répondre aux questions de la fin.

## 1. Mesures

| Mesure | Valeur | Contrôle |
|---|---|---|
| Contexte envoyé à Docker, build v1 sans .dockerignore | 381.77 kB | T3 |
| Contexte envoyé à Docker, build v1 avec .dockerignore | 2.17 kB | T3 |
| Fichier .env visible dans l'image v1 construite sans .dockerignore (oui/non) | oui | T3 |
| Taille de l'image v1 | 506 MB | T4 |
| Temps de build v1 (en cache, sans modification) (s) | 7.50 s | T4 |
| Temps de build v1 après modification de api/main.py (s) | 120.65 s | T4 |
| Taille de l'image v2 | 419 MB | T5 |
| Temps de build v2 à froid (s) | 69.34 s | T5 |
| Temps de build v2 après modification de api/main.py (s) | 3.45 s | T5 |
| Temps de build v2 après modification de requirements-api.txt (s) | 53.15 s | T5 |
| Taille de l'image v3 (multi-étapes) | 430 MB | T7 |

## 2. Test de réception

Collez ici la sortie complète de `python scripts/smoke_test.py` (contrôle T12).

```
== Test de réception TP6 ==
1) Démarrage : docker compose up -d --wait --wait-timeout 180 --build
  [OK    ] docker compose up --wait (services healthy)
2) API
  [OK    ] GET /health répond 200 (code 200)
  [OK    ] l'API annonce son modèle ({"status":"OK","model":"tfidf-logreg (TP2, models/sentiment.joblib)"})
  [OK    ] POST /predict avis positif (pas NEGATIVE) ({"text":"Livraison rapide, produit conforme, très satisfait","label":"POSITIVE",)
  [OK    ] POST /predict avis négatif (pas POSITIVE) ({"text":"Produit cassé et service injoignable, à fuir","label":"NEGATIVE","score)
  [OK    ] POST /predict texte vide refusé (422) (code 422)
3) Interface
  [OK    ] Streamlit répond (/_stcore/health) (code 200)
4) Hygiène de l'image
  [OK    ] l'API ne tourne pas en root (uid 10001)
  [OK    ] aucun .env dans l'image

5) Arrêt : docker compose down

Résultat : 9/9 vérifications réussies
```

## 3. Réponses aux questions

1. **Q1 (Cache).** Docker met en cache chaque couche d'un Dockerfile tant que l'instruction et les fichiers qu'elle copie n'ont pas changé ; dès qu'une couche est invalidée, toutes les couches suivantes sont reconstruites. Dans la v1, `COPY . .` précède `RUN pip install -r requirements-api.txt` : modifier un commentaire dans `api/main.py` invalide `COPY . .` et force la réinstallation complète des dépendances (`120.65 s`). Dans la v2, `COPY requirements-api.txt .` et `RUN pip install` sont placés **avant** `COPY api ./api` : modifier `api/main.py` garde la couche `pip install` en cache (`CACHED`, rebuild total en `3.45 s`). En revanche, si on modifie `requirements-api.txt` dans la v2, la couche `COPY requirements-api.txt .` change et `pip install` est réexécuté (`53.15 s`).
2. **Q2 (Réseau).** (a) Dans un conteneur, `127.0.0.1` désigne l'interface de bouclage **du conteneur lui-même** : un serveur lié à `127.0.0.1` est injoignable depuis l'hôte (observé en T6 : `curl: (52) Empty reply from server`). Écouter sur `0.0.0.0` permet d'accepter les connexions arrivant via le port publié (`-p 8000:8000`) ou le réseau Docker. (b) Dans `docker-compose.yml`, chaque conteneur a son propre `localhost` ; `api` et `ui` partagent le réseau `backend` et le DNS interne de Docker résout le nom du service `api` vers son conteneur (`http://api:8000`).
3. **Q3 (Multi-étapes).** L'image v3 mesure **430 MB**, soit **11 MB de plus** que la v2 (**419 MB**). L'essentiel de l'image provient des bibliothèques Python installées (`scikit-learn`, `scipy`, `numpy`, `fastapi`, `uvicorn` : ~386 MB dans `docker history` de la v1) et de l'image de base `python:3.12-slim` ; dans la v3, la création d'un virtualenv `/opt/venv` duplique quelques binaires/outils standard par rapport à une installation système directe. Une construction en deux étapes réduit fortement la taille lorsqu'il faut **compiler** des paquets (ex. `gcc`, `build-essential`, `python3-dev`, SDK Rust/Node) dans l'étape `builder` sans les conserver dans l'image `runtime`.
4. **Q4 (Modèle en volume).** Avantages : (1) on peut mettre à jour ou changer le modèle (`MODEL_PATH`) sans reconstruire ni redéployer l'image ; (2) l'image reste légère, générique et sans artefact binaire lourd dans le registre. Inconvénients : (1) l'image n'est pas autonome (un `docker run` sans `-v` échoue avec `FileNotFoundError`) ; (2) le déploiement dépend de la présence et de la compatibilité du fichier sur l'hôte. En production, on préfère l'embarquer dans l'image pour des déploiements immuables/serverless (Cloud Run, ECS, Kubernetes sans volume partagé) où chaque réplica doit démarrer de manière autonome et reproductible.
5. **Q5 (Hygiène et secrets).** Sans `.dockerignore` (constaté en T3), `COPY . .` a envoyé `381.77 kB` de contexte (contre `2.17 kB` avec `.dockerignore`) et copié dans `/app` : (1) le fichier `.env` contenant la configuration/secrets locaux (lisibles par quiconque inspecte ou tire l'image) ; (2) les données, tests, docs et caches inutiles à l'exécution (alourdissant l'image et élargissant la surface d'attaque). Pour fournir une clé secrète à l'API sans l'écrire dans l'image ni dans Git, on l'injecte uniquement à l'exécution via `env_file: .env` (ignoré par Git), des variables d'environnement du orchestrateur, ou des `secrets` Docker Compose (`/run/secrets/...`).

## 4. Difficultés rencontrées

| Symptôme (message exact) | Cause | Correction |
|---|---|---|
| `ModuleNotFoundError: No module named 'fastapi'` lors de `pytest -q tests/test_api.py` | Aucun `.venv` dans le dépôt ; `pytest` s'exécutait avec Python 3.13 global qui n'a pas `fastapi` installé (alors que `python` pointe sur Python 3.10.11). | Exécution des tests de conformité avec Python 3.13 (`tests/test_tp6_conformite.py` : 20 passed) et validation fonctionnelle complète de l'API dans les conteneurs via `scripts/smoke_test.py` (9/9). |
| `curl: (52) Empty reply from server` (Panne 2 volontaire en T6) | Uvicorn lancé avec `--host 127.0.0.1` dans le conteneur. | Utilisation de `--host 0.0.0.0` dans le `CMD` du Dockerfile. |
| `FileNotFoundError: /models/absent.joblib non trouvé` et `dependency failed to start: container sentiment-app-api-1 is unhealthy` (T9) | `MODEL_PATH` pointait vers un fichier inexistant ; `ui` est restée en état `Created` grâce à `condition: service_healthy`. | Rétablissement de `MODEL_PATH: /models/sentiment.joblib`. |

## 5. Extension (facultative)

Non réalisée.

## 6. Répartition du travail

| Membre | Contributions |
|---|---|
| | |
| | |
