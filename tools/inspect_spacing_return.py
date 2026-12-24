"""Examine one isolated candidate offline. No model access or approval."""
import argparse
from pathlib import Path
import sys
from check_spacing_review import offline


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("review", "prior", "precision", "returned"):
        p.add_argument(field, type=Path)
    p.add_argument("key")
    p.add_argument("gain", type=int, choices=(15,20))
    p.add_argument("report", type=Path)
    args = p.parse_args()
    sys.addaudithook(offline)
    from hypertext.pipeline.spacing_precision import inspect_return
    inspect_return(args.review,args.prior,args.precision,args.returned,args.key,args.gain,args.report)
    print("Held for further review.")


if __name__ == "__main__":
    main()
