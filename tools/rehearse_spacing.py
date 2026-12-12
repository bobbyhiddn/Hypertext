"""Rehearse an offline Word or Lot request, or screen a captured return."""
import argparse
from pathlib import Path
import sys

from check_spacing_review import offline


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for arg in ("sources", "previous", "current"):
        p.add_argument(arg, type=Path)
    sub = p.add_subparsers(dest="action", required=True)
    export = sub.add_parser("export", allow_abbrev=False)
    export.add_argument("output", type=Path)
    export.add_argument("--pilots", action="store_true")
    screen = sub.add_parser("inspect", allow_abbrev=False)
    screen.add_argument("key")
    screen.add_argument("gain", type=int, choices=(15, 20))
    for arg in ("request", "capture", "output"):
        screen.add_argument(arg, type=Path)
    args = p.parse_args()
    sys.addaudithook(offline)
    from verify_template_package import verify_package
    from hypertext.pipeline import spacing_request as req
    errors = verify_package(req.sr.ROOT)
    req.require(not errors, "template preflight failed " + str(errors))
    req.metric_font()
    edition = req.Edition(args.sources, args.previous, args.current)
    if args.action == "export":
        rows = req.export(edition, args.output, pilots=args.pilots)["requests"]
        print(len(rows), "offline plans.", sum(r["decision"] == "deficit" for r in rows),
              "with insufficient room. No images requested.")
    else:
        from hypertext.pipeline.spacing_receipt import inspect
        inspect(edition, args.key, args.gain, args.request, args.capture, args.output)
        print("Held for further review.")


if __name__ == "__main__":
    main()
