"""Contrôles qualité du job kraken-bootstrap (Lab 4, version étudiant).

Fichier à copier dans ton dépôt kraken-bootstrap sous `tests/test_quality.py`.
- Les contrôles `unit` travaillent sur un DataFrame en mémoire.
- Les contrôles `integration` lisent la sortie Parquet du job.
- Tout le fichier est marqué `quality` : `pytest -m quality` lance la porte qualité.

Ton travail : implémenter les DEUX contrôles marqués « À implémenter » ci-dessous
(voir l'énoncé du Lab 4). Un contrôle est fourni ; les trois autres restent `skip` pour l'instant.
"""

import os
from pathlib import Path

import pandas as pd
import pytest

from app.main import run

pytestmark = pytest.mark.quality

ROOT = Path(__file__).resolve().parents[1]
# Même variable que le job : SOURCE_URL=<fichier cassé> doit faire échouer la porte.
SOURCE = os.environ.get("SOURCE_URL", str(ROOT / "data" / "stations.csv"))
EXPECTED_STATUS = {"ok", "empty", "full"}


def small_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "station_id": [1, 2, 3],
            "name": ["Victoire", "Quinconces", "Gare"],
            "bikes_available": [5, 0, 10],
            "docks_available": [5, 10, 0],
            "lat": [44.83, 44.84, 44.82],
            "lon": [-0.57, -0.57, -0.55],
            "updated_at": ["2026-11-09T08:00:00"] * 3,
        }
    )


@pytest.fixture(scope="module")
def job_output(tmp_path_factory) -> pd.DataFrame:
    out_dir = tmp_path_factory.mktemp("out")
    return pd.read_parquet(run(SOURCE, str(out_dir)))


# --- unit -----------------------------------------------------------------


@pytest.mark.unit
def test_unit_status_is_a_known_value():
    pytest.skip("À FAIRE plus tard (non obligatoire)")


# --- integration ----------------------------------------------------------


@pytest.mark.integration
def test_integration_row_count_is_plausible(job_output):
    # Fourni : sur une table vide, les deux contrôles à écrire passeraient quand même.
    assert len(job_output) >= 5


@pytest.mark.integration
def test_integration_fill_rate_is_between_0_and_1(job_output):
    pytest.skip("À FAIRE plus tard (non obligatoire)")


@pytest.mark.integration
def test_integration_key_columns_have_no_nulls(job_output):
    # Contrôle 1 sur 2 : aucune valeur manquante sur les colonnes clés.
    key_columns = ["station_id", "name", "fill_rate", "status"]
    missing = {
        column: int(job_output[column].isna().sum())
        for column in key_columns
        if not job_output[column].notna().all()
    }
    assert not missing, f"Valeurs manquantes (colonne → nombre) : {missing}"


@pytest.mark.integration
def test_integration_station_id_is_unique(job_output):
    # Contrôle 2 sur 2 : station_id est une clé, elle doit être unique dans la sortie.
    duplicated = job_output.loc[job_output["station_id"].duplicated(), "station_id"]
    assert job_output["station_id"].is_unique, (
        f"station_id en double : {sorted(duplicated.unique().tolist())}"
    )


@pytest.mark.integration
def test_integration_columns_and_types(job_output):
    pytest.skip("À FAIRE plus tard (non obligatoire)")
