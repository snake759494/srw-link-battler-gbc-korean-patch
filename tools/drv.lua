local dir="X:/tools/"
local pos=0
local hold={} local holdn=0 local waitn=0
local TH={} local TID=nil local FZ={}
local function rd()
  local f=io.open(dir.."cmd.txt","r") if not f then return nil end
  local t=f:read("*a") f:close()
  local lines={} for l in t:gmatch("[^\n]+") do lines[#lines+1]=l end
  return lines
end
local function log(s) local f=io.open(dir.."log.txt","a") f:write(s.."\n") f:close() end
while true do
  if holdn>0 then joypad.set(hold) holdn=holdn-1
  elseif waitn>0 then waitn=waitn-1
  else
    local L=rd()
    if L and #L>pos then
      pos=pos+1 local c=L[pos]
      local a,b,cc=c:match("^(%S+)%s*(%S*)%s*(%S*)")
      if a=="p" then hold={} for k in b:gmatch("[^+]+") do hold[k]=true end holdn=tonumber(cc) or 4
      elseif a=="w" then waitn=tonumber(b)
      elseif a=="shot" then client.screenshot(dir..b)
      elseif a=="save" then savestate.save(dir..b)
      elseif a=="load" then savestate.load(dir..b)
      elseif a=="dump" then local f=io.open(dir..b,"wb") local dom=cc local n=memory.getmemorydomainsize(dom) for i=0,n-1 do f:write(string.char(memory.readbyte(i,dom))) end f:close()
      elseif a=="trace" then TH={} TID=event.onmemoryread(function(ad) if ad>=0x20000 then local k=ad//16 TH[k]=(TH[k] or 0)+1 end end)
      elseif a=="untrace" then event.unregisterbyid(TID) local f=io.open(dir..b,"w") for k,v in pairs(TH) do f:write(string.format("%06X %d", k*16, v)) f:write(string.char(10)) end f:close()
      elseif a=="tracepc" then TH={} local lo=tonumber(b,16) local hi=tonumber(cc,16) TID=event.onmemoryread(function(ad) if ad>=lo and ad<hi then local k=string.format("%04X %04X",emu.getregister("PC"),ad) TH[k]=(TH[k] or 0)+1 end end)
      elseif a=="untracepc" then event.unregisterbyid(TID) local f=io.open(dir..b,"w") for k,v in pairs(TH) do f:write(k.." "..v) f:write(string.char(10)) end f:close()
      elseif a=="tracelow" then TH={} local lo=tonumber(b,16) local hi=tonumber(cc,16) TID=event.onmemoryread(function(ad) local l=ad%65536 if ad>=0x20000 and l>=lo and l<hi then local k=string.format("%04X %04X",emu.getregister("PC"),ad) TH[k]=(TH[k] or 0)+1 end end)
      elseif a=="tracebk" then TH={} TID=event.onmemoryread(function(ad) if ad>=0x4000 and ad<0x8000 then local pc=emu.getregister("PC") if pc~=0x3FBC and pc~=0x3FC4 then local k=string.format("%04X %02X %04X",pc,memory.readbyte(0xFF80,"System Bus"),ad) TH[k]=(TH[k] or 0)+1 end end end)
      elseif a=="stk" then TH={} TID=event.onmemoryexecute(function() local sp=emu.getregister("SP") local t="" for i=0,15,2 do t=t..string.format("%04X ",memory.read_u16_le(sp+i,"System Bus")) end local k=string.format("%02X DE=%02X%02X HL=%02X%02X | %s",memory.readbyte(0xFF80,"System Bus"),emu.getregister("D"),emu.getregister("E"),emu.getregister("H"),emu.getregister("L"),t) TH[k]=(TH[k] or 0)+1 end, tonumber(b,16))
      elseif a=="tpc" then TH={} TID=event.onmemoryread(function(ad) if ad>=0x20000 then local k=emu.getregister("PC") local e=TH[k] if e then e[1]=e[1]+1 if ad<e[2] then e[2]=ad end if ad>e[3] then e[3]=ad end else TH[k]={1,ad,ad} end end end)
      elseif a=="untpc" then event.unregisterbyid(TID) local f=io.open(dir..b,"w") for k,v in pairs(TH) do f:write(string.format("%08X %d %06X %06X",k,v[1],v[2],v[3])) f:write(string.char(10)) end f:close()
      elseif a=="reset" then client.reboot_core()
      elseif a=="poke" then memory.writebyte(tonumber(b,16),tonumber(cc,16),"WRAM")
      elseif a=="freeze" then FZ[tonumber(b,16)]=tonumber(cc,16)
      elseif a=="unfreeze" then FZ={}
      elseif a=="keys" then local s="" for k,v in pairs(joypad.get()) do s=s..k.."," end log(s)
      elseif a=="xlog" then TH={} TID=event.onmemoryexecute(function() local k=string.format("%02X %02X%02X",memory.readbyte(0xFF80,"System Bus"),emu.getregister("D"),emu.getregister("E")) TH[k]=(TH[k] or 0)+1 end, tonumber(b,16))
      elseif a=="wtrace" then TID=event.onmemorywrite(function() log(string.format("W PC=%04X bank=%02X HL=%04X DE=%04X BC=%04X",emu.getregister("PC"),memory.readbyte(0xFF80,"System Bus"),emu.getregister("H")*256+emu.getregister("L"),emu.getregister("D")*256+emu.getregister("E"),emu.getregister("B")*256+emu.getregister("C"))) end, tonumber(b,16))
      elseif a=="exit" then client.exit() end
      log("done "..pos.." "..c)
    end
  end
  for k,v in pairs(FZ) do memory.writebyte(k,v,"WRAM") end
  emu.frameadvance()
end
