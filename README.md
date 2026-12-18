# P38 : Système de collecte et d'analyse des activités d'apprentissage

Projet NoSQL (Apache Cassandra), Faculté Polydisciplinaire de Khouribga.
Réalisée par : Meriem ACHAOUI.

## Description

Une plateforme d'apprentissage simulée génère des événements (connexions, consultations de
ressources, remises de travaux). Ils sont historisés dans Cassandra, puis exposés par une API
analytique et visualisés dans un tableau de bord.

```
Plateforme simulée → Générateur d'événements → Cassandra → API (FastAPI) → Tableau de bord (Streamlit)
```

Volume simulé : **100 étudiants** et **10 000 événements** sur 6 modules
(NOSQL, LATEX, PYTHON, RESEAUX, MACHINE LEARNING, DEVOPS ET UML).

## Structure du projet

```
.
├── cql/
│   ├── schema.cql            # keyspace et tables
│   └── queries.cql           # requêtes de démonstration
├── generator/
│   └── generate_events.py    # génération et ingestion des événements
├── api/
│   └── main.py               # API analytique (FastAPI)
├── dashboard/
│   └── app.py                # tableau de bord (Streamlit)
├── data/                     # données de démonstration (CSV)
├── .streamlit/config.toml           # thème du tableau de bord
├── .streamlit/secrets.toml.example  # modèle des identifiants (secrets.toml non versionné)
├── db.py                     # connexion Cassandra + liste des modules
├── verify.py                 # vérification des volumes
├── export_data.py            # export des tables en CSV
├── test_connection.py        # test de connexion
└── requirements.txt
```

## Modèle de données

| Table | Clé de partition | Clustering | Usage |
|---|---|---|---|
| `activities_by_student_day` | `(student_id, day)` | `event_time DESC, event_id` | historique d'un étudiant |
| `activities_by_module_day` | `(module_id, day)` | `event_time DESC, event_id` | indicateurs par module |

Chaque événement est écrit dans les deux tables (dénormalisation : pas de jointure dans Cassandra).

## Prérequis

- Apache Cassandra 5.0 (installée sous Ubuntu / WSL) avec **Java 17**
- Python 3.11 (environnement conda `p38`)

## Installation et lancement

**1. Démarrer Cassandra (Ubuntu / WSL)**

```bash
sudo service cassandra start
nodetool status            # attendre l'état UN
```

**2. Créer le schéma (Ubuntu / WSL)**

Depuis PowerShell, dans le dossier du projet, ouvrir Ubuntu avec la commande `wsl`
(le dossier courant est conservé), puis :

```bash
cqlsh -f cql/schema.cql
cqlsh -e "USE learning; DESCRIBE TABLES;"
```

**3. Environnement Python (PowerShell)**

```powershell
conda create -n p38 python=3.11 -y
conda activate p38
pip install -r requirements.txt
python test_connection.py
```

**4. Charger les données**

Option A : générer 10 000 événements

```powershell
python generator/generate_events.py
python verify.py
```

Option B : importer les CSV fournis (dossier `data/`), depuis Ubuntu / WSL ouvert dans le dossier du projet (commande `wsl`)

```bash
cqlsh -e "COPY learning.activities_by_student_day FROM 'data/activities_by_student_day.csv' WITH HEADER=TRUE;"
cqlsh -e "COPY learning.activities_by_module_day FROM 'data/activities_by_module_day.csv' WITH HEADER=TRUE;"
```

**5. Lancer l'API (terminal 1)**

```powershell
uvicorn api.main:app --port 8000
```

Documentation interactive : http://127.0.0.1:8000/docs

**6. Lancer le tableau de bord (terminal 2)**

```powershell
streamlit run dashboard/app.py
```

Ouvrir http://localhost:8501.

L'accès est protégé par une page de connexion. Les identifiants ne sont pas versionnés :
copier `.streamlit/secrets.toml.example` vers `.streamlit/secrets.toml`, puis remplacer
l'empreinte par le SHA-256 du mot de passe choisi, obtenu avec :

```powershell
python -c "import hashlib;print(hashlib.sha256(b'MOT_DE_PASSE').hexdigest())"
```

Les identifiants de démonstration sont communiqués à l'enseignant séparément.

## API

| Route | Description |
|---|---|
| `GET /modules` | liste des modules |
| `GET /students/{id}/history` | historique d'un étudiant (`?day=YYYY-MM-DD` optionnel) |
| `GET /students/{id}/stats` | total, jours actifs, répartition par type et par module |
| `GET /modules/{id}/indicators` | événements, étudiants actifs, connexions, consultations, remises |
| `GET /events/daily` | nombre d'événements par jour |
| `GET /stats/top-students` | étudiants les plus actifs (`?limit=10`) |

Les identifiants d'étudiants sont en majuscules (`S001` à `S100`) : Cassandra distingue la casse.

## Remarques

- La page de connexion protège uniquement l'interface ; l'API n'est pas authentifiée (projet pédagogique).
- Les consultations de table complète (`verify.py`, `export_data.py`) ne servent qu'à la vérification.

## Utilisation de l'IA

## Utilisation de l'IA

Un assistant d'IA (Claude, Anthropic) a été utilisé comme aide à la compréhension du sujet,
à la rédaction de certains scripts (générateur, API, tableau de bord) et à la résolution de problèmes techniques. 