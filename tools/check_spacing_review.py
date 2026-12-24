"""Offline CLI. A run can only create a fresh evidence folder. No worker, network or key."""
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "package"), str(ROOT / "scripts/pipeline")]


def offline(event, args):
    if event == "subprocess.Popen" and args[:2] == (
            "fc-match", ["fc-match", "-f", "%{file}", "Liberation Serif"]):
        return
    if event.startswith(("socket.", "subprocess.", "os.exec", "os.spawn", "os.posix_spawn")) or event in (
            "os.system", "os.fork", "os.forkpty"):
        raise RuntimeError("not available in offline inspection: " + event)


def run():
    sys.addaudithook(offline)
    from hypertext.pipeline import spacing_review as sr
    import subprocess
    font = Path(subprocess.run(["fc-match", "-f", "%{file}", "Liberation Serif"],
                               capture_output=True, text=True, check=True).stdout.strip())
    sr.verified(font, "9caef765d2e891c10dd73658894f01e660fe0c1c83e0bda7d6edf561d8f623d4")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pilots", action="store_true")
    args = parser.parse_args()
    out = args.output.absolute()
    sr.require(out.resolve() == out and not out.is_relative_to(ROOT), "use a new evidence sibling")
    out.mkdir(exist_ok=False)
    forms = out / "requests"
    forms.mkdir()
    cards = sr.edition()
    pilots = ["w003", "w004", "l019", "l027", "l028", "w058", "w054"]
    order = pilots if args.pilots else pilots + sorted(set(cards) - set(pilots))
    evidence = []
    for k in order:
        item = cards[k]
        if item["role"] == "back":
            for name in ("source", "print"):
                sr.verified(ROOT / item[name], item[name + "_sha256"])
            continue
        for gain in (15, 20):
            tag = f"{k}-{gain}"
            request = forms / (tag + ".json")
            sr.write(request, sr.json_text(sr.form(k, item, gain)))
            print("Checking", tag, item["label"], flush=True)
            evidence.append(sr.proof(out / tag, request))
    sr.require(len(evidence) == (14 if args.pilots else 240), "coverage")
    sr.write(out / "source-review.json", sr.json_text(evidence))
    print(len(evidence), "offline packages at two gains. No candidate images.")


if __name__ == "__main__":
    run()
