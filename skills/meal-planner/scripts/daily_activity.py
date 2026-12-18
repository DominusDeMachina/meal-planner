#!/usr/bin/env python3
"""Read one source of daily activity summaries from a UTF-8 CSV without writing files.

Map columns by their exact headers. Use one row per local day and one energy
unit for all mapped energy columns. Values are observations, not proof of wear.
"""
import argparse
import csv
import json
import math
from datetime import date, datetime, timedelta

ENERGY = ("total", "active", "resting")
FIELDS = ENERGY + ("steps", "minutes")


def number(text, decimal):
    text = text.strip()
    if not text:
        return None
    if decimal == ",":
        if "." in text:
            raise ValueError
        text = text.replace(",", ".")
    value = float(text)
    if value < 0 or not math.isfinite(value):
        raise ValueError
    return value


def read_days(stream, options, columns):
    reader = csv.DictReader(stream, delimiter=options.delimiter, strict=True)
    for header in [options.date, *columns.values()]:
        if (reader.fieldnames or []).count(header) != 1:
            raise ValueError("A requested header is missing or ambiguous. Check the delimiter and names.")
    days = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Unexpected number of fields on line {reader.line_num}.")
        try:
            day = datetime.strptime(row[options.date].strip(), options.date_format).date()
        except ValueError:
            raise ValueError(f"Check the date format on line {reader.line_num}.") from None
        if not options.start <= day <= options.end:
            continue
        if day in days:
            raise ValueError(f"Multiple rows on {day}. Resolve duplicates or use a daily report.")
        data = {}
        for field, column in columns.items():
            try:
                value = number(row[column], options.decimal)
            except ValueError:
                raise ValueError(f"Check {field} and decimal separator on line {reader.line_num}.") from None
            if value is None:
                continue
            if field in ENERGY:
                if options.energy_unit == "kJ":
                    value /= 4.184
                field += "_kcal"
            data[field] = round(value, 3)
        days[day] = data
    if not any(days.values()):
        raise ValueError("No observations in this date range.")
    return {str(d): days.get(d, {}) for d in
            (options.start + timedelta(days=n) for n in range((options.end - options.start).days + 1))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--date", required=True, metavar="HEADER")
    parser.add_argument("--date-format", default="%Y-%m-%d", help="Python strptime pattern. Default YYYY-MM-DD.")
    for key in ("start", "end"):
        parser.add_argument("--" + key, required=True, type=date.fromisoformat, metavar="YYYY-MM-DD")
    for key in FIELDS:
        parser.add_argument("--" + key, metavar="HEADER")
    parser.add_argument("--energy-unit", choices=("kcal", "kJ"))
    parser.add_argument("--decimal", default=".", choices=(".", ","))
    parser.add_argument("--delimiter", default=",", choices=(",", ";", "\t"))
    args = parser.parse_args()
    columns = {key: getattr(args, key) for key in FIELDS if getattr(args, key)}
    if args.start > args.end:
        parser.error("--end must be on or after --start")
    if not columns or len({args.date, *columns.values()}) != len(columns) + 1:
        parser.error("Choose at least one measurement. Use different columns for each field.")
    if any(field in columns for field in ENERGY) and not args.energy_unit:
        parser.error("Confirm the energy unit with --energy-unit kcal or --energy-unit kJ.")
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            days = read_days(stream, args, columns)
    except (OSError, UnicodeError, csv.Error):
        parser.error("Cannot read UTF-8 CSV. Check file access and format.")
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({"coverage": "Days may be partial. Missing means unknown. Do not add components to a total.",
                      "days": days}, allow_nan=False))


if __name__ == "__main__":
    main()
