"""Every column of every processed CSV must be described in docs/DICIONARIO_DE_DADOS.md."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DICTIONARY = (ROOT / "docs" / "DICIONARIO_DE_DADOS.md").read_text(encoding="utf-8")


def test_every_csv_column_is_documented():
    missing = []
    for path in sorted((ROOT / "data" / "processed").glob("*.csv")):
        name = "primavera_2026_ranking.csv" if path.name.startswith("primavera_") else path.name
        assert f"data/processed/{name}" in DICTIONARY, f"{path.name} has no section"
        with open(path, encoding="utf-8") as f:
            header = next(csv.reader(f))
        missing += [f"{path.name}:{c}" for c in header if f"`{c}`" not in DICTIONARY]
    assert not missing, f"undocumented columns: {missing}"
