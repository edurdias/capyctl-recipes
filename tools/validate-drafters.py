#!/usr/bin/env python3
"""Validate catalogs with Keystone, then check numeric copies against immutable Git sources.

Keystone owns the catalog schema. This script does not parse YAML or duplicate it.
Numeric membership is a transcription guard, not proof of row alignment or qualification.
"""

import argparse
from decimal import Decimal
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w.])")
SOURCE = re.compile(r"/shardiolabs/recipes/blob/([0-9a-f]{40})/(comparisons/.+)")
EXPECTED_COUNTS = {
    "gemma-4-26b-a4b-shardiolabs-nvfp4-gb10": (15, 35),
    "gemma-4-31b-w4a16-32gib-gb10": (1, 4),
    "gpt-oss-20b-shardiolabs-gb10": (5, 27),
    "gpt-oss-120b-shardiolabs-gb10": (1, 6),
    "qwen3.6-35b-a3b-shardiolabs-nvfp4-gb10": (2, 12),
    "qwen3.8-27b-shardiolabs-nvfp4-gb10": (2, 9),
    "nemotron-3.5-super-vl-120b-a12b-mtp-gb10": (4, 12),
}


@lru_cache(maxsize=None)
def source_numbers(link):
    parsed = urlparse(link)
    match = SOURCE.fullmatch(unquote(parsed.path))
    if parsed.scheme != "https" or parsed.netloc != "github.com" or not match:
        raise ValueError(f"numeric evidence must name an immutable comparison file: {link}")
    commit, path = match.groups()
    if ".." in Path(path).parts:
        raise ValueError(f"invalid comparison source: {link}")
    result = subprocess.run(
        ["git", "show", f"{commit}:{path}"], cwd=ROOT,
        check=True, capture_output=True, text=True,
    )
    # Keep source precision: never round, convert units, compute ratios, or substitute
    # a different metric. Decimal permits insignificant trailing zeros in YAML/JSON.
    return frozenset(Decimal(token.group()) for token in NUMBER.finditer(result.stdout))


def check_numbers(catalog, label):
    errors = []
    count = 0
    for measurement in catalog["measurements"]:
        numbers = source_numbers(measurement["source"])
        for metric, value in measurement["metrics"].items():
            if value is None:
                continue
            count += 1
            if Decimal(str(value)) not in numbers:
                errors.append(f"{label}: {measurement['id']}.{metric}={value} is absent from its immutable source")
    return count, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--keystone", default=os.environ.get("KEYSTONE_BIN", "keystone"))
    args = parser.parse_args()
    files = args.files or sorted(ROOT.glob("**/drafters.yaml"))
    if not files:
        parser.error("no drafters.yaml catalogs found")
    status = 0
    metric_count = 0
    for file in files:
        result = subprocess.run(
            [args.keystone, "validate", "drafters", "--file", str(file)],
            capture_output=True, text=True,
        )
        if result.returncode:
            print(result.stdout + result.stderr, file=sys.stderr)
            print(
                f"{file}: catalog validation failed. This check requires a Keystone release "
                "containing #273; older releases do not implement 'validate drafters'. "
                "Use KEYSTONE_BIN to select a feature-capable local binary. No schema fallback or skip is allowed.",
                file=sys.stderr,
            )
            status = 1
            continue
        print(result.stdout, end="")
        try:
            shown = subprocess.run(
                [args.keystone, "show", "drafters", "--file", str(file), "--json"],
                check=True, capture_output=True, text=True,
            )
            catalog = json.loads(shown.stdout, parse_float=Decimal, parse_int=Decimal)
            count, errors = check_numbers(catalog, file)
            expected = EXPECTED_COUNTS.get(file.parent.name)
            actual = (len(catalog["entries"]), len(catalog["measurements"]))
            if expected is not None and actual != expected:
                errors.append(f"{file}: expected entries/measurements {expected}, got {actual}")
            metric_count += count
            for error in errors:
                print(error, file=sys.stderr)
            if errors:
                status = 1
        except (ValueError, subprocess.CalledProcessError) as error:
            print(f"{file}: numeric provenance check failed: {error}. Immutable source commits must exist locally (use a full-history checkout).", file=sys.stderr)
            status = 1
    print(f"checked {len(files)} catalog(s), {metric_count} non-null numeric metric(s)")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
