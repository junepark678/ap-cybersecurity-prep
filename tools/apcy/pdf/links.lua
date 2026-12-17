-- Read actual link annotations (including links split across lines) with TeX Live's PDF reader.
local pdf = assert(pdfe.open(arg[1]))
for page = 1, pdfe.getnofpages(pdf) do
  local annotations = pdfe.getpage(pdf, page).Annots
  if annotations then
    for i = 1, #annotations do
      local link = annotations[i]
      assert(link.Subtype == "Link", "unexpected annotation")
      local action = link.A
      assert(action.S == "GoTo" or action.S == "GoToR", "unexpected link action")
      local file = action.S == "GoToR" and assert(action.F) or "-"
      print(file, assert(action.D))
    end
  end
end
pdfe.close(pdf)
