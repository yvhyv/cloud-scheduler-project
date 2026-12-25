# Cloud Data Center Task Scheduler & Resource Optimizer

Implémentation Python du **Projet 3** du document fourni.

## 1. Contenu

- `cloud_scheduler/dag.py` : graphe orienté, tri topologique de Kahn, détection de cycles, dates de début au plus tôt et chemin critique.
- `cloud_scheduler/scheduling.py` : FCFS, SJF, LJF, sélection d'activités et Weighted Interval Scheduling avec recherche binaire et reconstruction.
- `cloud_scheduler/subarray.py` : Maximum Subarray en Divide & Conquer et avec Kadane.
- `cloud_scheduler/generators.py` : générateurs de DAG, réservations et tâches batch.
- `cloud_scheduler/benchmark.py` : comparaison chronométrée D&C / Kadane, export CSV et graphique.
- `cloud_scheduler/cli.py` : interface en ligne de commande.
- `data/` : fichiers CSV d'exemple.
- `tests/` : tests unitaires.

## 2. Installation

Python 3.10 ou plus récent recommandé.

```bash
# Décompresser le projet puis se placer dans son dossier
cd cloud_scheduler_project

# (Optionnel) créer un environnement virtuel
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Le projet fonctionne sans matplotlib pour les algorithmes. Matplotlib est nécessaire uniquement pour produire le graphique de benchmark.

## 3. Exécution

Depuis le dossier racine :

```bash
python -m cloud_scheduler.cli dag
python -m cloud_scheduler.cli dag --generate 100
python -m cloud_scheduler.cli dag --generate 10 --inject-cycle

python -m cloud_scheduler.cli greedy --jobs 30
python -m cloud_scheduler.cli activity
python -m cloud_scheduler.cli revenue
python -m cloud_scheduler.cli burst

python -m cloud_scheduler.cli benchmark
python -m cloud_scheduler.cli all
```

Pour personnaliser les tailles du benchmark :

```bash
python -m cloud_scheduler.cli benchmark --sizes 1000,10000,100000,500000
```

Les commandes acceptent aussi les chemins CSV avec `--csv`.

## 4. Format des fichiers CSV

### `dag_tasks.csv`

Colonnes : `task_id,duration_ms,dependencies`

Les dépendances sont séparées par des points-virgules. Exemple : `D,25,B;C` signifie que D attend B et C. Une cellule vide signifie aucune dépendance.

### `bookings.csv`

Colonnes : `job_id,start_time,end_time,revenue_usd`

Les temps sont des unités numériques (par exemple minutes depuis le début de la journée). Deux réservations sont compatibles si la première termine au plus tard au début de la suivante.

### `cpu_deltas.csv`

Une colonne `delta` contenant des variations positives et négatives de charge CPU.

## 5. Détails algorithmiques et complexités

| Module | Algorithme | Complexité temporelle |
|---|---|---:|
| DAG | Kahn + calcul du chemin critique | O(V + E) |
| Détection de cycle | DFS sur les sommets restants | O(V + E) |
| FCFS | Parcours de l'ordre fourni | O(n) |
| SJF / LJF | Tri par durée puis parcours | O(n log n) |
| Activity Selection | Tri par date de fin puis parcours | O(n log n) |
| Weighted Interval Scheduling | Tri + n recherches binaires + DP | O(n log n) |
| Maximum Subarray D&C | Récurrence 2T(n/2) + O(n) | O(T log T) |
| Kadane | Un seul parcours | O(T) |

### DAG et chemin critique

Kahn place initialement dans une file tous les sommets d'ind degré entrant nul. À chaque extraction, les degrés entrants des successeurs sont décrémentés. Si moins de V sommets sont extraits, le graphe contient un cycle. Le programme fournit alors un cycle détecté.

Dans l'ordre topologique, le début au plus tôt d'une tâche v est :

`EST[v] = max(EST[u] + duration[u])` pour chaque prédécesseur u.

Le makespan est le maximum de `EST[v] + duration[v]`. Les prédécesseurs ayant fourni le maximum permettent de reconstruire le chemin critique.

### Greedy : SJF, FCFS et LJF

Les tâches batch sont supposées toutes disponibles à l'instant zéro et non préemptives. Le temps d'attente d'une tâche est la somme des durées des tâches exécutées avant elle. SJF trie par durée croissante ; LJF trie par durée décroissante ; FCFS conserve l'ordre d'entrée.

### Weighted Interval Scheduling

Après tri par date de fin, `p(i)` désigne le nombre de réservations précédentes compatibles avec la réservation i (équivalent à l'indice DP du dernier prédécesseur compatible). La relation est :

`dp[i] = max(dp[i-1], revenue[i] + dp[p(i)])`

La recherche binaire calcule chaque `p(i)` en O(log n), soit O(n log n) pour tous les prédécesseurs. Le remplissage de DP et la reconstruction coûtent O(n). Une recherche linéaire de chaque prédécesseur coûterait O(n²).

### Maximum Subarray

Le résultat est un triplet `(start_index, end_index, sum)` avec indices inclusifs. Le programme vérifie que D&C et Kadane obtiennent la même somme maximale.

## 6. Tests

```bash
python -m unittest discover -s tests -v
```

## 7. Rapport de benchmark

La commande `benchmark` mesure les temps pour T jusqu'à 500 000, vérifie l'égalité des sommes maximales et crée :

- `benchmark_results.csv`
- `benchmark.png`

Les temps mesurés dépendent de la machine, de la version de Python et de la charge du système. Il faut donc présenter les mesures réellement obtenues sur l'ordinateur utilisé, et non des valeurs théoriques inventées.

## 8. Hypothèses et limites

- Les tâches batch SJF/FCFS/LJF sont toutes disponibles au départ ; il ne s'agit pas d'un simulateur avec dates d'arrivée.
- Les temps des réservations sont des entiers représentant une même échelle temporelle.
- Les réservations qui se touchent (`end_time == start_time`) sont compatibles.
- Les durées de tâches DAG sont supposées positives ou nulles.
- Le générateur de DAG garantit l'absence de cycle en ajoutant normalement uniquement des arcs de T_i vers T_j lorsque i < j. L'option `--inject-cycle` ajoute volontairement un cycle pour tester le rejet.
