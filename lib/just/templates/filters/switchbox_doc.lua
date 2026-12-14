-- Switchbox house style for Word output (used with switchbox_doc.docx; see lib/data/house_style.py).
--
-- * A level-5 heading that starts "Table N:" or "Figure N:" is a table or figure title: the lead gets the
--   "Caption Lead" character style (CARROT).
-- * A paragraph that starts "Source:" (or "Sources:") gets the "Source" paragraph style (Plex 9, grey).
-- * Citation keys ([@key]) are removed, with the space before them: memos and other docs write every citation out in
--   full and keep the key only for the bibliography checks, as testimony does (filters/testimony.lua).

local function is_docx()
  return FORMAT:match("docx") ~= nil
end

function Header(h)
  if not is_docx() or h.level ~= 5 or #h.content < 3 then
    return nil
  end
  local a, sp, n = h.content[1], h.content[2], h.content[3]
  if a.t == "Str" and (a.text == "Table" or a.text == "Figure") and sp.t == "Space" and n.t == "Str"
      and n.text:match("^%d+%a?:$") then
    local lead = pandoc.Span({ a, sp, n }, { ["custom-style"] = "Caption Lead" })
    local rest = pandoc.List({ lead })
    for i = 4, #h.content do
      rest:insert(h.content[i])
    end
    h.content = rest
    return h
  end
  return nil
end

function Inlines(inlines)
  if not is_docx() then
    return nil
  end
  local out = pandoc.Inlines({})
  for _, el in ipairs(inlines) do
    if el.t == "Cite" then
      if #out > 0 and out[#out].t == "Space" then
        out:remove(#out)
      end
    else
      out:insert(el)
    end
  end
  return out
end

function Para(p)
  if not is_docx() or #p.content == 0 then
    return nil
  end
  local first = p.content[1]
  if first.t == "Str" and (first.text == "Source:" or first.text == "Sources:") then
    return pandoc.Div({ p }, { ["custom-style"] = "Source" })
  end
  return nil
end
