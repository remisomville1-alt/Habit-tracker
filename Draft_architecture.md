habit_tracker/
├── .github/
│   └── workflows/
│       └── build-apk.yml       # Compilation Android via uv + Flet
├── src/
│   ├── __init__.py
│   ├── main.py                 # Point d'entrée Flet + navigation / modales
│   ├── db.py                   # Connexion SQLite, schéma, migrations & requêtes CRUD
│   ├── analytics.py            # Calculs (règle Nx/semaine, courbes, matrice + bloc fin de mois, moyenne humeur)
│   ├── notifications.py        # Gestion rappels / notifications Android (isolée du reste)
│   └── views/
│       ├── __init__.py
│       ├── checkin_view.py     # Check-in du jour, coches, note d'humeur /10, ajout d'habitude
│       ├── stats_view.py       # Graphique quotidien + matrice mensuelle (semaines + bloc fin de mois)
│       └── report_view.py      # Rapport mensuel & moyenne d'humeur
├── tests/
│   └── test_analytics.py       # Tests unitaires purs sur les calculs et règles de gestion
├── pyproject.toml
├── uv.lock
├── .gitignore
└── specs_sql_calculs.md