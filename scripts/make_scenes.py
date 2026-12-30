"""Original, lightweight SVG location art. No downloaded art."""
from pathlib import Path
import random
root=Path(__file__).resolve().parents[1]/"frontend/public/scenes"
scenes={"warehouse":("#534253","#a17a50"),"garage":("#404b59","#87a1a1"),"nightclub":("#6a235d","#b662a1"),"factory":("#69483b","#d09258"),"office":("#304c64","#a6c6d4"),"courtyard":("#44554a","#baac76"),"penthouse":("#44304e","#e8bc78"),"harbor":("#244d61","#8bbdca")}
for i,(name,(wall,light)) in enumerate(scenes.items()):
 r=random.Random(i+77);bits=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="580" viewBox="0 0 1200 580"><defs><linearGradient id="w" x2="0" y2="1"><stop stop-color="{wall}"/><stop offset="1" stop-color="#10101b"/></linearGradient><radialGradient id="l"><stop stop-color="{light}" stop-opacity=".46"/><stop offset="1" stop-color="{light}" stop-opacity="0"/></radialGradient></defs><rect width="1200" height="580" fill="url(#w)"/>']
 def rect(x,y,w,h,fill,op=1):bits.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" opacity="{op}"/>')
 def line(x,y,x2,y2,stroke,w=2,op=1):bits.append(f'<path d="M{x} {y}L{x2} {y2}" stroke="{stroke}" stroke-width="{w}" opacity="{op}"/>')
 if name in ("warehouse","factory","garage"):
  for x in range(0,1200,160):
   rect(x,0,20,410,"#19151f");line(x,0,600,215,"#29212c",8)
  for y in range(30,320,75):line(0,y,1200,y,"#26202a",10)
  for x in (100,460,820):rect(x,120,190,115,"#0b1019");rect(x+7,127,176,101,light,.19)
  for x in range(90,1130,180):rect(x,305,r.randrange(70,140),85,"#201b24")
 elif name in ("office","penthouse"):
  for x in range(0,1200,150):
   rect(x,0,138,390,"#111c32")
   for k in range(14):
    bx=x+r.randrange(5,115);by=r.randrange(110,355);rect(bx,by,r.randrange(6,16),r.randrange(3,8),light,.45)
   rect(x+138,0,12,410,"#30252d")
  for x in (90,830):rect(x,330,210,35,"#1b1520");rect(x+14,365,16,50,"#1b1520");rect(x+176,365,16,50,"#1b1520")
 elif name=="nightclub":
  for x in range(70,1200,150):
   bits.append(f'<ellipse cx="{x}" cy="175" rx="155" ry="180" fill="url(#l)"/>');line(x,0,x+60,350,light,4,.35);rect(x-25,30,50,16,light,.55)
  rect(130,320,940,66,"#1c1122");rect(160,330,880,5,light,.8)
 elif name=="harbor":
  for x in range(0,1200,110):
   h=r.randrange(40,150);rect(x,330-h,95,h,"#19252c");rect(x+10,330-h+9,75,3,light,.25)
  for x in (200,670,980):line(x,320,x,50,"#18222b",13);line(x,50,x+150,100,"#18222b",10);line(x+150,100,x+150,240,light,2,.4)
 else:
  for x in range(0,1200,180):
   rect(x,20,165,350,"#292a2b")
   for y in (70,155,240):rect(x+25,y,110,52,light,.16);line(x+80,y,x+80,y+52,"#242326",3)
  for x in (150,1020):line(x,340,x,140,"#252427",7);bits.append(f'<ellipse cx="{x}" cy="140" rx="110" ry="130" fill="url(#l)"/>')
 bits.append('<path d="M0 400L1200 400L1200 580H0Z" fill="#14111b" opacity=".8"/>')
 for x in range(-400,1800,180):line(600,397,x,580,light,1,.15)
 for y in (420,450,490,540):line(0,y,1200,y,light,1,.14)
 bits.append(f'<ellipse cx="600" cy="210" rx="600" ry="400" fill="url(#l)" opacity=".55"/></svg>')
 (root/(name+".svg")).write_text("".join(bits))
