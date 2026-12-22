# =============================================================================
# ⭐ DEFAULT
# =============================================================================

# If you run `just`, you see all available commands
default:
    @just --list

# =============================================================================
# 🔍 CODE QUALITY & TESTING
# =============================================================================
# These commands check your code quality and run tests

# Run code quality tools (same as CI)
check:
    echo "🚀 Checking lock file consistency with 'pyproject.toml'"
    XDG_CACHE_HOME="${XDG_CACHE_HOME:-.cache}" UV_CACHE_DIR="${UV_CACHE_DIR:-.cache/uv}" uv lock --locked
    echo "🚀 Linting, formatting, and type checking code"
    XDG_CACHE_HOME="${XDG_CACHE_HOME:-.cache}" UV_CACHE_DIR="${UV_CACHE_DIR:-.cache/uv}" PREK_HOME="${PREK_HOME:-.cache/prek}" uv run prek run -a

# Prepare and cache prek hook environments ahead of time
prepare-hooks:
    echo "🚀 Preparing prek hook environments"
    XDG_CACHE_HOME="${XDG_CACHE_HOME:-.cache}" UV_CACHE_DIR="${UV_CACHE_DIR:-.cache/uv}" PREK_HOME="${PREK_HOME:-.cache/prek}" uv run prek prepare-hooks

# Check for obsolete dependencies
check-deps:
    echo "🚀 Checking for obsolete dependencies: Running deptry"
    uv run deptry .

# Run tests
test:
    echo "🚀 Testing code: Running pytest"
    uv run python -m pytest --doctest-modules tests/

# =============================================================================
# 📚 BIBLIOGRAPHY
# =============================================================================
# reports/references.yaml is generated from the Zotero "Reports" collection.
# None of these recipes write to Zotero.

path_references := "reports/references.yaml"
path_reports := "reports"

# Read-only check of the Zotero API key, the Reports collection and its data shapes
zotero-verify:
    uv run python -m lib.sources.cli zotero-verify

# Regenerate reports/references.yaml from Zotero (checks: warn or strict), and reports/documentcloud_links.json from pub
sync-bib checks="warn" path_output=path_references *flags="":
    uv run python -m lib.sources.cli sync-bib --checks {{ checks }} --path-output {{ path_output }} {{ flags }}

# Confirm every citation key used in reports exists in references.yaml
check-citekeys path_references=path_references path_reports=path_reports:
    uv run python -m lib.sources.cli check-citekeys --path-references {{ path_references }} --path-reports {{ path_reports }}

# =============================================================================
# 📥 SOURCE INGEST
# =============================================================================
# Sources (PDFs, workbooks, web pages) enter the library through ingest. Agents draft a details card, you
# approve it, then `sources-ingest` writes to Zotero, DocumentCloud / Google Drive and pub.switch.box.
# See context/code/sources_user_guide.md. Run `just sources-doctor` after setting credentials in .env.

# Ingest approved cards (YAML) into Zotero, public hosts, short links and the repo; prints one JSON object per document
sources-ingest +path_cards:
    uv run python -m lib.sources.cli ingest {{ path_cards }}

# Ingest one card, adopting an item you saved to Zotero by hand (e.g. from the Inbox)
sources-ingest-item path_card zotero_item:
    uv run python -m lib.sources.cli ingest {{ path_card }} --zotero-item {{ zotero_item }}

# Download a source's original file from Zotero next to its extract (prints the path)
fetch-source citekey:
    uv run python -m lib.sources.cli fetch {{ citekey }}

# Move a file Claude in Chrome downloaded into Drive's sources_inbox to a local folder (prints the path)
sources-pull-download name path_dest_dir:
    uv run python -m lib.sources.cli pull-download "{{ name }}" "{{ path_dest_dir }}"

# Positron Viewer traffic from the laptop (gets past site blocks), through this server (default), or default
sources-viewer-route route:
    uv run python -m lib.sources.cli viewer-route {{ route }}

# Receive files the Positron Viewer posts to localhost:8765 into a local folder; one JSON line per file
sources-viewer-receive path_dest_dir:
    uv run python -m lib.sources.cli viewer-receive "{{ path_dest_dir }}"

# List Zotero items waiting for ingest (add --brief for one line)
sources-pending *flags="":
    uv run python -m lib.sources.cli pending {{ flags }}

# Resolve a merge conflict in context/README.md: keeps both sides' rows, then `git add context/README.md`
sources-resolve-index:
    uv run python -m lib.sources.cli resolve-index

# Step checklist for one or more citation keys (green means done)
sources-status +citekeys:
    uv run python -m lib.sources.cli status {{ citekeys }}

# Is this file or URL already in the repo or the Zotero library? e.g. just sources-dedupe --path-file x.pdf
sources-dedupe *flags:
    uv run python -m lib.sources.cli dedupe {{ flags }}

# Existing spellings and short forms of an organization, e.g. just sources-org "Massachusetts DPU"
sources-org name:
    uv run python -m lib.sources.cli org "{{ name }}"

# Existing spellings of a person, e.g. just sources-person "Walsh, Michael"
sources-person name:
    uv run python -m lib.sources.cli person "{{ name }}"

# A PDF's text with [PDF p. N | printed p. M] markers and {n} margin line numbers: the scaffold an extract is written into
sources-page-skeleton path_pdf path_output:
    uv run python -m lib.sources.cli page-skeleton "{{ path_pdf }}" --path-output "{{ path_output }}"

# Check an extract's page markers and line numbers against its PDF (default: the source_file beside the extract)
sources-check-pages path_md path_pdf="":
    uv run python -m lib.sources.cli check-pages "{{ path_md }}" {{ if path_pdf != "" { "--path-pdf \"" + path_pdf + "\"" } else { "" } }}

# Page and line citation of a quote in an extract, e.g. just sources-cite context/sources/x.md "the quoted words"
sources-cite path_md quote:
    uv run python -m lib.sources.cli cite {{ quote(path_md) }} {{ quote(quote) }}

# Highlight a cited passage on DocumentCloud and print the link for a footnote, e.g. just sources-highlight velez_Docket260510Direct_2026 --lines 12:12-15 (or --quote "the words"; --dry-run only prints the box)
[positional-arguments]
sources-highlight *args:
    uv run python -m lib.sources.cli highlight "$@"

# Push pub.switch.box's 404.html (the page that forwards short links) after changing its template in lib/sources/shortlinks.py
sources-republish-404:
    uv run python -m lib.sources.cli republish-404

# Give old items doi.org urls (DOI) or pub.switch.box short links (DocumentCloud); dry run unless --apply
sources-backfill-links *flags:
    uv run python -m lib.sources.cli backfill-links {{ flags }}

# Copy extract catalog triples (or pending sentinels) into Zotero abstract; dry run unless --apply
sources-backfill-catalog *flags:
    uv run python -m lib.sources.cli backfill-catalog {{ flags }}

# Move PDFs hosted on Drive to DocumentCloud and repoint their short links; dry run unless --apply, e.g. just sources-rehost-pdfs --apply --limit 25
sources-rehost-pdfs *flags:
    uv run python -m lib.sources.cli rehost-pdfs {{ flags }}

# One-time: reword old provenance link titles in Zotero and old DocumentCloud descriptions; dry run unless --apply, e.g. just sources-relabel-provenance --apply --citekey pjm_PJMManual27_2025
sources-relabel-provenance *flags:
    uv run python -m lib.sources.cli relabel-provenance {{ flags }}

# Record an original URL found after ingest: link, Wayback snapshot, DocumentCloud data; dry run unless --apply, e.g. just sources-set-original <citekey> <url> (or --from-json FILE)
sources-set-original *flags:
    uv run python -m lib.sources.cli set-original {{ flags }}

# One-time Google login (opens a browser) that caches the token ingest uses for Drive uploads; same login as the Sheets helpers
google-login:
    uv run python -m lib.data.gsheets

# e.g. just drive-upload https://drive.google.com/drive/folders/<id> "reports/ct_hp_rates/filing/CT 26-05-10_RRU-229 Response.docx" [--convert doc]
# Add --update (replace contents, same URL) or --trash (new file, new URL) to proceed past an existing file; --share for "anyone with the link"; --dry-run to preview.
# Upload files to a Google Drive folder (ID or URL): private, md5-verified, refuses if a file of that name is already there; --convert doc|sheet makes a native Google file
[positional-arguments]
drive-upload *args:
    uv run python -m lib.data.gdrive upload "$@"

# List the files in a Google Drive folder (ID or URL)
drive-ls folder:
    uv run python -m lib.data.gdrive ls {{ folder }}

# e.g. just drive-get https://docs.google.com/document/d/<id>/edit   |   just drive-get <id> --format docx --out /tmp/x.docx
# Read a Google Doc (printed as Markdown), a Sheet (as CSV) or a text file from Drive; --out PATH saves any file; --format exports as docx, pdf, xlsx, ...
[positional-arguments]
drive-get *args:
    uv run python -m lib.data.gdrive get "$@"

# Print one tab of a Google Sheet (or a Drive .xlsx/.csv) as CSV; --tab NAME, --formulas for formula text
[positional-arguments]
drive-sheet *args:
    uv run python -m lib.data.gdrive sheet "$@"

# e.g. just doc-edit replace <doc url> "old phrase" "new phrase" --dry-run   |   just doc-edit insert-after-heading <doc> "Heading" "New paragraph"   |   just doc-edit comments <doc>
# Edit a Google Doc in place (direct edits, revision-checked, exact-count replacements; --dry-run first) or read its outline and comments
[positional-arguments]
doc-edit *args:
    uv run python -m lib.data.gdoc "$@"

# Write a new Google Doc from a Markdown file in Switchbox house style (private; refuses if a Doc of that name is there; --update keeps the same URL, --trash makes a new one; --no-house-style for plain pandoc styles)
[positional-arguments]
drive-create-doc *args:
    uv run python -m lib.data.gdrive create-doc "$@"

# e.g. just doc-style <doc url> --dry-run
# Bring an existing Google Doc into Switchbox house style: template fonts, tables, captions, Source lines, links (formatting only; keeps text and comments)
[positional-arguments]
doc-style *args:
    uv run python -m lib.data.house_style apply "$@"

# Put a Word file into Switchbox house style by a round trip through Google Docs (drafts only: tracked changes and comments are lost)
doc-style-docx path_in path_out:
    uv run python -m lib.data.house_style docx "{{ path_in }}" "{{ path_out }}"

# Rebuild lib/just/templates/switchbox_doc.docx (the house-style Word reference doc) from the Switchbox Document Template; commit the result
doc-style-build:
    uv run python -m lib.just.templates.build_switchbox_doc

# Check credentials, Zotero write access, collections, tools and push access to the short-link repo
sources-doctor:
    uv run python -m lib.sources.cli doctor

# =============================================================================
# 🏗️  NEW QUARTO REPORT
# =============================================================================

# Create a new Quarto report from the switchbox-data/report_template
new-report:
    @read -p "Enter the name of the directory to create for the project: " dir_name && \
    mkdir -p reports/$dir_name && \
    cd reports/$dir_name && \
    QUARTO_TEMPLATE_TRUST=true quarto use template switchbox-data/report_template --no-prompt

# =============================================================================
# ⚖️  EXPERT TESTIMONY
# =============================================================================
# Every testimony renders to Word in one standard format. Only the docket details change; they live in
# the `testimony:` block of the testimony .qmd. Render with `just testimony` from the report folder.

# Create a new testimony .qmd with every `testimony:` field in place, e.g. just new-testimony reports/md_hp_rates/expert_testimony.qmd
new-testimony path_qmd:
    uv run python -m lib.just.testimony new {{ path_qmd }}

# Check a testimony's `testimony:` fields without rendering, e.g. just check-testimony reports/md_hp_rates/expert_testimony.qmd
check-testimony path_qmd:
    uv run python -m lib.just.testimony check {{ path_qmd }}

# =============================================================================
# 📨 INTERROGATORY RESPONSES
# =============================================================================
# All responses to one set of requests live in one .qmd (an `interrogatory_responses:` block, then one
# section per question). Render from the report folder with `just interrogatories` (one combined Word
# file for review) or `just interrogatories-split` (one Word file per response, for filing).

# Create a new responses .qmd with the frontmatter block in place, e.g. just new-interrogatory-responses reports/ct_hp_rates/ciec_responses.qmd
new-interrogatory-responses path_qmd:
    uv run python -m lib.just.interrogatory new {{ path_qmd }}

# Check fields, structure and (if `source_extract` is set) that every question line matches the extract, e.g. just check-interrogatory-responses reports/ct_hp_rates/ciec_responses.qmd
check-interrogatory-responses path_qmd:
    uv run python -m lib.just.interrogatory check {{ path_qmd }}

# Add referenced-testimony blocks from each "Please refer to Velez Direct…" line
insert-interrogatory-testimony-refs path_qmd:
    uv run python -m lib.just.interrogatory insert-refs {{ path_qmd }}

# =============================================================================
# 🏗️  DEVELOPMENT ENVIRONMENT SETUP
# =============================================================================
# These commands help you set up your development environment

# Install uv, python packages, r packages, prek, and pre-commit hooks
install:
    @echo "🚀 Setting up development environment\n"
    @.devcontainer/install-python-deps.sh .
    @echo "🚀 Installing Playwright Chromium (web-page capture for source ingest)"
    @uv run playwright install chromium
    @.devcontainer/install-r-deps.sh ./DESCRIPTION
    @.devcontainer/install-prek.sh
    @.devcontainer/install-prek-deps.sh
    @just install-editor-extension
    @echo "✨ Development environment ready!\n"

# Install the SB Quarto preview extension (tools/sb-quarto) into Positron; run from a Positron terminal
install-editor-extension:
    uv run python -m lib.just.install_extension

# Clean generated files and caches
clean:
    rm -rf .pytest_cache .ruff_cache tmp notebooks/.quarto

# =============================================================================
# 🔍 AWS
# =============================================================================
# Authenticate with AWS via SSO (for manual AWS CLI usage like S3 access)

# Automatically configures SSO if not already configured
aws:
    .devcontainer/devpod/aws.sh

# Your workspace files persist between sessions; container state resets each time.

# Launch devcontainer locally with Docker
up-local rebuild="":
    .devcontainer/devpod/up-local.sh {{ rebuild }}

# Launch devcontainer on AWS EC2, using the specified machine type
up-aws MACHINE_TYPE="t3.xlarge" rebuild="":
    @bash .devcontainer/devpod/up-aws.sh {{ MACHINE_TYPE }} {{ rebuild }}

# Show active EC2 instances running devcontainers, and commands to delete them
up-aws-list:
    @bash .devcontainer/devpod/up-aws-list.sh
