"""Fail CI when a JMeter JTL is empty or contains unsuccessful samples."""

import argparse
import csv
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jtl", type=Path)
    args = parser.parse_args()

    if not args.jtl.is_file():
        print(f"No se encontró el resultado JMeter: {args.jtl}", file=sys.stderr)
        return 1

    with args.jtl.open(newline="", encoding="utf-8") as result_file:
        reader = csv.DictReader(result_file)
        if not reader.fieldnames or "success" not in reader.fieldnames:
            print("El JTL no contiene la columna CSV 'success'", file=sys.stderr)
            return 1
        rows = list(reader)

    if not rows:
        print("El JTL está vacío; JMeter no ejecutó muestras", file=sys.stderr)
        return 1

    failures = [row for row in rows if row.get("success", "").lower() != "true"]
    print(f"Muestras JMeter: {len(rows)}; fallidas: {len(failures)}")
    for row in failures:
        detail = row.get("failureMessage") or row.get("responseMessage") or "sin detalle"
        print(
            f"FALLÓ {row.get('label', 'sampler')} "
            f"(HTTP {row.get('responseCode', '?')}): {detail}",
            file=sys.stderr,
        )

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
