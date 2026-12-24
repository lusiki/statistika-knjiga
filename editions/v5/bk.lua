-- bk.lua   podloga stranice i sadržaj za izdanje V5 (LuaLaTeX)
-- Sve mjere su u milimetrima od donjeg lijevog kuta papira s napustom (176 x 246).
local bk = {}
local mm = 72 / 25.4
local RUB = 1.8   -- koliko crta na rubu ulazi u obrezanu stranicu, uz 3 mm napusta
local OKER = "0.9098 0.7020 0.2627"
local function boja(oker) return oker == 1 and (OKER .. " rg ") or "0 g " end
local function pravokutnik(x, y, w, h)
  return string.format("%.3f %.3f %.3f %.3f re f ", x * mm, y * mm, w * mm, h * mm)
end

-- Listalica: datoteka iz R/listalica.R, jedan redak po listu (stupac, visina).
local tocke
local function ucitaj()
  tocke = {}
  local f = io.open("images/listalica.csv", "r")
  if not f then return end
  for r in f:lines() do
    local a, b = r:match("^(%-?[%d%.]+),(%d+)")
    if a then tocke[#tocke + 1] = { tonumber(a), tonumber(b) } end
  end
  f:close()
end

function bk.podloga(aps, ukupno, stranica, glas, oker, dio, bezruba)
  if bezruba == 1 then return end
  if not tocke then ucitaj() end
  local neparna = aps % 2 == 1
  local s = { "q " }
  if glas == 1 then
    -- Zvono na rubu. Kad knjiga leži na stolu, duljine crta na vanjskom rubu
    -- svih listova zajedno crtaju normalnu krivulju nad osnovicom.
    local t = 1 - (aps - 0.5) / ukupno
    local pola = 34 * math.sqrt(math.max(0, -2 * math.log(t)))
    if pola > 111 then pola = 111 end
    s[#s + 1] = boja(oker)
    if bezruba == 2 then -- otvaranje poglavlja ostaje čisto
    elseif neparna then s[#s + 1] = pravokutnik(173 - RUB, 123 - pola, 3 + RUB, 2 * pola)
    else s[#s + 1] = pravokutnik(0, 123 - pola, 3 + RUB, 2 * pola) end
    -- Listalica u donjem vanjskom kutu neparnih stranica.
    if neparna and #tocke > 0 then
      local list, os, dno, k = (aps + 1) // 2, 151, 17.6, 0.50
      s[#s + 1] = string.format("0 G 0 g 0.25 w %.3f %.3f m %.3f %.3f l S ", 140 * mm, (dno - 0.25) * mm, 162 * mm, (dno - 0.25) * mm)
      s[#s + 1] = string.format("1 J %.3f w ", 0.44 * mm)
      for i = 1, math.min(list, #tocke) do
        local x, y = (os + tocke[i][1] * k) * mm, (dno + (tocke[i][2] - 0.5) * k) * mm
        s[#s + 1] = string.format("%.2f %.2f m %.2f %.2f l ", x, y, x + 0.01, y)
      end
      s[#s + 1] = "S "
    end
  else
    -- Tiho: stepenasto kazalo dijelova.
    if dio > 0 then
      local y = 3 + 240 - 34 - dio * 17
      s[#s + 1] = boja(oker)
      s[#s + 1] = pravokutnik(neparna and 173 - 4 or 0, y, 7, 13)
    end
  end
  s[#s + 1] = "Q"
  tex.sprint(-2, "")
  tex.sprint("\\pdfextension literal page{" .. table.concat(s) .. "}")
end

-- Prazne stranice do punog arka (n je broj stranica u arku).
function bk.doarka(otisnuto, n)
  for _ = 1, (n - otisnuto % n) % n do tex.sprint("\\thispagestyle{empty}\\null\\clearpage ") end
end

-- Sadržaj -------------------------------------------------------------------
local toc = {}
function bk.ucitajtoc(ime)
  local f = io.open(ime, "r"); if not f then return end
  for r in f:lines() do
    local vrsta, ost = r:match("^\\contentsline {(%a+)}(.*)$")
    if vrsta then
      local naslov = ost:match("^(%b{})"); ost = ost:sub(#naslov + 1)
      local str = ost:match("^(%b{})")
      naslov = naslov:sub(2, -2):gsub("\\nonumberline%s*", ""):gsub("\\numberline%s*%b{}", "")
      toc[#toc + 1] = { vrsta, naslov, str:sub(2, -2) }
    end
  end
  f:close()
end
function bk.sadrzaj()
  local broj, ods = 0, {}
  local function isprazni()
    if #ods > 0 then tex.sprint("\\bktocods{" .. table.concat(ods, "\\hspace{7pt plus 3pt}\\allowbreak ") .. "}") end
    ods = {}
  end
  local uzavrsnici, poslije = false, false
  for _, z in ipairs(toc) do
    if z[1] == "part" then
      isprazni(); local a, b = z[2]:match("^(DIO %a+):%s*(.+)$")
      tex.sprint(string.format("\\bktocdio{%s}{%s}", a and (a .. "\\hspace{9pt}" .. b) or z[2], z[3]))
      if not a then uzavrsnici = true end
    elseif z[1] == "chapter" then
      isprazni()
      local ozn = ""
      if z[2] ~= "Predgovor" and not poslije then broj = broj + 1; ozn = string.format("%02d", broj) end
      if broj == 18 then poslije = true end
      if poslije and ozn == "" and not bk.zad then bk.zad = true; tex.sprint("\\bktocdio{NA KRAJU}{}") end
      tex.sprint(string.format("\\bktocpogl{%s}{%s}{%s}", ozn, z[2], z[3]))
    elseif z[1] == "section" then
      if z[2] ~= "Sažetak" and z[2] ~= "Pojmovi" and z[2] ~= "Zadaci" and z[2] ~= "Razrađeni primjer" then
        ods[#ods + 1] = "\\mbox{" .. "}" .. z[2] .. "\\bktocstr{" .. z[3] .. "}"
      end
    end
  end
  isprazni(); bk.zad = nil
end
return bk
