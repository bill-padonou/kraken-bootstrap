"""Porte qualité (bonus) : le contrat pandera de la sortie du job, app/quality.py."""

import pandas as pd
import pandera.errors
import pytest

from app.main import run, transform
from app.quality import validate_output

pytestmark = pytest.mark.quality


def good_output() -> pd.DataFrame:
    return transform(
        pd.DataFrame(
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
    )


def failing_checks(df: pd.DataFrame) -> set[str]:
    with pytest.raises(pandera.errors.SchemaErrors) as error:
        validate_output(df)
    return set(error.value.failure_cases["check"].astype(str))


@pytest.mark.unit
def test_valid_output_passes():
    validate_output(good_output())


@pytest.mark.unit
def test_duplicate_station_id_is_rejected():
    df = good_output()
    df.loc[1, "station_id"] = 1
    assert "field_uniqueness" in failing_checks(df)


@pytest.mark.unit
def test_fill_rate_out_of_range_is_rejected():
    df = good_output()
    df.loc[0, "fill_rate"] = 1.5
    assert any("in_range" in check for check in failing_checks(df))


@pytest.mark.unit
def test_unknown_status_is_rejected():
    df = good_output()
    df.loc[0, "status"] = "broken"
    assert any("isin" in check for check in failing_checks(df))


@pytest.mark.unit
def test_status_inconsistent_with_counts_is_rejected():
    df = good_output()
    df.loc[0, "status"] = "full"  # 5 vélos, 5 bornes : devrait être ok
    assert "status incohérent avec les compteurs" in failing_checks(df)


@pytest.mark.unit
def test_extra_column_is_rejected():
    df = good_output().assign(debug=1)
    assert "column_in_schema" in failing_checks(df)


@pytest.mark.integration
def test_job_does_not_write_invalid_output(tmp_path):
    # Doublon Bastide (6 -> 5), comme à l'étape 2 du Lab 4 : le job refuse d'écrire.
    source = pd.read_csv("data/stations.csv")
    source.loc[source["name"] == "Bastide", "station_id"] = 5
    broken = tmp_path / "broken.csv"
    source.to_csv(broken, index=False)
    out_dir = tmp_path / "out"
    with pytest.raises(pandera.errors.SchemaErrors):
        run(str(broken), str(out_dir))
    assert not (out_dir / "stations.parquet").exists()
