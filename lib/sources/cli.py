"""Command-line entry points for the bibliography and source-ingest tooling (run via the root Justfile).

Read-only (never write to Zotero or any public host):

    zotero-verify, sync-bib [--checks warn|strict] [--force] (also refreshes reports/documentcloud_links.json),
    check-citekeys,
    pending [--brief], status, dedupe, org, person, doctor (read-only checks), fetch, projects, key,
    check-card, find-doi, draft-cards, convert-frontmatter (dry run unless --apply),
    backfill-links (dry run unless --apply), backfill-catalog (dry run unless --apply),
    rehost-pdfs (dry run unless --apply), relabel-provenance (dry run unless --apply), set-original (dry run unless --apply),
    page-skeleton, check-pages, cite (also prints the page link for a DocumentCloud source)

Writing (after the person approves the details card):

    highlight PATH_MD|CITEKEY (--lines PAGE:L1-L2 | --quote TEXT) [--title T] [--dry-run]
        (creates a public DocumentCloud note on the cited passage unless one is already there)
    ingest CARD... [--zotero-item KEY] [--extract] [--no-publish]
    republish-404 (pushes pub's 404.html after a change to its template in shortlinks.py)

``ingest`` prints one JSON object per document, so an agent formats the report instead of reconstructing links.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

from lib.sources import bib, checks, citations, env, extra, frontmatter, highlight, page_links, pagelines, zotero

REPO_ROOT = env.REPO_ROOT
DEFAULT_REFERENCES = env.REFERENCES_YAML
REPORTS_DIR = env.REPORTS_DIR


def _bibliography_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    refs = yaml.load(path.read_text(encoding="utf-8"), Loader=bib._Loader).get("references") or []
    return {r["id"] for r in refs}


def _cited_keys(reports_dir: Path) -> dict[str, list[citations.Citation]]:
    cited: dict[str, list[citations.Citation]] = {}
    for path in citations.report_sources(reports_dir):
        for c in citations.find_citations(path.read_text(encoding="utf-8", errors="ignore"), path):
            cited.setdefault(c.key, []).append(c)
    return cited


def cmd_zotero_verify(_: argparse.Namespace) -> int:
    """Read-only checks of the API key, the Reports and Memos trees and the data shapes code relies on."""
    z = zotero.client()
    access = z.key_info().get("access", {})
    group_access = access.get("groups", {})
    print("Key access (groups):", group_access or "none")
    cols = zotero.collections()
    tree = zotero.bibliography_tree(cols)
    top = sorted(c["data"]["name"] for c in cols if not c["data"]["parentCollection"])
    print(f"Library version {zotero.library_version()}; {len(cols)} collections; top level: {', '.join(top)}")
    items = zotero.items_in_collections(tree)
    bibl = zotero.bibliographic(items)
    print(
        "Reports and Memos (recursive): {len(tree)} collections, {len(items)} top-level items, {len(bibl)} bibliographic"
    )
    print("  item types:", dict(Counter(i["data"]["itemType"] for i in bibl).most_common()))
    shapes = Counter("name" if "name" in c else "firstName/lastName" for i in bibl for c in i["data"]["creators"])
    print("  creator shapes:", dict(shapes))
    pinned = [i for i in bibl if bib.pinned_key(i["data"])]
    native = [i for i in bibl if i["data"].get("citationKey")]
    shorts = [i for i in bibl if extra.get(i["data"].get("extra"), extra.SHORTAUTHOR)]
    print(f"  keys: {len(pinned)} pinned in Extra, {len(native)} in Zotero's native citationKey field")
    print(f"  tex.shortauthor in Extra: {len(shorts)}")
    mismatched = [i for i in pinned if i["data"].get("citationKey") not in (None, "", bib.pinned_key(i["data"]))]
    for i in mismatched:
        print(f"  Extra pin {bib.pinned_key(i['data'])!r} != native {i['data']['citationKey']!r} ({i['key']})")
    if sample := next(iter(shorts), None):
        csl = sample["csljson"]
        print(f"  CSL-JSON keeps Extra in note: {'note' in csl}; has citation-key: {'citation-key' in csl}")
    result = bib.build_references(items)
    for key, dates in result.literal_dates.items():
        print(f"  invalid date: {key} {dates}")
    return 0


def cmd_sync_bib(args: argparse.Namespace) -> int:
    """Regenerate references.yaml from Zotero, and the DocumentCloud snapshot beside it from pub."""
    path = Path(args.path_output)
    print(page_links.refresh_snapshot(path.parent / page_links.SNAPSHOT.name))
    version = zotero.library_version()
    if not args.force and bib.header_version(path) == version:
        print(f"{path} is up to date with library version {version}.")
        return 0
    items = zotero.items_in_collections(zotero.bibliography_tree())
    result = bib.build_references(items)
    data_by_key = {bib.pinned_key(i["data"]): i["data"] for i in zotero.bibliographic(items)}
    findings = checks.run_checks(
        [(r["id"], data_by_key[r["id"]]) for r in result.records],
        unpinned=result.unpinned,
        literal_dates=result.literal_dates,
    )
    print(checks.summarize(findings) if args.verbose else "\n".join(checks.summarize(findings).splitlines()[:40]))
    print(f"\n{len(result.records)} entries; {len(result.unpinned)} items not yet processed (no pinned key).")
    errors = [f for f in findings if f.level == "error"]
    if args.checks == "strict" and errors:
        print(f"strict: {len(errors)} errors; not writing {path}. Fix the items in Zotero and rerun.")
        return 1
    new_ids = {r["id"] for r in result.records}
    cited = {**_cited_keys(REPORTS_DIR), **(_cited_keys(env.MEMOS_DIR) if env.MEMOS_DIR.is_dir() else {})}
    dropped = sorted(k for k in cited if k in _bibliography_ids(path) and k not in new_ids)
    if dropped and not args.force:
        print(f"Not writing {path}: {len(dropped)} cited keys would disappear: {', '.join(dropped[:10])}")
        print("Pin their keys in Zotero (or pass --force).")
        return 1
    bib.write_references_yaml(result, path, version, REPO_ROOT)
    print(f"Wrote {path} (library version {version}).")
    return 0


def cmd_check_citekeys(args: argparse.Namespace) -> int:
    """Every key cited in reports/**/*.qmd and *.md must exist in references.yaml."""
    ids = _bibliography_ids(Path(args.path_references))
    cited = _cited_keys(Path(args.path_reports).resolve())
    missing = {k: v for k, v in sorted(cited.items()) if k not in ids}
    for key, uses in missing.items():
        where = ", ".join(f"{c.path.relative_to(REPO_ROOT)}:{c.line}" for c in uses[:3])
        print(f"missing: @{key}  ({where}{', ...' if len(uses) > 3 else ''})")
    print(f"{len(cited)} cited keys, {len(cited) - len(missing)} resolve, {len(missing)} missing.")
    return 1 if missing else 0


# --- source ingest ------------------------------------------------------------------------------


def _out(text: str = "") -> None:
    print(text)


def _find_source(card, args: argparse.Namespace, provenance) -> Path | None:
    """The original file for a card: ``--path-source``, the provenance CSV, or ``--path-source-dir/<source_file>``."""
    from lib.sources import migrate

    if args.path_source and len(args.path_cards) == 1:
        return Path(args.path_source)
    if provenance is not None and card.extract_path:
        row = migrate.source_for_extract(provenance, card.extract_path)
        if row and Path(row["src"]).exists():
            return Path(row["src"])
    if args.path_source_dir and card.source_file:
        hits = sorted(Path(args.path_source_dir).rglob(card.source_file))
        if hits:
            return hits[0]
    return None


def cmd_ingest(args: argparse.Namespace) -> int:
    """Ingest approved cards: Zotero item and files, public copies, short links, front matter, indexes."""
    from lib.sources import ingest, metadata, migrate

    provenance = migrate.read_provenance(Path(args.path_provenance_csv)) if args.path_provenance_csv else None
    if args.zotero_item and len(args.path_cards) != 1:
        print("--zotero-item applies to exactly one card.", file=sys.stderr)
        return 2
    entries = []
    for path in args.path_cards:
        try:
            card = metadata.load(Path(path))
        except Exception as e:
            print(f"{path}: {e}", file=sys.stderr)
            return 2
        extract = None
        if args.extract:
            if not card.extract_path or not (REPO_ROOT / card.extract_path).exists():
                print(
                    f"{path}: --extract needs an existing extract at extract_path ({card.extract_path})",
                    file=sys.stderr,
                )
                return 2
            extract = REPO_ROOT / card.extract_path
        entries.append((card, _find_source(card, args, provenance), args.zotero_item, extract))
    reports = ingest.ingest_batch(entries, force=args.force, publish=not args.no_publish)
    for report in reports:
        _out(json.dumps(report.to_dict()))
        marks = {"done": "+", "already": "=", "skipped": "-", "pending": "~", "failed": "!"}
        for step in report.steps:
            print(
                f"  {marks.get(step.status, '?')} {report.citekey}: {step.name} {step.status} {step.detail}",
                file=sys.stderr,
            )
        if not report.ok:
            print(f"  rerun: just sources-ingest {path_for(args, report.citekey)}", file=sys.stderr)
    return 0 if all(r.ok for r in reports) else 1


def path_for(args: argparse.Namespace, citekey: str) -> str:
    return next((p for p in args.path_cards if Path(p).stem == citekey), " ".join(args.path_cards))


def cmd_check_card(args: argparse.Namespace) -> int:
    """Validate a drafted card against the conventions and the library (no writes)."""
    from lib.sources import metadata

    try:
        card = metadata.load(Path(args.path_card))
    except Exception as e:
        print(f"invalid card: {e}")
        return 1
    taken = zotero.pinned_keys()
    if args.zotero_item and taken.get(card.citekey) == args.zotero_item:
        taken.pop(card.citekey)  # the item being adopted may already carry the key
    problems = card.problems(set(taken))
    for p in problems:
        print(f"- {p}")
    print("card is valid" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_key(args: argparse.Namespace) -> int:
    """The citation key the rule gives a draft card (``citekey`` may be empty or missing in the YAML)."""
    from lib.sources import citekeys, metadata

    raw = yaml.safe_load(Path(args.path_card).read_text(encoding="utf-8"))
    card = metadata.SourceMetadata.model_validate({**raw, "citekey": raw.get("citekey") or "placeholder"})
    print(citekeys.propose_key(card.zotero_data(), set(zotero.pinned_keys())))
    return 0


def cmd_fetch(args: argparse.Namespace) -> int:
    """Download a source's original file from Zotero next to its extract; print the path."""

    item_key = zotero.pinned_keys().get(args.citekey)
    if item_key is None:
        print(f"No Zotero item has the pinned key {args.citekey}.", file=sys.stderr)
        return 1
    extract = frontmatter.find_by_citekey(args.citekey)
    if args.path_output_dir:
        out_dir = Path(args.path_output_dir)
    elif extract:
        out_dir = extract.parent
    else:
        out_dir = env.cache_dir() / "fetched" / args.citekey
    wanted = frontmatter.read(extract).get("md5") if extract else None
    if wanted:
        for existing in out_dir.glob("*"):
            if existing.is_file() and existing.suffix != ".md" and zotero.file_md5(existing) == wanted:
                print(existing.resolve())
                return 0
    path = zotero.download_attachment(item_key, out_dir)
    if not args.path_output_dir and extract and not _git_ignored(path):
        cache = env.cache_dir() / "fetched" / args.citekey
        cache.mkdir(parents=True, exist_ok=True)
        path = path.replace(cache / path.name)
    print(path.resolve())
    return 0


def cmd_pull_download(args: argparse.Namespace) -> int:
    """Move a file Claude in Chrome downloaded into Drive's sources_inbox to a local folder; print the path."""
    from lib.sources import browser_inbox

    try:
        path = browser_inbox.pull(args.name, args.path_dest_dir, timeout=args.timeout, keep=args.keep)
    except browser_inbox.NotArrived as err:
        print(err, file=sys.stderr)
        return 2
    print(path.resolve())
    return 0


def cmd_viewer_route(args: argparse.Namespace) -> int:
    """Send Positron Viewer traffic from the laptop or through this server (see lib/sources/viewer_fetch.py)."""
    from lib.sources import viewer_fetch

    try:
        print(viewer_fetch.set_route(args.route))
    except (viewer_fetch.NotRemote, ValueError) as err:
        print(err, file=sys.stderr)
        return 2
    return 0


def cmd_viewer_receive(args: argparse.Namespace) -> int:
    """Receive files the Positron Viewer posts to localhost; print one JSON line per file."""
    from lib.sources import viewer_fetch

    viewer_fetch.serve(Path(args.path_dest_dir), port=args.port, idle_timeout=args.idle_timeout)
    return 0


def _git_ignored(path: Path) -> bool:
    """Whether git ignores ``path``; a fetched original must never become committable by accident."""
    import subprocess

    done = subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=path.parent, capture_output=True)
    return done.returncode == 0


def cmd_pending(args: argparse.Namespace) -> int:
    """Zotero items waiting for ingest. ``--brief`` is the session-start hook's one-liner and never fails."""
    try:
        items = zotero.pending_items()
    except Exception as e:
        if args.brief or args.hook:
            return 0  # missing credentials or no network: say nothing
        print(f"Could not read Zotero: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    if args.brief or args.hook:
        if items:
            shown = "; ".join(f"{i.author[:40]} {i.year}".strip() for i in items[:4])
            more = f" (+{len(items) - 4} more)" if len(items) > 4 else ""
            line = f"{len(items)} source(s) in Zotero waiting for ingest: {shown}{more}"
            if args.hook:
                note = f"{line}. Open your first reply with a one-line list of these and offer to process them with the ingest-source skill."
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": note}}))
            else:
                print(line)
        return 0
    if not items:
        print("Nothing is waiting for ingest.")
        return 0
    for i in items:
        print(f"{i.key}  {i.label():45.45}  {i.reason:20}  {i.title[:70]}")
    return 0


def cmd_dedupe(args: argparse.Namespace) -> int:
    """Where a file, URL, DOI or title already appears in the repo or the library."""
    from lib.sources import dedupe

    if not any((args.path_file, args.url, args.doi, args.title)):
        print("Give --path-file, --url, --doi or --title.", file=sys.stderr)
        return 2
    prov = Path(args.path_provenance_csv) if args.path_provenance_csv else None
    matches = dedupe.check(
        Path(args.path_file) if args.path_file else None,
        args.url,
        args.doi,
        args.title,
        provenance_csv=prov,
        use_zotero=not args.no_zotero,
    )
    print(dedupe.summarize(matches))
    return 0


def cmd_org(args: argparse.Namespace) -> int:
    """Existing spellings and short forms of an organization."""
    from lib.sources import organizations

    items = None if args.no_zotero else zotero.bib_items()
    print(organizations.describe(organizations.find_organization(args.name, items=items)))
    return 0


def cmd_person(args: argparse.Namespace) -> int:
    """Existing spellings of a person."""
    from lib.sources import people

    items = None if args.no_zotero else zotero.bib_items()
    print(people.describe(args.name, people.find_person(args.name, items=items)))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Per-step checklist for each citation key, or for every row of a provenance CSV."""
    from lib.sources import frontmatter, migrate, status

    keys = list(args.citekeys)
    if args.path_provenance_csv:
        for row in migrate.read_provenance(Path(args.path_provenance_csv)).iter_rows(named=True):
            md = REPO_ROOT / row["md_path"]
            stub = md.with_suffix(".md") if md.suffix != ".md" else md
            key = frontmatter.read(stub).get("citekey") if stub.exists() else None
            if key:
                keys.append(str(key))
            else:
                print(f"[FAIL] row {row['n']}: no citekey in front matter of {stub.name}")
                keys.append("")
    bad = 0
    for key in [k for k in keys if k] or []:
        checks_ = status.source_status(key)
        print(f"== {key}")
        for c in checks_:
            print("  " + c.line().replace("\n", "\n  "))
        bad += not status.all_green(checks_)
    return 1 if bad or "" in keys else 0


def cmd_doctor(_: argparse.Namespace) -> int:
    from lib.sources import doctor

    results = doctor.run_all()
    for r in results:
        print(r.line())
    failed = [r for r in results if r.level == doctor.FAIL]
    print(
        f"\n{len(results) - len(failed)} of {len(results)} checks passed"
        + (f"; {len(failed)} failed" if failed else "")
    )
    return 1 if failed else 0


def cmd_resolve_index(_: argparse.Namespace) -> int:
    """Resolve a merge conflict in context/README.md by merging its table rows from both sides."""
    import subprocess

    from lib.sources import indexes

    rel = indexes.GLOBAL_README.relative_to(REPO_ROOT).as_posix()

    def stage(n: int) -> str:
        out = subprocess.run(["git", "show", f":{n}:{rel}"], cwd=REPO_ROOT, capture_output=True, text=True)
        if out.returncode != 0:
            raise SystemExit(f"{rel} has no stage {n}: run this only while git reports a conflict in it")
        return out.stdout

    merged, warnings = indexes.resolve_conflict(stage(1), stage(2), stage(3))
    indexes.GLOBAL_README.write_text(merged, encoding="utf-8")
    for w in warnings:
        print(f"warning: {w}")
    print(f"resolved {rel}; check it, then: git add {rel}")
    return 1 if warnings else 0


def cmd_projects(_: argparse.Namespace) -> int:
    """Projects (report folders or memos, Zotero subcollections and source folders), and where each exists."""
    from lib.sources import projects

    try:
        names = list(zotero.project_collections())
    except Exception:
        names = None
    for p in projects.list_projects(zotero_projects=names):
        where = ", ".join(
            label
            for label, present in (
                ("memo" if p.memo else "report", p.report_folder),
                ("zotero", p.zotero_collection),
                ("sources", p.source_folder),
            )
            if present
        )
        print(f"{p.name}\t{where}{'\t(planned)' if p.planned else ''}")
    return 0


def cmd_find_doi(args: argparse.Namespace) -> int:
    from lib.sources import doi

    result = doi.find_doi(
        args.title, Path(args.path_file) if args.path_file else None, args.url, args.zotero_doi, args.author
    )
    if result is None:
        print("no DOI found")
        return 1
    print(f"{result.doi}\t{result.source}\t{'verified at Crossref' if result.verified else 'NOT verified'}")
    return 0


def cmd_draft_cards(args: argparse.Namespace) -> int:
    """Pre-fill draft cards from the staging provenance CSV (creators, key and index row are left to fill in)."""
    from lib.sources import migrate

    paths = migrate.draft_cards(migrate.read_provenance(Path(args.path_provenance_csv)), Path(args.path_output_dir))
    print(f"Wrote {len(paths)} draft cards to {args.path_output_dir}")
    return 0


def cmd_convert_frontmatter(args: argparse.Namespace) -> int:
    """Legacy front matter to the flat schema; MANIFEST.csv folders too. Dry run unless ``--apply``."""
    from lib.sources import migrate

    root = Path(args.path_root) if args.path_root else None
    changes = migrate.convert_frontmatter(root, dry_run=not args.apply)
    for folder in migrate.manifest_folders(root):
        changes += migrate.convert_manifest_folder(folder, dry_run=not args.apply)
    for c in changes:
        print(f"{c.path.relative_to(REPO_ROOT) if c.path.is_relative_to(REPO_ROOT) else c.path}: {c.detail}")
    print(f"{len(changes)} file(s) {'changed' if args.apply else 'would change (pass --apply)'}")
    return 0


def cmd_backfill_links(args: argparse.Namespace) -> int:
    """doi.org urls for DOI items and short links for DocumentCloud items. Dry run unless ``--apply``."""
    from lib.sources import backfill

    plan, failures = backfill.run(apply=args.apply)
    print(backfill.report(plan, apply=args.apply))
    if not args.apply:
        print("\nDry run: nothing was written (pass --apply).")
    for f in failures:
        print(f"FAILED: {f}")
    return 1 if failures else 0


def cmd_rehost_pdfs(args: argparse.Namespace) -> int:
    """Move PDFs hosted on Drive to DocumentCloud. Dry run unless ``--apply``."""
    from lib.sources import rehost

    selection, results = rehost.run(
        apply=args.apply,
        limit=args.limit,
        batch_size=args.batch_size,
        pause_seconds=args.sleep,
        citekeys=args.citekey,
    )
    print(rehost.report(selection, show_all=not args.apply))
    if not args.apply:
        print("\nDry run: nothing was written (pass --apply; --limit N moves only the first N).")
        return 0
    failed = [r for r in results if not r.ok]
    print(f"\n{len(results) - len(failed)} moved, {len(failed)} failed (log: {rehost.log_path()})")
    for r in failed:
        print(f"FAILED: {r.citekey}: {r.error}")
    return 1 if failed else 0


def cmd_relabel_provenance(args: argparse.Namespace) -> int:
    """Rename old provenance link titles and rewrite old DocumentCloud descriptions. Dry run unless ``--apply``."""
    from lib.sources import relabel

    plan = relabel.build_plan(citekeys=args.citekey)
    print(relabel.report(plan, limit=args.limit))
    if not args.apply:
        print("\nDry run: nothing was written (pass --apply; --limit N writes only the first N citation keys).")
        return 0
    failures = relabel.apply(plan, limit=args.limit)
    print(f"\nDone (log: {relabel.log_path()}); {len(failures)} failed.")
    for f in failures:
        print(f"FAILED: {f}")
    return 1 if failures else 0


def cmd_set_original(args: argparse.Namespace) -> int:
    """Record an original URL found after ingest. Dry run unless ``--apply``."""
    from lib.sources import set_original

    pairs: list[tuple[str, str]] = []
    if args.from_json:
        pairs += [(row["citekey"], row["url"]) for row in json.loads(Path(args.from_json).read_text(encoding="utf-8"))]
    if args.citekey or args.url:
        if not (args.citekey and args.url):
            print("Give both a citation key and a URL, or --from-json FILE.")
            return 2
        pairs.append((args.citekey, args.url))
    if not pairs:
        print("Give a citation key and a URL, or --from-json FILE.")
        return 2
    outcomes = [set_original.set_original(k, u, apply=args.apply) for k, u in pairs]
    print(set_original.report(outcomes, args.apply))
    if not args.apply:
        print("\nDry run: nothing was written (pass --apply).")
    return 1 if any(not o.ok for o in outcomes) else 0


def cmd_backfill_catalog(args: argparse.Namespace) -> int:
    """Context / Contents / Why here in Zotero ``abstract``. Dry run unless ``--apply``."""
    from lib.sources import backfill_catalog

    plan, failures = backfill_catalog.run(apply=args.apply)
    print(backfill_catalog.report(plan, apply=args.apply))
    if not args.apply:
        print("\nDry run: nothing was written (pass --apply).")
    for f in failures:
        print(f"FAILED: {f}")
    return 1 if failures else 0


def _extract_pdf(path_md: Path, path_pdf: str | None) -> Path | None:
    """The original PDF for an extract: as given, else the front matter's ``source_file`` beside the extract."""
    from lib.sources import frontmatter

    if path_pdf:
        return Path(path_pdf)
    name = frontmatter.read(path_md).get("source_file")
    beside = path_md.parent / str(name) if name else None
    return beside if beside and beside.is_file() else None


def cmd_page_skeleton(args: argparse.Namespace) -> int:
    """The PDF's text with page markers and margin line numbers, as a scaffold for the extractor."""
    from lib.sources import pagelines

    pages = pagelines.read_pdf(Path(args.path_pdf))
    text = pagelines.skeleton(pages)
    if args.path_output:
        Path(args.path_output).write_text(text, encoding="utf-8")
        scheme = "page_line" if pagelines.has_line_numbers(pages) else "page"
        unlabeled = [p.index for p in pages if not p.printed_label]
        print(f"Wrote {args.path_output}: {len(pages)} pages, citation_scheme: {scheme}")
        if unlabeled:
            print(f"No printed page number found on PDF page(s) {pagelines.page_ranges(unlabeled)}; check them.")
    else:
        sys.stdout.write(text)
    return 0


def cmd_check_pages(args: argparse.Namespace) -> int:
    """Compare an extract's page markers and line numbers with its PDF."""
    path_md = Path(args.path_md)
    path_pdf = _extract_pdf(path_md, args.path_pdf)
    if path_pdf is None:
        key = frontmatter.read(path_md).get("citekey", "<citekey>")
        print(f"No PDF found beside the extract; run `just fetch-source {key}` or pass --path-pdf.", file=sys.stderr)
        return 1
    errors, warnings = pagelines.check(path_md.read_text(encoding="utf-8"), pagelines.read_pdf(path_pdf))
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    if not errors and not warnings:
        print("page and line markers match the PDF")
    return 1 if errors else 0


def cmd_cite(args: argparse.Namespace) -> int:
    """Where a quote sits in an extract, by PDF page, printed page and line (or footnote)."""
    path_md = Path(args.path_md)
    text = path_md.read_text(encoding="utf-8")
    if not pagelines.parse_extract(text).markers:
        key = frontmatter.parse(text).get("citekey", "<citekey>")
        print(
            "This extract has no page markers, so it cannot give a page or line. Repair it first: "
            f"`just fetch-source {key}`, then follow 'Adding markers to an older extract' in "
            "the extract-pdf skill (.claude/skills/extract-pdf/SKILL.md), then cite again.",
            file=sys.stderr,
        )
        return 2
    hits = pagelines.cite(text, args.quote)
    if not hits:
        print("quote not found in the extract", file=sys.stderr)
        return 1
    key = frontmatter.read(path_md).get("citekey", "")
    snapshot = highlight.load_snapshot() if highlight.page_links.SNAPSHOT.exists() else {}
    for h in hits:
        print(f"{key}\t{h}" if key else str(h))
        if link := highlight.cite_page_link(text, h, key, snapshot):
            print(f"  page link: {link}")
    return 0


def cmd_highlight(args: argparse.Namespace) -> int:
    """Box the cited passage on DocumentCloud and print the pinpoint linked to that note."""
    from lib.sources import documentcloud

    path_md = None
    key = ""
    try:
        path_md = highlight.find_extract(args.path_md)
        text = path_md.read_text(encoding="utf-8")
        key = str(frontmatter.parse(text).get("citekey") or "")
        if not key:
            raise highlight.Refused("the extract has no citekey in its front matter")
        if not pagelines.parse_extract(text).markers:
            raise highlight.Refused("the extract has no page markers; repair it first (extract-pdf skill)")
        entry = highlight.snapshot_entry(key)
        if entry is None:
            raise highlight.Refused(f"{key} is not on DocumentCloud, so there is nothing to highlight")
        # A range across a page break is one target per page: every page gets a note, the link goes to the first.
        targets = (
            highlight.resolve_line_targets(text, key, args.lines, args.pdf_page)
            if args.lines
            else [highlight.resolve_quote(text, key, args.quote)]
        )
        doc = documentcloud.client().documents.get(entry[1])
        results = [
            highlight.highlight(doc, t, title=args.title if i == 0 else None, dry_run=args.dry_run)
            for i, t in enumerate(targets)
        ]
    except highlight.Refused as e:
        print(f"Not highlighted: {e.reason}", file=sys.stderr)
        if e.page and key and highlight.snapshot_entry(key):
            print(f"Page link instead: {highlight.plain_page_link(key, e.page, f'PDF p. {e.page}')}", file=sys.stderr)
        return 1
    for result in results:
        box = json.dumps(result.box.as_kwargs())
        detail = f"PDF p. {result.target.pdf_page}, {result.words} words on the page" + (
            f", {result.match:.0%} of the quote matched" if result.match else ""
        )
        if args.dry_run:
            verb = "reuse note " + str(result.note_id) if result.note_id else "create a note"
            print(f"dry run: would {verb} at {box} ({detail})")
        else:
            verb = "created" if result.created else "reused"
            print(f"{verb} note {result.note_id} at {box} ({detail})", file=sys.stderr)
    first = results[0]
    print(highlight.markdown_link(first.target.label, highlight.note_link(key, first.target.pdf_page, first.note_id)))
    return 0


def cmd_republish_404(args: argparse.Namespace) -> int:
    """Regenerate pub's 404.html from the template in shortlinks.py, then commit and push it."""
    from lib.sources import shortlinks

    batch = shortlinks.Batch(message="Regenerate 404.html from the template in reports2")
    print("Pushed the new 404.html to pub." if batch.publish() else "404.html is already up to date.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lib.sources.cli", description=(__doc__ or "").split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("zotero-verify", help="read-only Zotero API checks").set_defaults(func=cmd_zotero_verify)
    p = sub.add_parser("sync-bib", help="regenerate reports/references.yaml from Zotero")
    p.add_argument("--path-output", default=str(DEFAULT_REFERENCES))
    p.add_argument("--checks", choices=("warn", "strict"), default="warn")
    p.add_argument("--force", action="store_true", help="regenerate even if up to date; allow dropping cited keys")
    p.add_argument("--verbose", action="store_true", help="print every finding")
    p.set_defaults(func=cmd_sync_bib)
    sub.add_parser("republish-404", help="push pub's 404.html after a template change").set_defaults(
        func=cmd_republish_404
    )
    p = sub.add_parser("check-citekeys", help="confirm every cited key exists in references.yaml")
    p.add_argument("--path-references", default=str(DEFAULT_REFERENCES))
    p.add_argument("--path-reports", default=str(REPORTS_DIR))
    p.set_defaults(func=cmd_check_citekeys)

    p = sub.add_parser("ingest", help="ingest approved card(s) into Zotero, public hosts, short links and the repo")
    p.add_argument("path_cards", nargs="+", metavar="PATH_CARD")
    p.add_argument(
        "--path-source",
        help="the original file (only with a single card); for a web page the site blocks, its text read in a browser (.md, .txt or .html)",
    )
    p.add_argument("--path-source-dir", help="folder searched recursively for each card's source_file")
    p.add_argument(
        "--path-provenance-csv", help="staging PROVENANCE_FOR_ZOTERO.csv: finds each card's original by extract path"
    )
    p.add_argument(
        "--zotero-item", help="adopt this existing Zotero item (e.g. one added to the Inbox) instead of creating one"
    )
    p.add_argument("--extract", action="store_true", help="reuse the existing extract at the card's extract_path")
    p.add_argument("--force", action="store_true", help="create the item even if possible duplicates exist")
    p.add_argument(
        "--no-publish", action="store_true", help="queue short links locally; do not push to pub or tag processed"
    )
    p.set_defaults(func=cmd_ingest)
    p = sub.add_parser("check-card", help="validate a drafted card (no writes)")
    p.add_argument("path_card", metavar="PATH_CARD")
    p.add_argument("--zotero-item")
    p.set_defaults(func=cmd_check_card)
    p = sub.add_parser("key", help="the citation key the rule gives a draft card")
    p.add_argument("path_card", metavar="PATH_CARD")
    p.set_defaults(func=cmd_key)
    p = sub.add_parser("fetch", help="download a source's original file from Zotero; prints the path")
    p.add_argument("citekey")
    p.add_argument("--path-output-dir")
    p.set_defaults(func=cmd_fetch)
    p = sub.add_parser("pull-download", help="move a browser download from Drive's sources_inbox to a local folder")
    p.add_argument("name", help="the file name Chrome saved it under")
    p.add_argument("path_dest_dir", metavar="PATH_DEST_DIR", help="local folder, e.g. the discover-sources inbox")
    p.add_argument("--timeout", type=float, default=180, help="seconds to wait for Drive to sync (default 180)")
    p.add_argument("--keep", action="store_true", help="leave the file in sources_inbox")
    p.set_defaults(func=cmd_pull_download)
    p = sub.add_parser("viewer-route", help="Positron Viewer traffic from the laptop, through this server, or default")
    p.add_argument("route", choices=["laptop", "server", "default"])
    p.set_defaults(func=cmd_viewer_route)
    p = sub.add_parser("viewer-receive", help="receive files the Positron Viewer posts to localhost")
    p.add_argument("path_dest_dir", metavar="PATH_DEST_DIR", help="local folder, e.g. the discover-sources inbox")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--idle-timeout", type=float, default=900, help="stop after this many seconds with no file")
    p.set_defaults(func=cmd_viewer_receive)
    p = sub.add_parser("pending", help="Zotero items waiting for ingest")
    p.add_argument(
        "--brief", action="store_true", help="one line, silent when nothing is waiting or Zotero is unreachable"
    )
    p.add_argument(
        "--hook",
        action="store_true",
        help="Claude Code SessionStart hook output: JSON with additionalContext, silent when empty",
    )
    p.set_defaults(func=cmd_pending)
    p = sub.add_parser("dedupe", help="is this file, URL, DOI or title already in the repo or library?")
    p.add_argument("--path-file")
    p.add_argument("--url")
    p.add_argument("--doi")
    p.add_argument("--title")
    p.add_argument("--path-provenance-csv")
    p.add_argument("--no-zotero", action="store_true", help="search the repo only")
    p.set_defaults(func=cmd_dedupe)
    p = sub.add_parser("org", help="existing spellings and short forms of an organization")
    p.add_argument("name")
    p.add_argument(
        "--no-zotero",
        action="store_true",
        help="skip the Zotero library (references.yaml and the conventions doc only)",
    )
    p.set_defaults(func=cmd_org)
    p = sub.add_parser("person", help="existing spellings of a person")
    p.add_argument("name", help='"Family, Given" or "Given Family"')
    p.add_argument("--no-zotero", action="store_true", help="search references.yaml only")
    p.set_defaults(func=cmd_person)
    p = sub.add_parser("status", help="step checklist per citation key")
    p.add_argument("citekeys", nargs="*")
    p.add_argument("--path-provenance-csv", help="check the extract of every row")
    p.set_defaults(func=cmd_status)
    sub.add_parser("doctor", help="check credentials, access and tools").set_defaults(func=cmd_doctor)
    sub.add_parser("projects", help="list projects").set_defaults(func=cmd_projects)
    sub.add_parser("resolve-index", help="resolve a merge conflict in context/README.md row by row").set_defaults(
        func=cmd_resolve_index
    )
    p = sub.add_parser("find-doi", help="find and verify a document's DOI")
    p.add_argument("--title")
    p.add_argument("--path-file")
    p.add_argument("--url")
    p.add_argument("--zotero-doi")
    p.add_argument("--author")
    p.set_defaults(func=cmd_find_doi)
    p = sub.add_parser("draft-cards", help="pre-fill draft cards from the staging provenance CSV")
    p.add_argument("--path-provenance-csv", required=True)
    p.add_argument("--path-output-dir", required=True)
    p.set_defaults(func=cmd_draft_cards)
    p = sub.add_parser("convert-frontmatter", help="legacy extract front matter to the flat schema")
    p.add_argument("--path-root")
    p.add_argument("--apply", action="store_true")
    p.set_defaults(func=cmd_convert_frontmatter)
    p = sub.add_parser("backfill-links", help="doi.org urls and pub.switch.box short links for old items")
    p.add_argument("--apply", action="store_true", help="write to Zotero and pub (default: dry run)")
    p.set_defaults(func=cmd_backfill_links)
    p = sub.add_parser("backfill-catalog", help="library catalog text in Zotero abstract for Reports items")
    p.add_argument("--apply", action="store_true", help="write to Zotero (default: dry run)")
    p.set_defaults(func=cmd_backfill_catalog)
    p = sub.add_parser("rehost-pdfs", help="move PDFs hosted on Drive to DocumentCloud and repoint their short links")
    p.add_argument("--apply", action="store_true", help="upload and repoint (default: dry run)")
    p.add_argument("--limit", type=int, help="move at most this many documents")
    p.add_argument("--batch-size", type=int, default=25, help="documents per batch and per short-link push")
    p.add_argument("--sleep", type=float, default=5.0, help="seconds to pause between uploads")
    p.add_argument("--citekey", action="append", help="only this citation key (repeatable)")
    p.set_defaults(func=cmd_rehost_pdfs)
    p = sub.add_parser(
        "relabel-provenance", help="reword old 'Original source' / 'Wayback Machine capture' labels and descriptions"
    )
    p.add_argument("--apply", action="store_true", help="write to Zotero and DocumentCloud (default: dry run)")
    p.add_argument("--limit", type=int, help="write at most this many citation keys")
    p.add_argument("--citekey", action="append", help="only this citation key (repeatable)")
    p.set_defaults(func=cmd_relabel_provenance)
    p = sub.add_parser("set-original", help="record an original URL found after ingest (link, Wayback, DocumentCloud)")
    p.add_argument("citekey", nargs="?")
    p.add_argument("url", nargs="?")
    p.add_argument("--from-json", help='a JSON list of {"citekey": ..., "url": ...} objects')
    p.add_argument("--apply", action="store_true", help="write to Zotero, Wayback and DocumentCloud (default: dry run)")
    p.set_defaults(func=cmd_set_original)
    p = sub.add_parser("page-skeleton", help="a PDF's text with page markers and line numbers, to extract into")
    p.add_argument("path_pdf", metavar="PATH_PDF")
    p.add_argument("--path-output", help="write here instead of stdout")
    p.set_defaults(func=cmd_page_skeleton)
    p = sub.add_parser("check-pages", help="compare an extract's page and line markers with its PDF")
    p.add_argument("path_md", metavar="PATH_MD")
    p.add_argument("--path-pdf", help="the original PDF (default: the front matter's source_file beside the extract)")
    p.set_defaults(func=cmd_check_pages)
    p = sub.add_parser("highlight", help="highlight a cited passage on DocumentCloud and print the link")
    p.add_argument("path_md", metavar="PATH_MD_OR_CITEKEY")
    what = p.add_mutually_exclusive_group(required=True)
    what.add_argument(
        "--lines",
        help="printed page and lines, as sources-cite prints them: 12:12-15, or across pages 12:12-13:4"
        " (a note on every page, the link to the first)",
    )
    p.add_argument(
        "--pdf-page",
        type=int,
        help="PDF page of the (first) printed page, when the filing prints that page number more than once",
    )
    what.add_argument("--quote", help="the quoted words (for text that has no line numbers)")
    p.add_argument("--title", help="the note's title (default: the pinpoint)")
    p.add_argument("--dry-run", action="store_true", help="compute and print the box without writing")
    p.set_defaults(func=cmd_highlight)
    p = sub.add_parser("cite", help="page and line citation of a quote in an extract")
    p.add_argument("path_md", metavar="PATH_MD")
    p.add_argument("quote")
    p.set_defaults(func=cmd_cite)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
