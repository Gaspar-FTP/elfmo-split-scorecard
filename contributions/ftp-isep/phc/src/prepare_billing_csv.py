"""Prepare a local PHC CSV using the supplied, ordered header mapping.

No values are converted, trimmed or deduplicated. Source rows are never printed.
The billing mapping is the default; other exports pass their own mapping with
--schema. A headerless export (--headerless) gets its header from the mapping.
Only Python's standard library is required.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path


SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "billing-columns.csv"
SCHEMA_FIELDS = ["position", "table", "source_column", "local_column"]
OPTIONAL_FIELDS = ["data_type"]
TABLES = {"FT", "FI", "CL", "PE", "BO", "BI", "RE", "RL", "FO", "FN", "ST"}
DELIMITERS = {"tab": "\t", "semicolon": ";", "comma": ","}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_columns(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames not in (SCHEMA_FIELDS, SCHEMA_FIELDS + OPTIONAL_FIELDS):
            raise ValueError("The schema must contain the documented mapping fields.")
        columns = list(reader)
    if not columns:
        raise ValueError("The schema is empty.")
    for position, column in enumerate(columns, 1):
        if column["position"] != str(position):
            raise ValueError("Schema positions must be consecutive and start at 1.")
        if column["table"] not in TABLES:
            raise ValueError("Unexpected source table in the schema.")
        expected = column["table"].lower() + "__" + column["source_column"]
        if column["local_column"] != expected:
            raise ValueError("Local column names must retain the table and source name.")
    local_names = [column["local_column"] for column in columns]
    if len(set(local_names)) != len(local_names):
        raise ValueError("The local column names are not unique.")
    return columns


def check_header(reader, columns):
    header = next(reader, None)
    expected = [column["source_column"] for column in columns]
    if header is None:
        raise ValueError("The source file is empty.")
    if len(header) != len(expected):
        raise ValueError(
            "Source header has {} columns; this mapping requires {}.".format(
                len(header), len(expected)
            )
        )
    for position, (actual, wanted) in enumerate(zip(header, expected), 1):
        if actual != wanted:
            raise ValueError("Source header differs at column {}.".format(position))


def skip_header(reader, columns, headerless):
    """Check and consume the source header, unless the export has none."""
    if not headerless:
        check_header(reader, columns)


def prepare(source, output, schema, delimiter, data_class="unknown", headerless=False):
    source = source.resolve(strict=True)
    schema = schema.resolve(strict=True)
    output = output.resolve()
    metadata_path = output.with_suffix(".metadata.json")
    if source in {output, metadata_path} or schema in {output, metadata_path}:
        raise ValueError("The output paths must be different from the inputs.")
    if output.exists() or metadata_path.exists():
        raise ValueError("Output already exists; choose a new output filename.")
    columns = load_columns(schema)
    source_hash = sha256(source)

    # Validate the entire source before creating an output file.
    row_count = 0
    with source.open(encoding="utf-8-sig", newline="") as source_file:
        reader = csv.reader(source_file, delimiter=delimiter, strict=True)
        skip_header(reader, columns, headerless)
        for row_number, row in enumerate(reader, 1 if headerless else 2):
            if len(row) != len(columns):
                raise ValueError(
                    "Source record {} has {} columns; expected {}.".format(
                        row_number, len(row), len(columns)
                    )
                )
            row_count += 1
    if row_count == 0:
        raise ValueError("The source has no data records.")

    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents accidentally replacing an earlier local copy.
    with output.open("x", encoding="utf-8-sig", newline="") as destination:
        try:
            writer = csv.writer(destination, delimiter=";", lineterminator="\r\n")
            writer.writerow([column["local_column"] for column in columns])
            with source.open(encoding="utf-8-sig", newline="") as source_file:
                reader = csv.reader(source_file, delimiter=delimiter, strict=True)
                skip_header(reader, columns, headerless)
                for row in reader:
                    writer.writerow(row)
        except BaseException:
            destination.close()
            output.unlink()
            raise

    # Verify every cell against the source, without exposing record contents.
    try:
        with source.open(encoding="utf-8-sig", newline="") as original_file:
            with output.open(encoding="utf-8-sig", newline="") as result_file:
                original = csv.reader(original_file, delimiter=delimiter, strict=True)
                result = csv.reader(result_file, delimiter=";", strict=True)
                skip_header(original, columns, headerless)
                if next(result) != [column["local_column"] for column in columns]:
                    raise ValueError("Output header verification failed.")
                verified_rows = 0
                for row_number, expected in enumerate(original, 1 if headerless else 2):
                    if next(result, None) != expected:
                        raise ValueError(
                            "Output value verification failed at record {}.".format(
                                row_number
                            )
                        )
                    verified_rows += 1
                if next(result, None) is not None or verified_rows != row_count:
                    raise ValueError("Output record count verification failed.")
        if sha256(source) != source_hash:
            raise ValueError("The input changed during conversion.")
    except BaseException:
        output.unlink()
        raise

    metadata = {
        "format_version": 1,
        "source_format": "headerless_delimited_text" if headerless else "headered_delimited_text",
        "source_delimiter": delimiter,
        "source_sha256": source_hash,
        "schema_sha256": sha256(schema),
        "output_delimiter": ";",
        "output_encoding": "utf-8-sig",
        "output_sha256": sha256(output),
        "columns": len(columns),
        "rows": row_count,
        "all_data_cells_equal_to_source": True,
        "source_unchanged": True,
        # Declared by whoever runs the conversion; the converter cannot tell
        # synthetic data from a real PHC export with the same columns.
        "data_class": data_class,
    }
    with metadata_path.open("x", encoding="utf-8", newline="\n") as destination:
        json.dump(metadata, destination, indent=2, ensure_ascii=True)
        destination.write("\n")
    return metadata


def main(default_schema=SCHEMA, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--input", type=Path, required=True, help="Export file")
    parser.add_argument("--output", type=Path, required=True, help="New local CSV path")
    parser.add_argument("--schema", type=Path, default=default_schema)
    parser.add_argument("--delimiter", choices=DELIMITERS, default="tab")
    parser.add_argument(
        "--data-class",
        choices=["synthetic", "unknown"],
        default="unknown",
        help="Recorded in the metadata; use synthetic only when the data owner confirmed it",
    )
    parser.add_argument(
        "--headerless",
        action="store_true",
        help="The export has no header row; the header is taken from the mapping",
    )
    args = parser.parse_args()
    try:
        metadata = prepare(
            args.input,
            args.output,
            args.schema,
            DELIMITERS[args.delimiter],
            args.data_class,
            args.headerless,
        )
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.exit(1, "Error: {}\n".format(error))
    print(
        json.dumps(
            {
                "rows": metadata["rows"],
                "columns": metadata["columns"],
                "all_data_cells_equal_to_source": True,
                "source_unchanged": True,
                "data_class": metadata["data_class"],
            }
        )
    )


if __name__ == "__main__":
    main()
