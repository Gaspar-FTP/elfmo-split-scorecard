"""Prepare a local employee CSV using the supplied PE column mapping."""

from pathlib import Path

from prepare_billing_csv import main


SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "employees-columns.csv"


if __name__ == "__main__":
    main(default_schema=SCHEMA, description=__doc__)
