#!/usr/bin/env python3
"""Download the five ABAC Lab policies and their README prose at the exact
commit used in the paper, and verify every file against its SHA-256.

The files are third-party material without a stated licence, so they are not
redistributed in this dataset; this script reconstructs them byte for byte.

Usage:  python3 scripts/fetch_abaclab.py [OUTDIR]     (default: ./abaclab_data)
Writes OUTDIR/abaclab/*.abac and OUTDIR/prose/*.md, the layout the analysis
code expects under code/data/. Exits non-zero if any checksum differs.
Standard library only.
"""
import csv, hashlib, os, sys, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(HERE, "third_party", "abaclab_manifest.csv")
RAW = "https://raw.githubusercontent.com/ABAC-Lab-Admin/ABAC-Lab/{commit}/{path}"


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else "abaclab_data"
    bad = 0
    for row in csv.DictReader(open(MANIFEST, newline="")):
        url = RAW.format(commit=row["commit"], path=row["upstream_path"])
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        ok = hashlib.sha256(data).hexdigest() == row["sha256"]
        bad += not ok
        dst = os.path.join(out, row["local_path"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
        print(("OK      " if ok else "MISMATCH"), row["local_path"], f"({len(data)} bytes)")
    print("all files verified" if not bad else f"{bad} file(s) failed verification")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
