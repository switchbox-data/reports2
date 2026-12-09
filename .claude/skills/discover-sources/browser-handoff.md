# Getting blocked sources through the user's Chrome

Some pages block the server, Playwright included (a 403, a bot check, a site that serves a web page instead of the
PDF), but open fine in the user's own browser. Read [`SKILL.md`](SKILL.md) first. There are two ways to use that
browser, in this order:

1. **Drive it yourself.** Claude Code connects to the Claude in Chrome extension, also from a remote session (the
   extension reaches Claude Code through Anthropic's bridge, so an agent on the dev server can drive Chrome on the
   user's laptop). Check whether you can: load the `claude-in-chrome` tools with ToolSearch if they are deferred, then
   call `tabs_context_mcp`. If it answers, open each blocked page in the user's Chrome. Read web pages' text there;
   download document files (PDFs, workbooks) into Drive's `sources_inbox` and move them to the scratch inbox with
   `just sources-pull-download` (AGENTS.md, "Files only the browser can fetch"); then ingest as below. If the tools are missing or the call says the extension is not
   connected, tell the user, in the same message that lists the blocked sources, with the message below.
2. **Hand the user a prompt** for Claude in Chrome's side panel, when they cannot or would rather not connect it, or
   when their Chrome is not set up to download into `sources_inbox` (see below). The rest of this file is that path.

## Asking the user to connect the browser

Most of the team will not know how, so give them the steps, not just the command. Fill in the list and send it as
part of your reply (it is for the user, not a file):

> I couldn't get these from our server, but I can read them through your Chrome: <the blocked sources>. To let me:
>
> 1. **First time only:** install the Claude in Chrome extension
>    ([how](https://code.claude.com/docs/en/chrome)) in Chrome and sign in
>    with your Switchbox Claude account (the same organization as Claude Code).
> 2. **Connect this session:** type `@browser` in the Claude Code prompt box (VS Code or Positron) and pick a tab,
>    or run `/chrome` if you use Claude Code in a terminal.
> 3. **So you never have to do step 2 again:** type `/chrome` and turn on **Enabled by default**. Every new session
>    then connects to your browser by itself.
>
> Then tell me to go ahead. If you'd rather not, I can give you a prompt to paste into Claude in Chrome's side panel
> instead.

If the user connected and it still fails, `/chrome` shows the connection status and has **Reconnect extension**. See
the [Claude Code Chrome docs](https://code.claude.com/docs/en/chrome).

## Driving it yourself: what comes back

Text comes back directly. Files come back through Drive: Chrome on each Switchboxer's laptop downloads into the shared
folder `Switchbox Public Sources/sources_inbox`, which Drive for Desktop syncs (setup:
`context/code/sources_user_guide.md`, One-time setup, step 5).

- `get_page_text` returns a whole article. On some sites it picks the wrong `<article>` (a petition box). Then use
  `javascript_tool` to return `document.body.innerText`, sliced from the headline in 800-character chunks, as an
  array. Each string in a script result is cut at about 1,000 characters, and any string that contains a URL with a
  query string comes back as `[BLOCKED: ...]`. That is the extension's privacy filter, so raw HTML and links do not
  come through.
- To use the text, write it to the scratch inbox yourself (article text only, without menus and newsletter boxes),
  then ingest the web-page card with `--path-source <text.md>`: the text becomes the extract and the Wayback
  snapshot and short link are made as usual. Ingest refuses a capture that is a bot check, and says so.
- A PDF, workbook or other file: in the page, `fetch()` its URL with `credentials: 'include'`, check the status and
  type, and save the blob with `<a download="<name>">`. Then `just sources-pull-download "<name>" <inbox folder>`
  waits for Drive to sync it, saves it locally, checks its md5 and clears it from `sources_inbox`. If it times out,
  it prints the Chrome setup steps: relay them, or fall back to the prompt below so the Connector saves it.
- Close the tabs you opened when done.

## When to offer it

As soon as you know a source is blocked, not only at the end: in the triage table (step 5) or the memo's evidence
checkpoint, list every candidate you could not get, and offer the prompt below in the same message. Do it without being
asked. Offer it for:

- sites that block the server (HTTP 403, bot checks, empty pages from Playwright);
- links that return a web page instead of the document;
- pages you could only read through a summarizing fetch tool and need to quote or cite exactly.

Not for paywalled material the user cannot open either, and never to get past a login or paywall: Claude in Chrome
uses only the access the user already has.

## Where the files go: Zotero, not the Downloads folder

Have Claude in Chrome save each item with the **Zotero Connector** into the project's collection
(`Reports > <project>`, or `Memos > <memo file name>` for a memo), or the top-level `Inbox` when the project is unclear.
Anything saved there is **pending**: Zotero syncs it to the group library, `just sources-pending` lists it with its
item key, and you ingest it with `just sources-ingest-item <card> <ZOTERO_ITEM_KEY>` (the `ingest-source` skill). The
user never moves a file by hand.

The Connector saves to the collection selected in the Zotero desktop app (its popup can change it), so the prompt
tells the user to select it first. If Claude in Chrome cannot press the Connector itself, the prompt has it leave each
page open in its own tab, so the user can click the Connector once per tab.

A project or memo collection that does not exist yet is created by the first ingest with `new_project: true`; until
then, use `Inbox`.

## The prompt

Fill in the collection and one numbered item per source, then give it to the user in a code block. For each item, say
what you need from it: the document itself, and the exact passages or facts you want to check (dates, numbers, quotes),
since a page you read only through a summary is not evidence.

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

## After the user runs it

1. The user pastes Claude in Chrome's report back to you. Treat it as the user's material: the passages are what the
   page says, but check each against the saved copy once it is ingested.
2. `just sources-pending` shows the new items and their keys (sync can take a minute).
3. Draft cards for them, get approval, and ingest with `just sources-ingest-item <card> <ZOTERO_ITEM_KEY>`.
4. Whatever Claude in Chrome could not save, list for the user with its link; if it is still needed, the user saves it
   with the Connector or downloads it to the scratch inbox.
