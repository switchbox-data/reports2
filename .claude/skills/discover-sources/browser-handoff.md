# Getting sources the server can't fetch

Some sites block the server: a 403, a Cloudflare "Just a moment..." page, a small web page served instead of the
PDF, or a page built by scripts. Read [`SKILL.md`](SKILL.md) first. This file is the procedure for any skill (the
PUC skills, `ingest-source`, `memo`), not only for discovery.

## The ladder

Go down it one step at a time, and stop at the first step that gets the real file. Check every result: the status, the
content type, the size, and that a "PDF" starts with `%PDF-`. A decoy web page saved as `.pdf` is a failure, not a
file.

| Step | Mode                                                       | Gets past                                                         | Fails on                                         |
| ---- | ---------------------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------ |
| 1    | **Script**: `curl`, a skill's fetch script, WebFetch       | nothing special; fastest                                          | any 403, bot check or script-built page          |
| 2    | **Headless browser**: Playwright on the server             | pages built by scripts                                            | sites that detect automated browsers (most 403s) |
| 3    | **Positron Viewer, server route** (the default)            | sites that block automated tools, not the server's address        | Cloudflare checks; address blocks                |
| 4    | **Positron Viewer, laptop route**                          | Cloudflare checks and address blocks (the check clears by itself) | sites that reject the Viewer itself              |
| 5    | **Claude in Chrome** on the user's laptop, files via Drive | sites that reject the Viewer                                      | only what nothing can get                        |

Steps 3 and 4 are one tool with a switch. For a site the table under "Known sites" lists as needing the laptop, go
straight to step 4. A login, paywall, terms page or verification question is not a step: it needs the user at any
step (see "Telling the user").

## Telling the user

The user does not need to hear how a file was fetched. Say nothing about steps 1 to 4 while they run, beyond the usual
report of what you got. Tell the user in exactly two cases, as soon as you hit them, in the same message that lists what
is blocked:

1. **A person has to act.** The Viewer shows a "Verify you are human" checkbox, a math question, a terms page to
   accept, a download form asking for their details, or a login or paywall. Never click a verification checkbox,
   answer a verification question, accept terms or fill in personal details yourself. Say which site, what they will
   see in the Viewer pane, and what to do, for example: "MN eDockets is showing a 'Verify you are human' checkbox in
   the Viewer. Please click it and tell me when the page loads." Then wait. A login done once in the Viewer stays
   remembered, so it is once per site.
2. **The file needs Claude in Chrome** (step 5). Say which sources, that they need Chrome, and whether Chrome is
   connected. If it isn't, send the connection steps below.

A paywalled or members-only item the user has no access to is neither: list it as not obtainable.

## Steps 3 and 4: the Positron Viewer

The Viewer is a real browser window in the user's Positron, on their laptop. You drive it with the positron MCP tools:
load `mcp__positron__run_positron_command` and `mcp__positron__run_privileged_positron_command` with ToolSearch, and
read the Viewer page of the command guide (`get_positron_command_guide`, `references/viewer.md`) once. Three things
make it a fetcher:

- **The route.** `just sources-viewer-route laptop` sends the Viewer's traffic out from the user's laptop. Sites see a
  home address, so address blocks and Cloudflare checks pass. `just sources-viewer-route server` sends it back through
  the server, which is Positron's default when connected remotely. The change applies at once, with no reload.
  `just sources-viewer-route default` removes the override; run it when done. If the command says Positron is not
  remote, the Viewer is already on the user's machine: skip every route change.
- **The receiver.** `just sources-viewer-receive <inbox folder>` (run it in the background) accepts files the page
  POSTs to `http://localhost:8765/?name=<file name>`, saves them in the folder, and prints one JSON line per file with
  its size, md5 and `looks_like` (`pdf`, `html`, ...). It stops by itself after 15 minutes with no file. The page can
  reach it only on the **server** route.
- **Page memory.** A file fetched on the laptop route is kept in a page variable (`window.__f`), and survives a route
  change but not a navigation. Flip to `server`, post it, then move on.

The procedure for one site:

1. Start the receiver if it isn't running. Open the page: `workbench.action.positronPreview.openUrl` with
   `[url, true]`, or `positronViewer.navigate` with `{"type": "url", "url": ...}`.
2. Read where you landed with `positronViewer.evaluate`: `document.title`, `document.contentType`, and the start of
   `document.body.innerText`.
   - The document itself (a PDF or CSV shows with its own content type), or the page with the links you need: go on
     to step 3.
   - "Just a moment...", "Security check", "Access Denied", a 403 or a decoy: switch to the laptop route (`just
     sources-viewer-route laptop`) and reload with `positronViewer.navigate` `{"type": "reload"}`. The first load
     after a route change often fails (`chrome-error://`, ERR_EMPTY_RESPONSE): reload once more. A Cloudflare check
     usually clears within a few seconds; wait for the title to change. If a checkbox or question stays, tell the user
     (case 1 above) and wait.
3. Fetch each file from inside the page, with the page's own cookies, and check it:

   ```js
   (async () => {
     const r = await fetch(URL_OR_PATH, { credentials: "include" });
     const b = await r.arrayBuffer();
     (window.__f = window.__f || {})["mdpuc_337071_staff-brief.pdf"] = b;
     return { status: r.status, type: r.headers.get("content-type"), bytes: b.byteLength,
              head: new TextDecoder().decode(new Uint8Array(b.slice(0, 5))) };
   })()
   ```

   Use `window.location.href` for a document the Viewer is showing. A path relative to the site is fine. Wrap waits
   and fetches in one expression, with `timeoutMs` up to 20000.
4. On the server route, post what you kept. If you are on the laptop route, switch first (`just sources-viewer-route
   server`) and wait 3 seconds inside the expression:

   ```js
   (async () => {
     await new Promise(r => setTimeout(r, 3000));
     const out = [];
     for (const [name, body] of Object.entries(window.__f || {}))
       out.push(await (await fetch("http://localhost:8765/?name=" + encodeURIComponent(name),
                                   { method: "POST", body })).text());
     window.__f = {};
     return out;
   })()
   ```

   Check each JSON line the receiver printed: `looks_like` must match what you expected. On the server route, steps 3
   and 4 can be one expression that fetches and posts at once.
5. When the run is done: `just sources-viewer-route default`, stop the receiver, and clear the Viewer
   (`workbench.action.positronPreview.clear`).

Once a site's check has passed on the laptop route, later files from the same site usually come through on the server
route too, because the site's cookie carries the pass. So fetch the rest of a batch on the server route and go back
to the laptop only when a check reappears.

**Pitfalls.**

- **Downloads.** A URL the site sends as a download (`Content-Disposition: attachment`; NYSERDA does this) makes the
  Viewer open a Save dialog on the laptop instead of showing it. Tell the user to cancel it, open the site's home page,
  and fetch the URL from there.
- **Web pages, not files.** For an article or rule page, post `document.documentElement.outerHTML` under a `.html`
  name, or write `document.body.innerText` to the inbox as text. `evaluate` cuts its own result off at about 32 KB, so
  never return a file or a whole page through it: post it to the receiver.
- **Bare queries.** The Viewer rewrites a URL ending in a bare query such as `?OpenDocument` to `?OpenDocument=`.
- **Busy pages.** `positronViewer.wait` and `read` fail while a page is laid out at the wrong size or still loading.
  Use an `evaluate` that polls `document.title`, or try again a moment later. If every Viewer command times out,
  ask the user what the pane shows (often a dialog), and wait.

## Known sites

From the tests on 2026-12-14. Use them to choose the first step. A site that changes its blocking moves rows.

| Site                                                                                                                                                                            | First step that works                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| NH PUC Virtual File Room, mass.gov `/doc/.../download`, ISO-NE `transform/csv`, LBNL eta-publications, cmpco.com, Inside Climate News, Public Citizen, Oregon OARD, reginfo.gov | 3 (Viewer, server route)                                                        |
| Maryland PSC DMS, MN eDockets, NCUC `starw1`, URI Digital Commons, Utility Dive and Facilities Dive (Cloudflare)                                                                | 4 (Viewer, laptop route)                                                        |
| NYSERDA publications                                                                                                                                                            | 4, fetched from the home page (the PDF is sent as a download)                   |
| Connecticut PURA (`dpuc.state.ct.us`, now `pura.ct.gov`)                                                                                                                        | 5 (Claude in Chrome). Its firewall rejects the Viewer even on the laptop route. |
| Vermont ePUC case search                                                                                                                                                        | the user answers its math question, in the Viewer or Chrome                     |

## Step 5: Claude in Chrome

Only for a site that rejects the Viewer (Connecticut PURA so far), or when Positron isn't available. Tell the user
first (case 2 above).

**Driving it yourself.** Claude Code connects to the Claude in Chrome extension on the user's laptop, also from a
remote session. Load the `claude-in-chrome` tools with ToolSearch, then call `tabs_context_mcp`. If it answers, open
each blocked page in a tab of your own:

- `get_page_text` returns a whole article. On some sites it picks the wrong `<article>`; then use `javascript_tool` to
  return `document.body.innerText` in 800-character chunks. Each string in a script result is cut at about 1,000
  characters, and strings with a URL query come back `[BLOCKED: ...]`.
- A file: in the page, `fetch()` its URL with `credentials: 'include'`, check the status and type, and save the blob
  with `<a download="<name>">`. Chrome saves downloads into the shared-drive folder
  `Switchbox Public Sources/sources_inbox`, which Drive for Desktop syncs (setup: `context/code/sources_user_guide.md`,
  One-time setup, step 5). Then `just sources-pull-download "<name>" <inbox folder>` waits for the sync, saves it
  locally, checks its md5 and clears it from `sources_inbox`. If it times out, relay the setup steps it prints.
- Close the tabs you opened.

**If the extension is not connected**, send the user these steps (fill in the list):

> I couldn't get these through Positron, and they need your Chrome: <the blocked sources>. To let me:
>
> 1. **First time only:** install the Claude in Chrome extension ([how](https://code.claude.com/docs/en/chrome)) in
>    Chrome and sign in with your Switchbox Claude account (the same organization as Claude Code).
> 2. **Connect this session:** type `@browser` in the Claude Code prompt box (VS Code or Positron) and pick a tab, or
>    run `/chrome` if you use Claude Code in a terminal.
> 3. **So you never have to do step 2 again:** type `/chrome` and turn on **Enabled by default**.
>
> Then tell me to go ahead. If you'd rather not, I can give you a prompt to paste into Claude in Chrome's side panel
> instead.

If the user connected and it still fails, `/chrome` shows the connection status and has **Reconnect extension**.

### The side-panel prompt

For a user who can't or would rather not connect Chrome to the session. Claude in Chrome then saves each item with
the **Zotero Connector** into the project's collection (`Reports > <project>`, or `Memos > <memo file name>`, or the
top-level `Inbox`). Anything saved there is **pending**: `just sources-pending` lists it with its item key, and you
ingest it with `just sources-ingest-item <card> <ZOTERO_ITEM_KEY>` (the `ingest-source` skill). The Connector saves to
the collection selected in the Zotero desktop app, so the prompt tells the user to select it first.

Fill in the collection and one numbered item per source, then give it to the user in a code block. For each item, say
what you need from it: the document itself, and the exact passages or facts to check.

```text
I'm collecting sources for Switchbox's research library. Before you start: I have the Zotero desktop app open with the
collection "<Memos > 2026-12-09_doe_water_heater_standard>" selected.

For each item below:
1. Open it in its own tab. If the page is blocked or asks me to log in or pay, stop on that item and tell me; don't try
   to get around it.
2. If the item is a PDF link, or the page links to the document as a PDF, open the PDF itself.
3. Save it to Zotero with the Zotero Connector (the toolbar button, or Cmd+Shift+S / Ctrl+Shift+S), into the selected
   collection. If you can't use the Connector, leave the tab open and tell me, and I'll click it.
4. Tell me the exact title, author(s), publisher or site, and publication date as printed.
5. Copy word for word the passages I ask about, or say plainly that the page doesn't contain them.

1. <URL>
   Need: <the document; the passage on X; the date of Y>
2. <URL>
   Need: <...>

At the end, list each item with: saved to Zotero (yes / no, and why), title, date, and the passages.
```

After the user runs it: treat the pasted report as the user's material and check the passages against the saved copy
once ingested; `just sources-pending` shows the new items (sync can take a minute); draft cards, get approval, and
ingest. List whatever could not be saved, with its link.
