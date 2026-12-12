"""Produce independent offline measurements. This cannot submit, stamp or publish."""
import argparse
from pathlib import Path
import sys
from check_spacing_review import offline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("review", "measurements", "new_directory"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    sys.addaudithook(offline)
    from hypertext.pipeline.spacing_precision import export
    print(export(args.review, args.measurements, args.new_directory))


if __name__ == "__main__":
    main()
