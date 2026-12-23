# Rapport du TP 8 — Pipeline Kubeflow

**Binôme :** ........................................  
**Projet :** sentiment-app  
**Technologies :** Python, Docker, Kubeflow Pipelines, Scikit-learn.

## T1 : Sortie du pipeline au seuil 0,80

Le pipeline Kubeflow a été exécuté avec succès à l'aide de Docker.

Commande utilisée :

```powershell
docker run --rm -v "${PWD}:/app" tp8-kfp python lancer.py
```

Résultats de la préparation :

```text
train : 217 avis, test : 73 avis
```

Résultats des trois entraînements :

| Modèle | ngram_max | F1 macro |
|---|---:|---:|
| Modèle 1 | 1 | 0.8445 |
| Modèle 2 | 2 | 0.8368 |
| Modèle 3 | 3 | 0.7693 |

Le meilleur modèle est celui avec `ngram_max = 1`, avec un F1 macro de 0.8445.

Comme 0.8445 est supérieur au seuil de 0.80, le modèle est promu.

Résultat :

```text
Meilleur F1 : 0.8445
Modèle promu (F1 = 0.8445)
Task 'promouvoir' finished with status SUCCESS
Pipeline 'sentiment-app' finished with status SUCCESS
```

**Conclusion :** le pipeline prépare les données, entraîne les trois modèles, sélectionne le meilleur et le promeut automatiquement lorsque le seuil est atteint.

## T2 : Graphe du pipeline

Le pipeline est composé de cinq composants :

1. `preparer` : nettoyage et séparation des données.
2. `entrainer` : entraînement des modèles.
3. `choisir` : sélection du meilleur modèle.
4. `promouvoir` : promotion du modèle si le seuil est atteint.
5. `signaler_refus` : signalement si le seuil n'est pas atteint.

Schéma du fonctionnement :

```text
                  Dataset CSV
                       |
                       v
                    PREPARER
                       |
                 Train et Test
                       |
                       v
                   ENTRAINER
                       |
              +--------+--------+
              |        |        |
           Modèle 1 Modèle 2 Modèle 3
           ngram=1  ngram=2  ngram=3
              |        |        |
              +--------+--------+
                       |
                       v
                    CHOISIR
                       |
                 Meilleur F1
                       |
                       v
                F1 >= seuil ?
                   /       \
                 OUI       NON
                  |         |
                  v         v
              PROMOUVOIR  SIGNALER_REFUS
                  |         |
                  v         v
             Modèle       Message de
             champion      refus
```

Le pipeline utilise `dsl.ParallelFor` pour les entraînements et `dsl.If` / `dsl.Else` pour gérer les deux possibilités de promotion.

## T3 : Sortie au seuil 0,85 et pourquoi ce silence est gênant

Commande exécutée :

```powershell
docker run --rm -v "${PWD}:/app" tp8-kfp python lancer.py 0.85
```

Résultats obtenus :

```text
ngram_max = 1 : F1 macro = 0.8445
ngram_max = 2 : F1 macro = 0.8368
ngram_max = 3 : F1 macro = 0.7693

Meilleur F1 : 0.8445

Promotion refusée : F1 = 0.8445, seuil requis = 0.85

Task 'signaler-refus' finished with status SUCCESS
Pipeline 'sentiment-app' finished with status SUCCESS
```

Le meilleur F1 est de 0.8445, ce qui est inférieur au seuil de 0.85.

La promotion est donc refusée.

**Pourquoi le silence est-il gênant en production ?**

Dans la première version du pipeline, lorsque le modèle n'atteignait pas le seuil, aucune promotion n'était effectuée, mais aucun message explicite n'indiquait la raison.

Cela pouvait poser problème en production, car un utilisateur ou un administrateur pouvait croire que le modèle avait été correctement promu.

L'ajout du composant `signaler_refus` permet de rendre cette décision visible et compréhensible.

## T4 : Mesure des durées

Les durées doivent être relevées pendant les trois exécutions avec le cache activé.

| Lancement | Durée réelle | Étapes exécutées |
|---|---|---|
| Premier lancement avec cache | À compléter | Toutes les étapes |
| Deuxième lancement identique | À compléter | À vérifier : cache |
| Troisième lancement avec ngram_max = 4 | À compléter | Nouvel entraînement, sélection et promotion |

**Interprétation :**

Le cache permet de réutiliser les résultats des étapes déjà exécutées lorsque leurs entrées et leurs paramètres n'ont pas changé.

Lorsqu'un nouveau paramètre est ajouté, seules les étapes concernées par cette modification doivent être recalculées.

## T5 : Code de signaler_refus et résultats

Code ajouté dans `pipeline.py` :

```python
@dsl.component(base_image=IMAGE)
def signaler_refus(f1: float, seuil: float):
    """Signale le refus de promotion lorsque le F1 est inférieur au seuil."""
    print(
        f"Promotion refusée : F1 = {f1:.4f}, "
        f"seuil requis = {seuil:.2f}"
    )
```

Branchement dans le pipeline :

```python
with dsl.If(choix.outputs["Output"] >= seuil):
    promouvoir(
        candidat=choix.outputs["meilleur"],
        f1=choix.outputs["Output"],
    )

with dsl.Else():
    signaler_refus(
        f1=choix.outputs["Output"],
        seuil=seuil,
    )
```

### Test avec le seuil 0,85

```text
Promotion refusée : F1 = 0.8445, seuil requis = 0.85
```

La promotion est refusée puisque le F1 est inférieur au seuil.

### Test avec le seuil 0,80

Résultat attendu :

```text
Modèle promu (F1 = 0.8445)
```

La promotion est acceptée puisque le F1 dépasse le seuil.

**Conclusion :** les deux branches sont mutuellement exclusives. Le modèle est soit promu, soit refusé. Les deux composants ne sont jamais exécutés simultanément.

## Réponses aux questions 1 à 5

À compléter avec les cinq questions de discussion de l'énoncé du TP8.