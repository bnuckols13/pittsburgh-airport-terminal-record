#!/usr/bin/env python3
"""
verify.py -- the check a reader runs. No network, no keys.

Two jobs:
  1. Integrity: re-hash every archived source and compare to its recorded .sha256 sidecar.
  2. Resolution: every source_id cited in 02-data/ must resolve to a source that is in
     sources.json and captured. A figure whose source is not archived does not pass.

    python 03-harness/verify.py

Exit 0 = every source hashes clean and every cited figure resolves to an archived source.
"""
import csv, hashlib, json, pathlib, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCH = ROOT / "01-sources-archive"
DATA = ROOT / "02-data"

DATA_FILES = ("cost_revisions.csv", "passengers.csv", "capacity.csv",
              "financing.csv", "debt_service.csv", "impact_claims.csv")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    cfg = json.loads((ARCH / "sources.json").read_text(encoding="utf-8"))

    print("Integrity (re-hash every archived source):")
    ok = missing = bad = 0
    for s in cfg["sources"]:
        p = ARCH / s["path"]
        side = p.with_suffix(p.suffix + ".sha256")
        if not p.exists():
            print(f"  NOT CAPTURED  {s['id']}"); missing += 1; continue
        if not side.exists():
            print(f"  NO SIDECAR    {s['id']}"); bad += 1; continue
        recorded = side.read_text(encoding="utf-8").split()[0]
        actual = sha256(p)
        if recorded == actual:
            print(f"  OK            {s['id']}  {actual[:16]}..."); ok += 1
        else:
            print(f"  HASH MISMATCH {s['id']}"); bad += 1

    print("\nResolution (every cited figure resolves to an archived source):")
    captured_ids = {s["id"] for s in cfg["sources"]
                    if (ARCH / s["path"]).exists()
                    and (ARCH / s["path"]).with_suffix((ARCH / s["path"]).suffix + ".sha256").exists()}
    cited = set()
    for name in DATA_FILES:
        fp = DATA / name
        if not fp.exists():
            continue
        with open(fp, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                for sid in (row.get("source_id") or "").split("/"):
                    sid = sid.strip()
                    if sid:
                        cited.add(sid)
    unresolved = 0
    for sid in sorted(cited):
        if sid in captured_ids:
            print(f"  RESOLVES      {sid}")
        else:
            print(f"  UNRESOLVED    {sid}"); unresolved += 1

    print(f"\n{ok} verified, {missing} not captured, {bad} failed; {unresolved} cited source(s) unresolved.")
    return 0 if (bad == 0 and missing == 0 and unresolved == 0) else 1

if __name__ == "__main__":
    sys.exit(main())
