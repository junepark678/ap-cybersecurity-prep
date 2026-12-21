-- Check the cmap of the actual rendered face, including styled math alphabets
-- and fonts chosen for operators or delimiters by unicode-math.
local glyph = node.id("glyph")
local hlist = node.id("hlist")
local vlist = node.id("vlist")

local function check(head)
  for item in node.traverse(head) do
    if item.id == glyph then
      local face = font.getfont(item.font)
      if not face.characters[item.char] then
        local owner = token.get_macro("formulaowner") or "unlabelled formula"
        tex.error(string.format("%s: missing print glyph U+%04X in %s",
          owner, item.char, face.fullname or face.name))
      end
    elseif item.id == hlist or item.id == vlist then
      if item.head then
        check(item.head)
      end
    end
  end
end

luatexbase.add_to_callback("pre_output_filter", function(head)
  check(head)
  return head
end, "apcy.print.cmap")
