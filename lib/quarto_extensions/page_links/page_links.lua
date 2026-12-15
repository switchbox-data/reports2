-- page_links.lua
-- In HTML, makes a cited page a link that opens the source at that page.
--
--   [@isone_RSPProjectList_2026, p. 14]  renders as  (ISO-NE 2026, 14)
--   with "14" linked to https://pub.switch.box/isone_RSPProjectList_2026#p14
--
-- Only for sources whose short link forwards to DocumentCloud, the one host that opens a document at a page
-- (the fragment #document/p<N>; the short link turns #p<N> into it). The list of those sources is reports/documentcloud_links.json, a snapshot
-- of pub's links.json that `just sync-bib` refreshes.
--
-- Citations give the printed page; DocumentCloud wants the PDF page. The filter maps one to the other with
-- the source's extract under context/sources/ (front matter `citekey`, markers `[PDF p. 17 | printed p. 14]`).
-- "PDF p. N" in a citation is already a PDF page. A range or list links its first page. When the page is not
-- in any extract (or two pages print the same number), the citation is left as it is and a warning names it.
-- The filter never guesses an offset.
--
-- Citeproc runs after every Quarto filter, and it drops any formatting inside a locator, so the filter
-- moves the locator into the suffix as a link, behind pandoc's "{}" no-locator marker. It asks citeproc
-- how the locator renders, and keeps a change only if the rewritten citation renders to exactly the same
-- text as the original; otherwise the citation is left alone. Word (just draft) and ICML (just typeset)
-- are not touched.
--
-- Metadata:
--   page-links: false            turn the filter off for a document
--   page-links-snapshot: <path>  a different snapshot (tests)
--   page-links-sources: [<dir>]  different extract directories (tests)
--
-- Usage: add to _quarto.yml:
--   filters:
--     - path: ../../lib/quarto_extensions/page_links/page_links.lua

if not FORMAT:match("html") then
  return {}
end

local path = pandoc.path

local SHORT_LINK = "https://pub.switch.box/"
local ROOT = path.join({ path.directory(PANDOC_SCRIPT_FILE), "..", "..", ".." })
local LABELS = { "PDF pp.", "PDF p.", "pp.", "p." } -- longest first

local function warn(msg)
  if quarto and quarto.log and quarto.log.warning then
    quarto.log.warning("page_links: " .. msg)
  else
    io.stderr:write("[page_links] WARNING: " .. msg .. "\n")
  end
end

local function read_file(p, n)
  local f = io.open(p, "r")
  if not f then
    return nil
  end
  local s = n and f:read(n) or f:read("a")
  f:close()
  return s
end

local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

-- A metadata path. A relative one is read from the working directory, like `bibliography` (Quarto runs
-- pandoc in the document's directory, on a copy of the document elsewhere).
local function meta_path(value)
  return pandoc.utils.stringify(value)
end

-- Configuration ------------------------------------------------------------------------------------------

local function snapshot_path(meta)
  if meta["page-links-snapshot"] then
    return meta_path(meta["page-links-snapshot"])
  end
  return path.join({ ROOT, "reports", "documentcloud_links.json" })
end

local function source_dirs(meta)
  local value = meta["page-links-sources"]
  if not value then
    return { path.join({ ROOT, "context", "sources" }) }
  end
  if pandoc.utils.type(value) ~= "List" then
    value = { value }
  end
  local dirs = {}
  for _, v in ipairs(value) do
    dirs[#dirs + 1] = meta_path(v)
  end
  return dirs
end

local function load_snapshot(p)
  local text = read_file(p)
  if not text then
    warn("no DocumentCloud snapshot at " .. p .. "; no page links")
    return {}
  end
  return pandoc.json.decode(text, false)
end

-- Extracts: citekey -> { printed label (lowercase) -> PDF page, or false when two pages print it } --------

local function markdown_files(dir, out)
  local ok, entries = pcall(pandoc.system.list_directory, dir)
  if not ok then
    return out
  end
  for _, name in ipairs(entries) do
    if name:sub(1, 1) ~= "." then
      local p = path.join({ dir, name })
      if name:match("%.md$") then
        out[#out + 1] = p
      elseif not name:match("%.%w+$") then
        markdown_files(p, out)
      end
    end
  end
  return out
end

local function front_matter_citekey(head)
  if not head or head:sub(1, 3) ~= "---" then
    return nil
  end
  local fm = head:match("^%-%-%-\r?\n(.-)\r?\n%-%-%-") or head
  return ("\n" .. fm):match("\ncitekey:%s*[\"']?([%w_%.%-]+)")
end

local function page_maps(dirs, wanted)
  local maps = {}
  for _, dir in ipairs(dirs) do
    for _, file in ipairs(markdown_files(dir, {})) do
      local key = front_matter_citekey(read_file(file, 16384))
      if key and wanted[key] then
        local map = maps[key] or {}
        maps[key] = map
        local text = read_file(file) or ""
        for pdf, printed in text:gmatch("%[PDF p%. (%d+) | printed p%. ([^%]]+)%]") do
          local label = trim(printed):lower()
          local page = tonumber(pdf)
          if map[label] == nil then
            map[label] = page
          elseif map[label] ~= page then
            map[label] = false
          end
        end
      end
    end
  end
  return maps
end

-- Citations ----------------------------------------------------------------------------------------------

-- Pandoc's reader puts a no-break space after "p." and "pp.". While parsing it stands in as one byte, so
-- Lua's patterns can treat it as a space, and it goes back into the link and the suffix unchanged.
local NBSP, HOLD = "\u{00A0}", "\1"
local WS = "[%s\1]"

-- The suffix as plain text, or nil when it holds anything but words and spaces.
local function plain_text(inlines)
  local parts = {}
  for _, el in ipairs(inlines) do
    if el.t == "Str" then
      parts[#parts + 1] = el.text
    elseif el.t == "Space" or el.t == "SoftBreak" then
      parts[#parts + 1] = " "
    else
      return nil
    end
  end
  return (table.concat(parts):gsub(NBSP, HOLD))
end

local function inlines(text)
  return pandoc.Inlines((text:gsub(HOLD, NBSP)))
end

-- ", pp. 54-55, emphasis added" -> { label = "pp.", value = "54-55", locator = "pp. 54-55", rest = ", emphasis added" }
local function parse_locator(text)
  local s = text:match("^" .. WS .. "*,?" .. WS .. "*(.*)$")
  for _, label in ipairs(LABELS) do
    local head = s:sub(1, #label):gsub(HOLD, " ")
    local gap = s:sub(#label + 1):match("^(" .. WS .. "+)%S")
    if head == label and gap then
      local after = s:sub(#label + #gap + 1)
      local value, rest = after:match("^([^,;]-)" .. WS .. "*([,;].*)$")
      if not value then
        value, rest = after:match("^(.-)" .. WS .. "*$"), ""
      end
      if value ~= "" then
        local plain_value = value:gsub(HOLD, " ")
        return { label = label, value = plain_value, locator = s:sub(1, #label + #gap) .. value, rest = rest }
      end
    end
  end
  return nil
end

-- The PDF page a locator points to, or nil and the reason.
local function pdf_page(loc, map)
  local value = loc.value:lower():gsub("\u{2013}", "-"):gsub("\u{2014}", "-")
  local first = trim(value:match("^([^%-]+)%-") or value)
  if loc.label:sub(1, 3) == "PDF" then
    local n = tonumber(first)
    return n, n == nil and "not a page number" or nil
  end
  if not map then
    return nil, "no extract with this citekey"
  end
  for _, label in ipairs({ value, first, first:match("^(%S+)") }) do
    if map[label] then
      return map[label]
    elseif map[label] == false then
      return nil, "more than one PDF page prints " .. label
    end
  end
  return nil, "the extract has no page printed " .. first
end

local function copy_cite(cite, suffixes)
  local citations = {}
  for i, c in ipairs(cite.citations) do
    local copy = c:clone()
    if suffixes[i] then
      copy.suffix = suffixes[i]
    end
    citations[i] = copy
  end
  return pandoc.Cite(cite.content:clone(), citations)
end

-- How citeproc renders each Cite, as plain text, in a document with this metadata and no bibliography.
local function render(cites, meta)
  local blocks = pandoc.Blocks({})
  for _, cite in ipairs(cites) do
    blocks:insert(pandoc.Para({ cite }))
  end
  local m = {}
  for k, v in pairs(meta) do
    m[k] = v
  end
  m["suppress-bibliography"] = true
  local out = pandoc.utils.citeproc(pandoc.Pandoc(blocks, m))
  local texts = {}
  for _, block in ipairs(out.blocks) do
    if block.t == "Para" then
      texts[#texts + 1] = pandoc.utils.stringify(block)
    end
  end
  return texts
end

-- The part of `with` that `without` lacks: ", 14" from "(A 2020)" and "(A 2020, 14)".
local function difference(without, with)
  local i = 1
  while i <= #without and without:sub(i, i) == with:sub(i, i) do
    i = i + 1
  end
  local j = 0
  while j <= #without - i and without:sub(#without - j, #without - j) == with:sub(#with - j, #with - j) do
    j = j + 1
  end
  return with:sub(i, #with - j)
end

local function describe(item)
  return "[@" .. item.id .. ", " .. item.loc.label .. " " .. item.loc.value .. "]"
end

function Pandoc(doc)
  if doc.meta["page-links"] == false then
    return nil
  end

  -- 1. Citations of a page of a DocumentCloud source.
  local snapshot
  local entries, wanted = {}, {}
  local n = 0
  doc:walk({
    Cite = function(cite)
      n = n + 1
      local items = {}
      for i, c in ipairs(cite.citations) do
        local text = plain_text(c.suffix)
        local loc = text and parse_locator(text)
        if loc then
          snapshot = snapshot or load_snapshot(snapshot_path(doc.meta))
          if snapshot[c.id] then
            items[#items + 1] = { index = i, id = c.id, loc = loc }
            wanted[c.id] = true
          end
        end
      end
      if #items > 0 then
        entries[#entries + 1] = { n = n, cite = cite, items = items }
      end
    end,
  })
  if #entries == 0 then
    return nil
  end

  -- 2. The PDF page of each.
  local maps = page_maps(source_dirs(doc.meta), wanted)
  local probes = {}
  for _, entry in ipairs(entries) do
    for _, item in ipairs(entry.items) do
      local page, why = pdf_page(item.loc, maps[item.id])
      if page then
        item.page = page
        local locator = pandoc.Inlines({ pandoc.Str(","), pandoc.Space() })
        locator:extend(inlines(item.loc.locator))
        probes[#probes + 1] = copy_cite(entry.cite, { [item.index] = pandoc.Inlines({}) })
        probes[#probes + 1] = copy_cite(entry.cite, { [item.index] = locator })
        item.probe = #probes
      else
        warn("no page link for " .. describe(item) .. ": " .. why)
      end
    end
  end
  if #probes == 0 then
    return nil
  end

  -- 3. The locator as citeproc renders it ("14", "54–55"), moved into the suffix as a link.
  local probed = render(probes, doc.meta)
  local checks = {}
  for _, entry in ipairs(entries) do
    local suffixes = {}
    for _, item in ipairs(entry.items) do
      if item.probe then
        local diff = difference(probed[item.probe - 1], probed[item.probe])
        local text = diff:match("^,%s*(.-)%s*$")
        if text and text ~= "" then
          local link = pandoc.Link(
            pandoc.Inlines(text),
            SHORT_LINK .. item.id .. "#p" .. item.page,
            "PDF page " .. item.page,
            pandoc.Attr("", { "page-link" })
          )
          local suffix = pandoc.Inlines({ pandoc.Str("{},"), pandoc.Space(), link })
          suffix:extend(inlines(item.loc.rest))
          suffixes[item.index] = suffix
        else
          warn("no page link for " .. describe(item) .. ": could not find how the locator renders")
        end
      end
    end
    if next(suffixes) then
      entry.linked = copy_cite(entry.cite, suffixes)
      checks[#checks + 1] = entry.cite
      checks[#checks + 1] = entry.linked
      entry.check = #checks
    end
  end
  if #checks == 0 then
    return nil
  end

  -- 4. Keep a rewritten citation only if it reads exactly as the original.
  local checked = render(checks, doc.meta)
  local replace = {}
  for _, entry in ipairs(entries) do
    if entry.check then
      if checked[entry.check - 1] == checked[entry.check] then
        replace[entry.n] = entry.linked
      else
        warn(
          "no page link for "
            .. describe(entry.items[1])
            .. ": the linked citation would read "
            .. checked[entry.check]
            .. " instead of "
            .. checked[entry.check - 1]
        )
      end
    end
  end

  n = 0
  return doc:walk({
    Cite = function(cite)
      n = n + 1
      return replace[n]
    end,
  })
end
