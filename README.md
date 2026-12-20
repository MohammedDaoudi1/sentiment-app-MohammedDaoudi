# sentiment-app

Application fil rouge du module *Développement et déploiement d'applications intelligentes* : analyse de sentiment (TF-IDF + régression logistique), API FastAPI conteneurisée avec Docker Compose, assistant RAG local sur les supports de cours et tableau de bord Streamlit unifié.

## Fonctionnalités principales

- **Analyse de sentiment (TP1–TP5) :** pipeline `scikit-learn` (TF-IDF + régression logistique) avec seuil d'abstention (`0.60`), exposé via FastAPI (`GET /health`, `POST /predict`) et une interface Streamlit (`ui/app.py`).
- **Conteneurisation & orchestration (TP6) :** `Dockerfile` multi-étapes (utilisateur non-root `appuser`, `HEALTHCHECK`), `.dockerignore`, et `docker-compose.yml` orchestrant `api`, `ui` (`service_healthy`) et `mlflow` (profil optionnel `tracking`).
- **Assistant RAG local (TP7) :** indexation Markdown (`rag/chunking.py`, `rag/ingest.py`) dans ChromaDB avec `ibm-granite/granite-embedding-107m-multilingual` (dimension 384, mode hors-ligne `HF_HUB_OFFLINE=1`), génération JSON validée par Pydantic (`rag/structured.py`), vérification stricte des citations et protection contre les injections de prompt (`llm/`, `rag/`, `api/rag_router.py`).
- **Tableau de bord unifié :** application multi-pages Streamlit (`dashboard/`) regroupant l'état des services (`accueil.py`), l'analyse de sentiment unitaire ou par lot CSV (`sentiment.py`) et l'assistant RAG (`rag.py`).

## Structure du dépôt

```text
sentiment-app/
├── api/                     # API FastAPI (main.py, model.py, schemas.py, rag_router.py, rag_main.py)
├── dashboard/               # Tableau de bord Streamlit unifié (app.py, commun.py, vues/)
├── data/
│   ├── corpus/              # Documents Markdown du cours indexés par le RAG
│   └── eval/                # Jeu d'évaluation (questions.jsonl)
├── docs/                    # Documentation et rapports (RAPPORT_TP6.md, RAPPORT_TP7.md, cadrage/)
├── etapes/                  # Versions intermédiaires du Dockerfile (v1, v2)
├── llm/                     # Client LLM compatible OpenAI / Ollama
├── models/                  # Artefacts de modèle (sentiment.joblib ignoré par Git)
├── pieges/                  # Document de test d'injection de prompt (TP0_notes_piegees.md)
├── rag/                     # Pipeline RAG (chunking, ingest, retrieve, structured, generate, eval)
├── scripts/                 # Scripts de vérification, test de réception Docker et scripts TP7
├── src/                     # Entraînement, prédiction et évaluation du modèle de sentiment
├── tests/                   # Suites pytest (test_api.py, test_tp6_conformite.py, test_rag.py, etc.)
├── ui/                      # Interface Streamlit du TP5/TP6 et son Dockerfile
├── Dockerfile               # Image finale multi-étapes de l'API
├── .dockerignore            # Exclusions du contexte de build Docker
├── docker-compose.yml       # Pile Compose : api, ui et mlflow (profil tracking)
├── lancer_tableau.ps1       # Lanceur PowerShell de l'API et du tableau de bord
├── outils_tp7.ps1           # Utilitaires PowerShell (Get-RagStats, Ask-Rag, Ask-Llm, Test-Ollama)
├── verif_tp7.py             # Diagnostic automatique des prérequis TP7
├── .env.example             # Exemple de configuration TP6
├── .env.rag.example         # Variables RAG à ajouter à .env
├── requirements.txt         # Dépendances générales du projet
├── requirements-api.txt     # Dépendances minimales de l'API (image Docker)
├── requirements-ui.txt      # Dépendances minimales de l'interface (image Docker)
└── requirements-rag.txt     # Dépendances du pipeline RAG
```

## Installation et configuration

### 1. Environnement Python

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1        # Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-rag.txt
```

### 2. Modèles locaux (Ollama & embeddings)

```powershell
ollama pull qwen2.5:3b            # Modèle de repli léger : ollama pull llama3.2:1b
python -c "from sentence_transformers import SentenceTransformer as S; m = S('ibm-granite/granite-embedding-107m-multilingual'); print('dimension', m.encode(['test']).shape[1])"
```

### 3. Fichier `.env` (non versionné)

```powershell
Copy-Item .env.example .env
Get-Content .env.rag.example | Add-Content .env
Add-Content .env "HF_HUB_OFFLINE=1"
```

### 4. Entraînement du modèle de sentiment et indexation RAG

```powershell
python src/make_demo.py
python src/train.py
python -m rag.ingest
```

## Lancement

### En local (API unifiée + Tableau de bord)

En une commande sous Windows PowerShell :

```powershell
.\lancer_tableau.ps1
```

Ou manuellement dans deux terminaux :

```powershell
# Terminal 1 : API (sentiment + RAG)
uvicorn api.main:app --port 8000

# Terminal 2 : Tableau de bord Streamlit
python -m streamlit run dashboard\app.py --server.port 8503
```

### Avec Docker Compose (TP6)

```powershell
docker compose up -d --build --wait
# Avec MLflow (profil optionnel) :
docker compose --profile tracking up -d
```

### Récapitulatif des ports

| Port | Service |
|---|---|
| `8000` | API FastAPI (`/health`, `/predict`, `/v1/rag/stats`, `/v1/rag/ask`) |
| `8501` | Interface Streamlit (Docker Compose) |
| `8503` | Tableau de bord Streamlit unifié (`dashboard/app.py`) |
| `11434` | Serveur Ollama local |
| `5000` | MLflow (`--profile tracking`) |

## Tests et validation

```powershell
# Prérequis TP7
python verif_tp7.py

# Tests unitaires, conformité TP6 et RAG
pytest -q tests\test_api.py tests\test_tp6_conformite.py tests\test_rag.py

# Test de réception Docker Compose (9 vérifications)
python scripts\smoke_test.py

# Évaluation du pipeline RAG (recherche seule ou complète)
python -m rag.eval --recherche
python -m rag.eval
```
