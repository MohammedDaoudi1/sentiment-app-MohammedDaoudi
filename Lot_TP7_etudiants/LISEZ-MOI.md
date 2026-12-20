# Lot étudiants : TP7, interroger le cours avec un RAG local

Module « Développement et déploiement d'applications intelligentes » · Chapitre 4 · 3 h · binôme

## Contenu du lot

| Fichier | Rôle | Quand |
|---|---|---|
| `1-J-7_prerequis/TP7_prerequis.md` | Installer Ollama, les modèles et les bibliothèques | Une semaine avant |
| `1-J-7_prerequis/verif_tp7.py` | Vérification automatique des prérequis (contrôle T0) | Une semaine avant |
| `1-J-7_prerequis/outils_tp7.ps1` | Fonctions PowerShell `Ask-Llm`, `Ask-Rag`, `Get-RagStats` | Dès les prérequis |
| `1-J-7_prerequis/requirements-rag.txt` | Liste des bibliothèques Python | Une semaine avant |
| `2-J-2_marche-a-suivre-et-kit/TP7_marche_a_suivre.md` | Contrôles T0 à T8 : chaque étape, chaque commande et chaque résultat expliqués ; barème ; dépannage | Pendant la séance |
| `2-J-2_marche-a-suivre-et-kit/AIDE-MEMOIRE_TP7.md` | Commandes, variables, fichiers et pièges sur une page | Pendant la séance |
| `2-J-2_marche-a-suivre-et-kit/tp7-kit.zip` | Code (`llm`, `rag`, `api`), scripts, 15 tests, corpus, jeu de 15 questions, fichier piégé, modèle de rapport | Pendant la séance |
| `3-support-de-cours/support_chapitre4_RAG.md` et `figures/` | Cours du chapitre 4 : RAG et intégration des modèles génératifs | Avant et pendant |

## Ce qu'il vous faut en plus

| Élément | Où le trouver |
|---|---|
| Le dépôt `sentiment-app` à la fin du TP6 | Votre dépôt |
| 6 Go de disque libres, 8 Go de RAM, pas de GPU | Votre poste |
| Une connexion pour les téléchargements (environ 4 Go, une seule fois) | Chez vous de préférence |

Aucune clé payante n'est nécessaire. Après les téléchargements, le TP fonctionne sans réseau.

## Ordre de travail

1. J-7 : suivre `TP7_prerequis.md`. Objectif : `python verif_tp7.py` affiche 7 sur 7.
2. Avant la séance : lire le support, sections 0 à 2.
3. Pendant la séance : suivre `TP7_marche_a_suivre.md`, contrôle par contrôle.
4. Rendre le dépôt avec le tag `tp7` et `docs\RAPPORT_TP7.md` complété.

Toutes les commandes sont données pour PowerShell ; les variantes Linux et macOS figurent en fin de marche à suivre.
