"""Contrat de données de la sortie du job (bonus Kraken : contrôles qualité avec pandera).

Le schéma décrit ce qu'est une sortie valide : colonnes, types, bornes, unicité,
valeurs autorisées et cohérence entre colonnes. Il est appliqué à deux endroits :
- dans le job lui-même (app.main.run) : une sortie invalide n'est jamais écrite,
  la tâche Airflow échoue au lieu de publier une donnée fausse ;
- dans la porte qualité de la CI (tests marqués quality) : la PR est bloquée.
"""

import pandera.pandas as pa
from pandera.pandas import Check, Column

STATUSES = ["ok", "empty", "full"]


def _status_matches_counts(df) -> bool:
    """status est déduit des compteurs : full si plus de bornes, empty si plus de vélos."""
    expected = df["bikes_available"].eq(0).map({True: "empty", False: "ok"})
    expected = expected.where(df["docks_available"].ne(0), "full")
    return bool((df["status"] == expected).all())


def _fill_rate_matches_counts(df) -> bool:
    """fill_rate = vélos / capacité, arrondi à 2 décimales."""
    capacity = df["bikes_available"] + df["docks_available"]
    return bool(((df["bikes_available"] / capacity).round(2) - df["fill_rate"]).abs().le(1e-9).all())


OUTPUT_SCHEMA = pa.DataFrameSchema(
    {
        "station_id": Column(int, Check.ge(1), unique=True, nullable=False),
        "name": Column(str, Check.str_length(min_value=1), nullable=False),
        "bikes_available": Column(int, Check.ge(0), nullable=False),
        "docks_available": Column(int, Check.ge(0), nullable=False),
        "lat": Column(float, Check.in_range(-90, 90), nullable=False),
        "lon": Column(float, Check.in_range(-180, 180), nullable=False),
        "updated_at": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")),
        "fill_rate": Column(float, Check.in_range(0, 1), nullable=False),
        "status": Column(str, Check.isin(STATUSES), nullable=False),
    },
    checks=[
        Check(lambda df: (df["bikes_available"] + df["docks_available"]).gt(0).all(),
              error="station sans capacité (0 vélo et 0 borne) dans la sortie"),
        Check(_status_matches_counts, error="status incohérent avec les compteurs"),
        Check(_fill_rate_matches_counts, error="fill_rate incohérent avec les compteurs"),
    ],
    strict=True,  # aucune colonne en plus ou en moins
    name="stations_output",
)


def validate_output(df):
    """Valide toute la sortie et remonte TOUTES les erreurs d'un coup (lazy=True)."""
    return OUTPUT_SCHEMA.validate(df, lazy=True)
