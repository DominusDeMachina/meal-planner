#!/usr/bin/env python3
"""Read Apple Health activity by recorded local day from export.xml or export.zip.

Source IDs group identical sourceName labels within one run. They cannot distinguish
devices sharing a label or reproduce Apple's source priority. A sum covers observed
samples only. Invalid, overlapping or multi-day samples suppress the affected sums.
"""

import argparse
import json
import math
import zipfile
import zlib
from collections import defaultdict
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.parsers import expat


METRICS = {
    "HKQuantityTypeIdentifierStepCount": "steps",
    "HKQuantityTypeIdentifierActiveEnergyBurned": "active_kcal",
    "HKQuantityTypeIdentifierBasalEnergyBurned": "resting_kcal",
}
STAMP = "%Y-%m-%d %H:%M:%S %z"


@contextmanager
def xml_stream(path):
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            members = [m for m in archive.infolist() if m.filename.split("/")[-1] == "export.xml"]
            if len(members) != 1:
                raise ValueError("Expected exactly one export.xml in the archive")
            with archive.open(members[0]) as stream:
                yield stream
    else:
        with path.open("rb") as stream:
            yield stream


def reject_entity(*args):
    raise ValueError("Entities and external references are prohibited")


def check_doctype(name, system_id, public_id, internal):
    if name != "HealthData" or system_id is not None or public_id is not None:
        reject_entity()


def days_between(first, last):
    for offset in range((last - first).days + 1):
        yield first + timedelta(days=offset)


def parse_day(text):
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise argparse.ArgumentTypeError("Expected YYYY-MM-DD")
    return day


def summarize(samples):
    issues = {issue for _, _, _, issue in samples if issue}
    samples.sort(key=lambda s: s[:2])
    for previous, current in zip(samples, samples[1:]):
        if current[0] < previous[1] or current[0] == previous[0]:
            issues.add("overlap_or_duplicate")
            break
    result = {"records": len(samples), "sum": None}
    if issues:
        result["issues"] = sorted(issues)
    else:
        result["sum"] = round(math.fsum(s[2] for s in samples), 3)
    return result


def activity(stream, first, last):
    groups = defaultdict(list)
    sources = {}
    lower, upper = first.isoformat(), last.isoformat()
    root_seen = False

    def visit(tag, attrs):
        nonlocal root_seen
        if not root_seen:
            if tag != "HealthData":
                raise ValueError("Expected HealthData")
            root_seen = True
        if tag != "Record" or attrs.get("type") not in METRICS:
            return
        raw_start, raw_end = attrs["startDate"], attrs["endDate"]
        # Skip unrelated years without parsing millions of timestamps.
        if (max(raw_start[:10], raw_end[:10]) < lower
                or min(raw_start[:10], raw_end[:10]) > upper):
            return
        start = datetime.strptime(raw_start, STAMP)
        end = datetime.strptime(raw_end, STAMP)
        # An interval ending at midnight belongs to the preceding day.
        through = end - timedelta(microseconds=1) if end > start else end
        left, right = sorted((start.date(), through.date()))
        metric = METRICS[attrs["type"]]
        source = attrs.get("sourceName", "").strip()
        sid = sources.setdefault(source, f"S{len(sources) + 1}")
        unit = attrs.get("unit")
        try:
            value = float(attrs.get("value", ""))
        except ValueError:
            value = math.nan
        issue = None
        if not source:
            issue = "missing_source"
        elif end < start or through.date() < start.date():
            issue = "invalid_interval"
        elif left != right:
            issue = "crosses_midnight"
        elif not math.isfinite(value) or value < 0:
            issue = "invalid_value"
        elif metric != "steps" and unit == "kJ":
            value /= 4.184
        # HealthKit's large calorie (Cal) equals 1 kcal. Keep case significant.
        elif unit not in (("count",) if metric == "steps" else ("kcal", "Cal")):
            issue = "unsupported_unit"
        for day in days_between(max(first, left), min(last, right)):
            groups[day, sid, metric].append((start, end, value, issue))

    parser = expat.ParserCreate()
    parser.StartDoctypeDeclHandler = check_doctype
    parser.EntityDeclHandler = reject_entity
    parser.ExternalEntityRefHandler = reject_entity
    parser.SkippedEntityHandler = reject_entity
    # Ensure even undeclared parameter references reach the rejection handler.
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_ALWAYS)
    parser.StartElementHandler = visit
    parser.ParseFile(stream)
    days = {day.isoformat(): {} for day in days_between(first, last)}
    for (day, sid, metric), samples in groups.items():
        days[day.isoformat()].setdefault(sid, {})[metric] = summarize(samples)
    return {
        "coverage": "Days may be partial. Missing or null means unknown. Never add sources together.",
        "days": days,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("export", type=Path)
    for flag in ("--start", "--end"):
        cli.add_argument(flag, required=True, type=parse_day, metavar="YYYY-MM-DD")
    args = cli.parse_args()
    if args.end < args.start:
        cli.error("--end must be on or after --start")
    try:
        with xml_stream(args.export) as stream:
            result = activity(stream, args.start, args.end)
    except (OSError, ValueError, LookupError, RuntimeError, OverflowError,
            zipfile.BadZipFile, zlib.error, expat.ExpatError):
        cli.error("Cannot read a supported Apple Health export. Check XML, timestamps and archive contents.")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
