"""Validate the sample metadata/markings fixture pairs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from pydantic import ValidationError

from build import SecondSpectrumProcessing


DEFAULT_FIXTURES_DIR = Path(__file__).parent / "unit_tests" / "sample_files"
EXPECTED_ERRORS: dict[str, tuple[str | int, ...] | None] = {
    "fixture_01_valid_full": None,
    "fixture_02_valid_shot_only": None,
    "fixture_03_invalid_metadata_missing_year": ("year",),
    "fixture_04_invalid_chance_missing_points": ("chances", 0, "ptsScored"),
    "fixture_05_invalid_shot_distance_type": ("shots", 0, "distance"),
}


def load_json(path: Path) -> dict[str, Any]:
    """Load a fixture JSON object from disk."""
    with path.open(encoding="utf-8") as file:
        value = json.load(file)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def validate_fixture(fixture_dir: Path, expected_error: tuple[str | int, ...] | None) -> bool:
    """Check one fixture pair against its expected validation outcome."""
    metadata_path = fixture_dir / "metadata.json"
    markings_path = fixture_dir / "basketball-markings.json"

    try:
        metadata = load_json(metadata_path)
        markings = load_json(markings_path)
        processor = SecondSpectrumProcessing(
            metadata_dict=metadata,
            basketball_markings_dict=markings,
        )
    except ValidationError as error:
        if expected_error is None:
            print(f"FAIL {fixture_dir.name}: unexpected model validation error")
            for item in error.errors():
                print(f"  {item['loc']}: {item['msg']}")
            return False

        error_locations = {tuple(item["loc"]) for item in error.errors()}
        if expected_error not in error_locations:
            print(
                f"FAIL {fixture_dir.name}: expected error at {expected_error}, "
                f"got {sorted(error_locations, key=str)}"
            )
            return False

        print(f"PASS {fixture_dir.name}: expected validation error at {expected_error}")
        return True
    except Exception as error:
        print(f"FAIL {fixture_dir.name}: {type(error).__name__}: {error}")
        return False

    if expected_error is not None:
        print(f"FAIL {fixture_dir.name}: expected validation error at {expected_error}, but pair validated")
        return False

    try:
        processor.build_id_mapping()
        processor.build_player_reference()
        processor.build_chance()
        processor.build_shots()
        processor.build_picks()
    except Exception as error:
        print(f"FAIL {fixture_dir.name}: processing failed: {type(error).__name__}: {error}")
        return False

    print(f"PASS {fixture_dir.name}: models and processing methods validated")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixtures-dir",
        type=Path,
        default=DEFAULT_FIXTURES_DIR,
        help="Directory containing one subdirectory per fixture pair.",
    )
    args = parser.parse_args()

    fixtures_dir: Path = args.fixtures_dir
    if not fixtures_dir.is_dir():
        print(f"Fixture directory not found: {fixtures_dir}")
        return 2

    fixture_dirs = {path.name: path for path in fixtures_dir.iterdir() if path.is_dir()}
    failures = 0

    for name in sorted(EXPECTED_ERRORS):
        fixture_dir = fixture_dirs.get(name)
        if fixture_dir is None:
            print(f"FAIL {name}: fixture directory is missing")
            failures += 1
            continue
        if not validate_fixture(fixture_dir, EXPECTED_ERRORS[name]):
            failures += 1

    for name in sorted(fixture_dirs.keys() - EXPECTED_ERRORS.keys()):
        print(f"FAIL {name}: no expected validation outcome is configured")
        failures += 1

    passed = len(EXPECTED_ERRORS) - failures
    print(f"\n{passed}/{len(EXPECTED_ERRORS)} fixture checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
