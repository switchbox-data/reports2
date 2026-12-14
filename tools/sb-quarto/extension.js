// SB Quarto: run `python -m lib.just.watch` (render on save through lib/just/render.py,
// serve docs/ with live reload) and open the preview pane. All render logic lives in
// Python; this file only starts/stops the watcher and shows its URL in the editor.
"use strict";

const vscode = require("vscode");
const cp = require("child_process");
const fs = require("fs");
const path = require("path");

const URL_MARKER = "SB_PREVIEW_URL=";

/** @type {{ child: cp.ChildProcess, label: string } | undefined} */
let running;
/** @type {vscode.OutputChannel | undefined} */
let channel;
/** @type {vscode.StatusBarItem | undefined} */
let statusItem;

function findReportDir(file) {
  let dir = path.dirname(file);
  for (;;) {
    if (fs.existsSync(path.join(dir, "_quarto.yml")) || fs.existsSync(path.join(dir, "_quarto.yaml"))) {
      return dir;
    }
    const parent = path.dirname(dir);
    if (parent === dir) {
      return undefined;
    }
    dir = parent;
  }
}

function shellQuote(arg) {
  return `'${String(arg).replace(/'/g, `'\\''`)}'`;
}

async function openPane(url) {
  // asExternalUri maps the remote localhost port to something the UI can reach.
  const uri = await vscode.env.asExternalUri(vscode.Uri.parse(url));
  const positron = typeof acquirePositronApi === "function" ? acquirePositronApi() : undefined;
  if (positron && positron.window && positron.window.previewUrl) {
    positron.window.previewUrl(uri);
  } else {
    await vscode.commands.executeCommand("simpleBrowser.show", uri.toString());
  }
}

function stopWatcher() {
  if (!running) {
    return;
  }
  const { child } = running;
  running = undefined;
  try {
    // The watcher runs in its own process group (detached); signal the whole group so
    // an in-flight `quarto render` dies with it.
    process.kill(-child.pid, "SIGTERM");
  } catch {
    try {
      child.kill("SIGTERM");
    } catch {
      /* already gone */
    }
  }
  if (statusItem) {
    statusItem.hide();
  }
}

/** @param {"document" | "project"} mode */
async function startPreview(mode) {
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    vscode.window.showWarningMessage("SB Quarto: open a .qmd file first.");
    return;
  }
  const file = editor.document.uri.fsPath;
  const reportDir = findReportDir(file);
  if (!reportDir) {
    vscode.window.showWarningMessage("SB Quarto: no _quarto.yml found above the active file.");
    return;
  }
  if (editor.document.isDirty) {
    await editor.document.save();
  }

  stopWatcher();

  const args = ["run", "python", "-m", "lib.just.watch"];
  if (mode === "document") {
    args.push(path.relative(reportDir, file));
  }
  const label = `${path.basename(reportDir)}${mode === "document" ? `/${path.basename(file)}` : ""}`;

  channel = channel || vscode.window.createOutputChannel("SB Quarto");
  channel.clear();
  channel.appendLine(`$ (cd ${reportDir}) uv ${args.join(" ")}`);

  // A login shell so `uv` is on PATH the same way as in the integrated terminal.
  const shell = process.env.SHELL || "/bin/bash";
  const child = cp.spawn(shell, ["-lc", `exec uv ${args.map(shellQuote).join(" ")}`], {
    cwd: reportDir,
    detached: true,
    env: process.env,
  });
  const entry = { child, label };
  running = entry;

  statusItem = statusItem || vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
  statusItem.text = `$(eye) SB Quarto: ${label}`;
  statusItem.tooltip = "Click to stop the SB Quarto preview";
  statusItem.command = "sbQuarto.stop";
  statusItem.show();

  let opened = false;
  let buffer = "";
  const onData = (chunk) => {
    const text = chunk.toString();
    channel.append(text);
    buffer += text;
    let newline;
    while ((newline = buffer.indexOf("\n")) >= 0) {
      const line = buffer.slice(0, newline);
      buffer = buffer.slice(newline + 1);
      const at = line.indexOf(URL_MARKER);
      if (at >= 0 && !opened) {
        opened = true;
        openPane(line.slice(at + URL_MARKER.length).trim()).catch((err) => {
          vscode.window.showErrorMessage(`SB Quarto: could not open the preview pane: ${err.message}`);
        });
      }
    }
  };
  child.stdout.on("data", onData);
  child.stderr.on("data", (chunk) => channel.append(chunk.toString()));
  child.on("error", (err) => {
    vscode.window.showErrorMessage(`SB Quarto: failed to start the watcher: ${err.message}`);
    if (running === entry) {
      stopWatcher();
    }
  });
  child.on("exit", (code, signal) => {
    if (running === entry) {
      running = undefined;
      if (statusItem) {
        statusItem.hide();
      }
      if (code) {
        vscode.window.showErrorMessage(`SB Quarto: watcher exited with code ${code}. See the "SB Quarto" output.`);
        channel.show(true);
      }
    }
    channel.appendLine(`[watcher exited: ${signal || code}]`);
  });
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand("sbQuarto.previewDocument", () => startPreview("document")),
    vscode.commands.registerCommand("sbQuarto.previewProject", () => startPreview("project")),
    vscode.commands.registerCommand("sbQuarto.stop", stopWatcher),
    { dispose: stopWatcher },
  );
}

module.exports = { activate, deactivate: stopWatcher };
