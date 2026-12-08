#!/usr/bin/env python3
"""Redraws the card from this folder's files alone and compares it with the copy held here; then plants a fault.

    python3 -I -B selftest.py

1. Copies this folder into a new temporary folder and runs build.py there into redraw/.
   The same means: figure.html, elements.tsv, crops.tsv and every crops/*.png byte for byte equal to the copies in
   figure/. figure.png is compared too and reported; with another browser build or other fonts its pixels may differ.
2. Planted fault: a second copy whose strings.tsv prints "7pm" where row T9 prints "6pm". build.py must draw it
   (exit 0) and elements.tsv must then differ from the copy held here; a build that stops with an error is not
   counted as a fault caught.
Exit 0 when 1 is the same and 2 is caught. Writes only inside the temporary folders; removes nothing.
"""
import filecmp
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAME = ["figure.html", "elements.tsv", "crops.tsv"]


def copy_folder():
    dst = Path(tempfile.mkdtemp(prefix="dec_3_2013_")) / "entry"
    shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns("redraw", "__pycache__"))
    return dst


def build(folder):
    r = subprocess.run([sys.executable, "-I", "-B", "build.py", "--strings", "strings.tsv", "--pages", "pages",
                        "--out", "redraw"], cwd=folder, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def main():
    ok = True
    a = copy_folder()
    rc, out = build(a)
    print(f"redraw: build exit {rc}; {out[0] if out else ''}")
    names = SAME + sorted("crops/" + p.name for p in (HERE / "figure" / "crops").glob("*.png"))
    same = [n for n in names if rc == 0 and filecmp.cmp(a / "redraw" / n, HERE / "figure" / n, shallow=False)]
    print(f"redraw: {len(same)} of {len(names)} files byte for byte the same "
          f"(figure.html, elements.tsv, crops.tsv, {len(names) - 3} crops)")
    ok &= rc == 0 and len(same) == len(names)
    if rc == 0:
        png = filecmp.cmp(a / "redraw" / "figure.png", HERE / "figure" / "figure.png", shallow=False)
        print(f"redraw: figure.png {'the same bytes' if png else 'differs in bytes (browser or fonts)'}")
    b = copy_folder()
    t = (b / "strings.tsv").read_text(encoding="utf-8")
    t2 = t.replace("Bill will need to depart no later than 6pm.", "Bill will need to depart no later than 7pm.", 1)
    (b / "strings.tsv").write_text(t2, encoding="utf-8")
    rc2, out2 = build(b)
    caught = rc2 == 0 and t2 != t and not filecmp.cmp(b / "redraw" / "elements.tsv", HERE / "figure" / "elements.tsv",
                                                      shallow=False)
    print(f"planted fault (6pm changed to 7pm in strings.tsv): build exit {rc2}; "
          f"{'caught: elements.tsv differs' if caught else 'NOT caught'}")
    ok &= caught
    print("selftest: PASS" if ok else "selftest: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
