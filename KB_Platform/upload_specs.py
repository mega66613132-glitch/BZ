#!/usr/bin/env python3
"""Upload newest local 3GPP PDF revisions to RAGFlow."""
import argparse, os, re, sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent / "3GPP_Specs"
ENV = Path(__file__).resolve().parent / "uploader.env"
PATTERN = re.compile(r"ts_1(?P<ts>\d{5})v(?P<rev>\d{6})p\.pdf$", re.I)

def latest_pdfs():
    latest = {}
    unmatched = []
    for path in ROOT.rglob("*.pdf"):
        m = PATTERN.fullmatch(path.name)
        if m:
            ts, rev = m.group("ts"), int(m.group("rev"))
            if ts not in latest or rev > latest[ts][0]: latest[ts] = (rev, path)
        else: unmatched.append(path)
    if unmatched: print(f"WARNING: {len(unmatched)} PDF(s) do not match expected ETSI filename pattern; excluded", file=sys.stderr)
    return [v[1] for _, v in sorted(latest.items())]

def load_env():
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip(chr(34) + chr(39)))

def checked(response):
    response.raise_for_status()
    result = response.json()
    if result.get("code") != 0:
        sys.exit(f"RAGFlow API error: {result.get('message', 'unknown response')}")
    return result.get("data")

def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true", help="upload first five TS")
    mode.add_argument("--all-latest", action="store_true", help="latest revision of every TS")
    ap.add_argument("--dry-run", action="store_true", help="show selection without API writes")
    a = ap.parse_args()
    files = latest_pdfs()
    if a.pilot: files = files[:5]
    if not files: sys.exit("No matching PDFs under " + str(ROOT))
    if a.dry_run:
        for f in files: print("DRY RUN", f)
        print(f"{len(files)} files; no network writes")
        return
    load_env()
    base = os.environ.get("RAGFLOW_URL", "").rstrip("/")
    key, dataset = os.environ.get("API_KEY"), os.environ.get("DATASET_ID")
    if not (base and key and dataset): sys.exit("Set RAGFLOW_URL, API_KEY, DATASET_ID in uploader.env")
    s = requests.Session(); s.trust_env = False; s.headers["Authorization"] = f"Bearer {key}"
    # Never overwrite existing names: RAGFlow duplicate rejection protects indexed content.
    docs = []
    page = 1
    while True:
        resp = s.get(f"{base}/api/v1/datasets/{dataset}/documents", params={"page": page, "page_size": 100}, timeout=30)
        data = checked(resp)
        batch = data.get("docs", []) if isinstance(data, dict) else data
        if not batch: break
        docs.extend(batch)
        if len(batch) < 100: break
        page += 1
    names = {d.get("name", "") for d in docs if isinstance(d, dict)}
    by_ts = {}
    for n in names:
        m = PATTERN.fullmatch(n)
        if m: by_ts.setdefault(m.group("ts"), set()).add(n)
    for f in files:
        m = PATTERN.fullmatch(f.name); assert m
        prior = by_ts.get(m.group("ts"), set())
        if prior:
            print("SKIP TS already has indexed revision:", sorted(prior)); continue
        with f.open("rb") as stream:
            r = s.post(f"{base}/api/v1/datasets/{dataset}/documents", files={"file": (f.name, stream, "application/pdf")}, timeout=180)
        payload = checked(r)
        ids = [x.get("id") for x in payload if isinstance(x, dict) and x.get("id")] if isinstance(payload, list) else []
        if not ids: sys.exit(f"No document ID for {f.name}")
        if ids:
            parsed = s.post(f"{base}/api/v1/datasets/{dataset}/chunks", json={"document_ids": ids}, timeout=180)
            checked(parsed)
        print("UPLOADED and queued for parsing", f.name)
        by_ts.setdefault(m.group("ts"), set()).add(f.name)
if __name__ == "__main__": main()
