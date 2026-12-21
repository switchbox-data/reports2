"""List and download Colorado PUC E-Filings documents (dora.state.co.us/pls/efi).

Standard library only. The site needs no login; a browser-like User-Agent is enough.

    fetch_copuc.py docket 26AL-0261E [--match RE] [--type RE] [--party RE] [--since YYYY-MM-DD] [--json]
    fetch_copuc.py filing G_835378 [--json]          # the documents in one filing
    fetch_copuc.py decision 33016 [--json]           # one decision's details and document id
    fetch_copuc.py docs 26AL-0261E [--match RE] ...  # docket rows expanded to documents (one request per filing)
    fetch_copuc.py fetch 1069041 1069044 -o DIR      # download documents by p_dms_document_id
"""

from __future__ import annotations

import argparse
import html
import json
import re
import signal
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = "https://www.dora.state.co.us/pls/efi/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def _get(url: str, retries: int = 3) -> tuple[bytes, dict[str, str]]:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(), {k.lower(): v for k, v in r.headers.items()}
        except Exception as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET failed after {retries} tries: {url}: {last}")


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def docket_rows(docket: str) -> dict:
    """The proceeding's header fields and its Grid View rows (one per document title)."""
    body, _ = _get(f"{BASE}EFI.Show_Docket?p_session_id=&p_docket_id={urllib.parse.quote(docket)}")
    page = body.decode("utf-8", errors="replace")
    meta = {}
    for label, key in (("Proceeding Name", "name"), ("Open Date", "open_date"), ("Status", "status")):
        m = re.search(rf"{label}:\s*</td>\s*<td[^>]*>(.*?)</td>", page, flags=re.S)
        meta[key] = _text(m.group(1)) if m else None
    start = page.find('id="gridTabArea"')
    end = page.find('id="treeTabArea"')
    grid = page[start : end if end > start else None]
    rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", grid, flags=re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)
        if len(tds) < 5 or not _text(tds[0]) or _text(tds[0]) == "Title":
            continue
        # A title links to a filing, a decision, or (transcripts) straight to a document.
        # Confidential rows have no link at all: keep them, so the listing shows what is withheld.
        m = re.search(r'href="\s*([^"]+)"', tds[0])
        href = m.group(1) if m else ""
        fil = re.search(r"p_fil=([A-Z]_\d+)", href)
        dec = re.search(r"p_dec=(\d+)", href)
        direct = re.search(r"p_dms_document_id=(\d+)", href)
        submitted = _text(tds[1])
        date = None
        m = re.search(r"(\d{2}/\d{2}/\d{4})", submitted)
        if m:
            date = datetime.strptime(m.group(1), "%m/%d/%Y").date().isoformat()
        rows.append(
            {
                "title": _text(tds[0]),
                "date": date,
                "submitted": submitted,
                "type": _text(tds[2]),
                "party": _text(tds[3]),
                "confidentiality": _text(tds[4]) if len(tds) > 4 else None,
                "filing": fil.group(1) if fil else None,
                "decision": dec.group(1) if dec else None,
                "doc_id": direct.group(1) if direct else None,
            }
        )
    if not rows and not meta.get("name"):
        # The site answers an unknown proceeding number with an empty page, not an error.
        print(f"warning: no proceeding found for {docket!r}; check the number", file=sys.stderr)
    return {"docket": docket, **meta, "rows": rows}


def filing_docs(filing: str) -> list[dict]:
    body, _ = _get(f"{BASE}EFI.Show_Filing?p_session_id=&p_fil={filing}")
    page = body.decode("utf-8", errors="replace")
    docs = []
    for tr in re.findall(r'<tr class="clsReportBody">(.*?)</tr>', page, flags=re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)
        m = re.search(r"p_dms_document_id=(\d+)", tr)
        if len(tds) < 5:
            continue
        docs.append(
            {
                "doc_id": m.group(1) if m else None,  # None: confidential, no public link
                "title": _text(tds[0]),
                "type": _text(tds[1]),
                "original_name": _text(tds[2]),
                "confidentiality": _text(tds[3]),
                "size": _text(tds[4]),
                "filing": filing,
            }
        )
    return docs


def decision(dec_id: str) -> dict:
    body, _ = _get(f"{BASE}EFI_Search_UI.Show_Decision?p_dec={dec_id}&p_session_id=")
    page = body.decode("utf-8", errors="replace")
    out: dict = {"decision": dec_id}
    for label, key in (
        ("Number", "number"),
        ("Title", "title"),
        (r"Mailed(?:&nbsp;|\s)Date", "mailed"),
        (r"Decision(?:&nbsp;|\s)Type", "type"),
        ("Description", "description"),
    ):
        m = re.search(rf"{label}:\s*</td>\s*<td[^>]*>(.*?)</td>", page, flags=re.S)
        out[key] = _text(m.group(1)) if m else None
    m = re.search(r"p_dms_document_id=(\d+)", page)
    out["doc_id"] = m.group(1) if m else None
    return out


def fetch(doc_id: str, out_dir: Path) -> dict:
    body, headers = _get(f"{BASE}efi.show_document?p_dms_document_id={doc_id}&p_session_id=")
    name = None
    cd = headers.get("content-disposition", "")
    m = re.search(r"filename\*=UTF-8''([^;]+)", cd)
    if m:
        name = urllib.parse.unquote(m.group(1))
    else:
        m = re.search(r'filename="([^"]+)"', cd)
        if m:
            name = m.group(1)
    name = re.sub(r"[^\w.\-]+", "_", name or "document").strip("_")
    path = out_dir / f"copuc_{doc_id}_{name}"
    out_dir.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    kind = "pdf" if body[:5] == b"%PDF-" else ("zip/xlsx" if body[:2] == b"PK" else "other")
    ok = not (path.suffix.lower() == ".pdf" and kind != "pdf") and len(body) > 500
    return {
        "doc_id": doc_id,
        "path": str(path),
        "bytes": len(body),
        "content_type": headers.get("content-type"),
        "looks_like": kind,
        "ok": ok,
    }


def _filter(rows: list[dict], args: argparse.Namespace) -> list[dict]:
    def keep(r: dict) -> bool:
        if args.match and not re.search(args.match, r["title"], re.I):
            return False
        if args.type and not re.search(args.type, r["type"], re.I):
            return False
        if args.party and not re.search(args.party, r["party"], re.I):
            return False
        if args.since and (r["date"] or "") < args.since:
            return False
        return not (args.until and (r["date"] or "9999") > args.until)

    return [r for r in rows if keep(r)]


def main() -> int:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # quiet exit when piped to head
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("docket", "docs"):
        s = sub.add_parser(name)
        s.add_argument("docket")
        s.add_argument("--match", help="regex on the title")
        s.add_argument("--type", help="regex on the document type")
        s.add_argument("--party", help="regex on the filing party")
        s.add_argument("--since", help="YYYY-MM-DD")
        s.add_argument("--until", help="YYYY-MM-DD")
        s.add_argument("--json", action="store_true")
    s = sub.add_parser("filing")
    s.add_argument("filing")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("decision")
    s.add_argument("decision")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("fetch")
    s.add_argument("doc_ids", nargs="+")
    s.add_argument("-o", "--output-dir", required=True)
    args = p.parse_args()

    if args.cmd == "docket":
        d = docket_rows(args.docket)
        rows = _filter(d["rows"], args)
        if args.json:
            print(json.dumps({**d, "rows": rows}, indent=1))
        else:
            print(f"# {d['docket']} | {d['name']} | opened {d['open_date']} | {d['status']} | {len(rows)} rows")
            for r in rows:
                ref = (
                    r["filing"]
                    or (f"decision:{r['decision']}" if r["decision"] else None)
                    or (f"doc:{r['doc_id']}" if r["doc_id"] else "no-public-file")
                )
                print(f"{r['date']}\t{ref}\t{r['type']}\t{r['party']}\t{r['title']}")
    elif args.cmd == "docs":
        d = docket_rows(args.docket)
        rows = _filter(d["rows"], args)
        wanted = {r["title"] for r in rows}
        out = []
        seen = set()
        for r in rows:
            if r["decision"] and r["decision"] not in seen:
                seen.add(r["decision"])
                dec = decision(r["decision"])
                out.append({**r, "doc_id": dec["doc_id"], "original_name": dec["number"], "size": None})
            elif r["doc_id"] and not r["filing"]:
                out.append({**r, "original_name": None, "size": None})
            elif r["filing"] and r["filing"] not in seen:
                seen.add(r["filing"])
                by_title = {x["title"]: x for x in rows if x["filing"] == r["filing"]}
                for doc in filing_docs(r["filing"]):
                    if doc["title"] in wanted or not (args.match or args.type):
                        base = by_title.get(doc["title"], r)
                        out.append({**base, **doc})
        if args.json:
            print(json.dumps(out, indent=1))
        else:
            for o in out:
                print(
                    f"{o['date']}\t{o['doc_id']}\t{o['type']}\t{o['party']}\t{o['title']}\t{o['original_name']}\t{o['size']}"
                )
    elif args.cmd == "filing":
        docs = filing_docs(args.filing)
        if args.json:
            print(json.dumps(docs, indent=1))
        else:
            for o in docs:
                print(f"{o['doc_id']}\t{o['type']}\t{o['title']}\t{o['original_name']}\t{o['size']}")
    elif args.cmd == "decision":
        d = decision(args.decision)
        print(
            json.dumps(d, indent=1)
            if args.json
            else "\t".join(str(d[k]) for k in ("number", "mailed", "type", "doc_id", "title"))
        )
    elif args.cmd == "fetch":
        bad = 0
        for doc_id in args.doc_ids:
            r = fetch(doc_id, Path(args.output_dir))
            bad += not r["ok"]
            print(json.dumps(r))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
