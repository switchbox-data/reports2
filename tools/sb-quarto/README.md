# SB Quarto

Switchbox's Quarto preview for Positron/VS Code. It replaces the stock Quarto Render/Preview
commands where they skip our pipeline (output in `docs/`, `fig-format`, SVG inlining,
diff baseline, embed-cache clearing).

| Command                     | Default key (in a `.qmd`) | What it does                                         |
| --------------------------- | ------------------------- | ---------------------------------------------------- |
| SB Quarto: Preview Document | `ctrl+shift+d`            | Watch and re-render the active document on save      |
| SB Quarto: Preview Project  | `ctrl+shift+b`            | Watch and re-render the whole report project on save |
| SB Quarto: Stop Preview     | status bar item           | Stop the watcher                                     |

The extension is a thin launcher. It runs `uv run python -m lib.just.watch [file.qmd]` in the
report directory (the nearest ancestor of the file with a `_quarto.yml`), reads the
`SB_PREVIEW_URL=` line it prints, and opens that URL in the preview pane. Rendering, serving and
live reload are in `lib/just/watch.py` and `lib/just/render.py`.

Install (done by `just install`): `just install-editor-extension`. Bump `version` in
`package.json` when you change the extension so the installer replaces the old copy.
