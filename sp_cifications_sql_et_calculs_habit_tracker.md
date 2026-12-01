# Clarification des idées, schéma SQLite et logique de calcul

## 1. Clarification des idées & règles produit

* **Deux types d'habitudes** :
  1. **Quotidienne (`daily`)** : attendue chaque jour où l'habitude est active.
  2. **Hebdomadaire à objectif (`weekly_count`, ex. `3x / semaine`)** : proposée chaque jour dans le check-in, mais jugée sur la semaine (lundi–dimanche). Si l'objectif hebdomadaire est atteint (ex. $\ge 3$ coches), l'absence sur un jour donné n'est pas pénalisante. S'il est manqué (ex. $2/3$), l'écart pèse sur la semaine.
* **Check-in quotidien & humeur** :
  * Un check-in par jour (`YYYY-MM-DD`) permettant de cocher les habitudes et d'enregistrer une **note d'humeur sur 10** (optionnelle, entier `1` à `10`).
  * Déclenchement via **notification Android** (qui ouvre le check-in) et rappel automatique à l'ouverture de l'app si le jour n'est pas encore renseigné.
* **Visualisations & rapport mensuel** :
  * **Graphique quotidien** : un point par jour représentant le pourcentage de réussite du jour.
  * **Matrice mensuelle découpée en semaines + bloc de fin de mois** : 4 blocs de 7 jours (semaines 1 à 4) et **un bloc supplémentaire pour les jours restants du mois** (jours 29 à 31 selon le mois), avec des cases contrastées (fait vs non fait vs non applicable avant création) pour lire la régularité d'un coup d'œil.
  * **Bilan mensuel** : taux de réalisation global/par habitude et **moyenne de la note sur 10** (en ignorant les jours non notés).

---

## 2. Schéma SQLite proposé

Trois tables suffisent pour démarrer proprement sans sur-ingénierie :

```sql
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    frequency_type TEXT NOT NULL CHECK (frequency_type IN ('daily', 'weekly_count')),
    target_per_week INTEGER NOT NULL DEFAULT 1 CHECK (target_per_week >= 1),
    created_date TEXT NOT NULL, -- format YYYY-MM-DD
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS daily_checkins (
    checkin_date TEXT PRIMARY KEY, -- format YYYY-MM-DD
    mood_score INTEGER CHECK (mood_score IS NULL OR (mood_score BETWEEN 1 AND 10)),
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS habit_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_id INTEGER NOT NULL,
    entry_date TEXT NOT NULL, -- format YYYY-MM-DD
    completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
    UNIQUE (habit_id, entry_date),
    FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
);
```

* **Pourquoi `UNIQUE (habit_id, entry_date)`** : permet d'utiliser `INSERT ... ON CONFLICT(habit_id, entry_date) DO UPDATE SET completed = excluded.completed` et d'éviter les doublons quand vous modifiez une case.
* **Pourquoi `created_date`** : permet de ne pas compter comme « ratés » les jours antérieurs à la création d'une habitude.

---

## 3. Logique de calcul (quotidien, « 3x / semaine » et mensuel)

Pour éviter les chiffres contradictoires, séparons **la coche brute du jour** (affichée dans la matrice des cases) et **le score pondéré de la semaine** :

### A. Sur une semaine donnée (ex. lundi au dimanche)
Pour chaque habitude active durant la semaine :
* Si `frequency_type == 'daily'` :
  * Attendu sur la semaine = nombre de jours actifs de l'habitude dans la semaine (ex. `7`).
  * Réalisé sur la semaine = nombre de jours où `completed = 1` sur cette période.
  * Écart (`missing`) = $\max(0, \text{attendu} - \text{réalisé})$.
* Si `frequency_type == 'weekly_count'` (ex. `target_per_week = 3`) :
  * Attendu sur la semaine = `target_per_week` (ex. `3`).
  * Réalisé sur la semaine = nombre de jours cochés dans la semaine (ex. `3` ou `2`).
  * **Règle validée** : si `réalisé >= target_per_week`, alors **`missing = 0`** (la semaine est à 100 % sur cette habitude, même si un jour n'a pas été coché).
  * **Règle non atteinte** : si `réalisé < target_per_week`, alors **`missing = target_per_week - réalisé`** (ex. $3 - 2 = 1$ unité manquante).

### B. Comment répartir le manque sur les jours de la semaine
* Soit $\text{total\_attendu}$ la somme des occurrences attendues de toutes les habitudes de la semaine, et $\text{total\_manque}$ la somme des `missing` (uniquement quand l'objectif hebdo d'une habitude est sous son quota).
* **Taux global de la semaine** :
  $$\text{taux\_semaine} = \frac{\text{total\_attendu} - \text{total\_manque}}{\text{total\_attendu}}$$
* **Point quotidien sur le graphique** :
  * Pour chaque jour $d$ de la semaine, on part du ratio des habitudes quotidiennes réalisées ce jour-là (ou des coches du jour), puis on applique la pénalité hebdomadaire au prorata des jours de la semaine (ou on affiche le taux du jour et la moyenne hebdomadaire côte à côte).
  * *Conseil pratique* : gardez une fonction pure en Python (`calculate_week_stats(...)`) facilement testable avec `pytest` avant de la brancher sur les graphiques.

### C. Découpage de la grille mensuelle
* **Blocs 1 à 4** : chacun représente 7 jours (jours 1–7, 8–14, 15–21, 22–28).
* **Bloc supplémentaire (Bloc 5 / Fin de mois)** : créé automatiquement dès que le mois comporte plus de 28 jours, afin d'afficher les jours restants (jours 29 à 30 ou 31) sans surcharger la 4e semaine.

### D. Moyenne mensuelle de la note d'humeur (/10)
```sql
SELECT ROUND(AVG(mood_score), 2) AS avg_mood
FROM daily_checkins
WHERE checkin_date LIKE '2026-12-%'
  AND mood_score IS NOT NULL;
```
* Les jours sans note (`NULL`) sont automatiquement exclus, ce qui évite de faire chuter la moyenne artificiellement.