"""Create fresh numerical sidecars to the previous 240 source reviews. No rendering."""
import argparse
from pathlib import Path
import sys

from check_spacing_review import offline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.addaudithook(offline)
    from hypertext.pipeline.spacing_limits import export
    rows = export(args.source_run, args.output)
    print(len(rows), "measurement plans. Both original backs. No candidate images.")


if __name__ == "__main__":
    main()
