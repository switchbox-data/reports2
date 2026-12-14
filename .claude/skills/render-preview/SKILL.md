---
name: render-preview
description: >-
  Render a reports2 Quarto document through the repo's own pipeline (just
  render / lib.just.watch) into the gitignored docs/ folder, check the output,
  and show it to the user. Use whenever you need to see or verify how a .qmd
  renders, after editing one, or when the user asks to render, preview, or show
  a document.
---

# Render and preview a Quarto document

Two tools, one pipeline (`lib/just/render.py`: output in `docs/`, `fig-format` forwarded, SVGs inlined, no litter beside the source):

- **`just render`** for a one-shot check. Cold kernel, authoritative, exits when done.
- **`lib.just.watch`** to show the user a page. Renders, serves `docs/`, live-reloads after every re-render, and prints `SB_PREVIEW_URL=<url>`.

Do not `just publish`. Publish copies into the committed GitHub Pages tree. Do not use the stock `quarto render` or `quarto preview`: they skip the pipeline and leave `.html` and `*.quarto_ipynb*` files beside the source.

## Find the report directory

The nearest ancestor of the `.qmd` that has a `_quarto.yml`. Run every command from there, and pass the `.qmd` path relative to it (a file in a subdirectory stays a subdirectory path).

## Check a render (no one is watching)

```bash
unset UV_CACHE_DIR
just render ciec_requests/ciec_request_1.qmd   # one file
just render                                     # whole project
```

`unset UV_CACHE_DIR` is required. A leftover sandbox cache path makes `uv` exit immediately. Run the command outside the sandbox (`required_permissions: ["all"]`).

Renders that read S3 can take several minutes. Start the command in the background and poll its terminal. A quiet first minute is not a failure. The last line reports timing: `⏱️ Ns total (quarto Ns, other Ns)`.

The HTML lands at `docs/<path>.html`, mirroring the relative path. Example: `ciec_requests/ciec_request_1.qmd` becomes `docs/ciec_requests/ciec_request_1.html`.

Confirm it will not be committed:

- `git check-ignore -v <report>/docs/<path>.html` matches `docs/`.
- No `.html`, `*_files/` or `*.quarto_ipynb*` remains next to the source (the pipeline removes them; if one does, the render is broken).
- `git status --short` does not list the rendered HTML.

If `docs/` is not ignored, stop and say so. Do not invent another output directory.

## Show the user the page

Prefer the SB Quarto extension when the user has the file open in Positron: with the `.qmd` as their active editor, `sbQuarto.previewDocument` (or `sbQuarto.previewProject`) renders, opens the Viewer pane and re-renders on save. Run it with the Positron `run_positron_command` tool. It does nothing useful when no `.qmd` is the active editor, so otherwise use the watcher.

Watcher, from the report directory, in the background:

```bash
unset UV_CACHE_DIR
uv run python -m lib.just.watch ciec_requests/ciec_request_1.qmd   # or no argument for the project
```

- It does its own first render, so do not run `just render` first.
- Wait for `SB_PREVIEW_URL=http://127.0.0.1:<port>/<path>.html` in its output, confirm with `curl` that the URL returns 200, and give the user that URL.
- It re-renders when you edit the sources and the page refreshes by itself, so keep it running while you iterate. A failed render shows a red banner on the page and keeps the last good output; the error is in the watcher's output.
- Stop it when you are done (kill the process you started, never `pkill -f` a pattern that matches your own command) and tell the user it is stopped.

Opening the page: the in-editor browser tool cannot reach this machine, so do not retry `browser_navigate` against `127.0.0.1`. Give the user the `SB_PREVIEW_URL`; Positron forwards the port, and the user can open it from the Ports panel. If a `.qmd` is their active editor, the extension route above opens the Viewer pane for them instead.

Say where the HTML file is and that `git status` does not list it.

## Stale output: the freeze cache

Manuscript projects default to `freeze: auto`: a notebook re-executes only when its **source file** changes. Results are cached in `.quarto/_freeze/notebooks/<name>/execute-results/html.json` (cell outputs) and `docs/notebooks/<name>.out.ipynb` (what `{{< embed >}}` reads).

- `--execute` does **not** override the freeze cache. If the source is unchanged, Quarto reuses cached results.
- The cache only tracks source hashes. When output depends on anything else (environment variables, new data on S3, changed code in `lib/`), force re-execution with `rm -rf .quarto/_freeze/notebooks` from the report directory.
- Rendering a single file (`quarto render index.qmd --to icml`) does not re-execute the notebooks it embeds; it reuses their `.out.ipynb`. Render the project, or each notebook first.

## The SB Quarto extension

`sbQuarto.previewDocument` (`ctrl+shift+d`) and `sbQuarto.previewProject` (`ctrl+shift+b`) run `lib/just/watch.py` with a warm Jupyter kernel through the same `lib/just/render.py` pipeline. The extension's source is `tools/sb-quarto/`, installed by `just install` (or `just install-editor-extension` from a Positron terminal). Bump its `version` in `package.json` when you change it, so the installer replaces the old copy.
