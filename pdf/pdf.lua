-- Adjusts the user manuals for their PDF (Typst) versions.
--  * Uses the light-background diagrams instead of the dark ones the website shows.
--  * Turns links to other pages of the site into full web links, since the
--    relative .html links would not work from a downloaded PDF.
--  * Keeps the anchor on unnumbered headings (such as the appendices), which
--    Pandoc's Typst writer otherwise drops, so links to them still work.

local site_url = "https://whalepi.github.io/whalepiwebsite/"

local function file_exists(path)
  local f = io.open(path, "r")
  if f then f:close() return true end
  return false
end

local function fix_image(img)
  local name = img.src:match("^images/([^/]+)%.svg$")
  if name then
    local light = "diagrams/" .. name .. "_light.svg"
    if file_exists(light) then img.src = light end
  end
  return img
end

local function fix_link(link)
  local t = link.target
  if t:match("^%a[%w+.-]*:") or t:match("^#") or t == "" then
    return link -- external URL or a link within this document
  end
  t = t:gsub("^%./", ""):gsub("%.qmd", ".html")
  link.target = site_url .. t
  return link
end

local function fix_header(h)
  if h.identifier == "" or not h.classes:includes("unnumbered") then
    return h
  end
  local body = pandoc.write(pandoc.Pandoc({ pandoc.Plain(h.content) }), "typst")
  body = body:gsub("%s+$", "")
  return pandoc.RawBlock("typst", string.format(
    "#heading(level: %d, numbering: none)[%s] <%s>", h.level, body, h.identifier))
end

function Pandoc(doc)
  local meta_url = doc.meta.website and doc.meta.website["site-url"]
  if meta_url then
    site_url = pandoc.utils.stringify(meta_url):gsub("/?$", "/")
  end
  return doc:walk({ Image = fix_image, Link = fix_link, Header = fix_header })
end
