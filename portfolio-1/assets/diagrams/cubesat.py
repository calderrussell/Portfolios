import math, pathlib
from math import cos, sin, pi
sv = []
def add(tag): sv.append(tag)
def n(x): return ('%.3f'%x).rstrip('0').rstrip('.')
def col(x): return x if x.startswith('#') or x=='none' else f'url(#{x})'
def style(fill,stroke,sw,op):
 return f'fill="{col(fill)}"'+(f' stroke="{col(stroke)}" stroke-width="{n(sw)}"' if stroke else '')+(f' opacity="{n(op)}"' if op!=1 else '')
def rect(x,y,w,h,c,st=None,sw=.2,o=1,r=0):
 add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" '+(f'rx="{n(r)}" ' if r else '')+style(c,st,sw,o)+'/>')
def circ(x,y,r,c,st=None,sw=.2,o=1):
 add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" '+style(c,st,sw,o)+'/>')
def line(x1,y1,x2,y2,c,sw=.2,o=1,attrs=''):
 add(f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" {attrs} '+style('none',c,sw,o)+'/>')
def path(d,c,st=None,sw=.2,o=1,attrs=''): add(f'<path d="{d}" {attrs} '+style(c,st,sw,o)+'/>')
def poly(p,c,st=None,sw=.2,o=1,attrs=''):
 path('M'+' '.join(n(x)+' '+n(y) for x,y in p)+'Z',c,st,sw,o,attrs)
def grad(id,colors,xy=(0,0,1,1)):
 x1,y1,x2,y2=xy
 add(f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">')
 for i,a in enumerate(colors):
  if type(a)==str: a=(i/(len(colors)-1),a)
  add(f'<stop offset="{n(a[0])}" stop-color="#{a[1]}"'+(f' stop-opacity="{a[2]}"' if len(a)>2 else '')+'/>')
 add('</linearGradient>')
def defn(id): add(f'<g id="{id}">')
def end(): add('</g>')
def use(id,x=0,y=0,k=1):
 add(f'<use xlink:href="#{id}" '+(f'transform="translate({n(x)} {n(y)}) scale({n(k)})"' if k!=1 else f'x="{n(x)}" y="{n(y)}"')+'/>')
def group(op): add(f'<g opacity="{op}">')
a,b,d=2.948,1.555,2.987
def pr(x,y,z): return (602+a*(x+y-100),395+b*(x-y)-d*(z-50))
def plane(ax,x,y,z):
 u,v=pr(x,y,z)
 mat={'top':[a,b,-a,b],'front':[a,b,0,d],'right':[a,-b,0,d]}[ax]+[u,v]
 add('<g transform="matrix('+' '.join(n(i) for i in mat)+')">')
def top(z,x=0,y=100): plane('top',x,y,z)
def front(y,x=0,z=100): plane('front',x,y,z)
def right(x,y=0,z=100): plane('right',x,y,z)
def line3(*args,**kw): line(*pr(*args[0]),*pr(*args[1]),*args[2:],**kw)
def poly3(p,*args): poly([pr(*q) for q in p],*args)
ice='#b5d7ef'; lit='#effaff'; linec='#8eb5cc'; shadow='#081523'; gold='#efc47e'; darkgold='#815d37'; pcb='#173944'
def box(x,y,z,w,l,h,colors,st='#9fbbd3',sw=.21,o=1):
 ct,cf,cr=colors
 front(y,x,z+h); rect(0,0,w,h,cf,st,sw,o); end()
 right(x+w,y,z+h); rect(0,0,l,h,cr,st,sw,o); end()
 top(z+h,x,y+l); rect(0,0,w,l,ct,st,sw,o); end()
def post(x,y,z,h,r=1.2,mat='silver'):
 cx,cy=pr(x,y,z+h)
 s=r*4.17; t=r*2.20
 path(f'M{n(cx-s)} {n(cy)}v{n(h*d)}a{n(s)} {n(t)} 0 0 0 {n(2*s)} 0v-{n(h*d)}Z',mat,ice if mat=='silver' else gold,.5)
 top(z+h,x,y); use('bolt' if mat=='silver' else 'contact',0,0,r/1.15); end()
add('''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 800" width="1200" height="800" stroke-linejoin="round" stroke-linecap="round">
<title>Wildfire monitoring CubeSat</title>
<desc>Isometric illustration based on the prototype CAD. A solar panel covers the front face. The transparent side reveals the internal electronics and mounting hardware.</desc>
<defs>''')
add('<radialGradient id="sky" cx=".49" cy=".44" r=".6"><stop stop-color="#17314a"/><stop offset=".7" stop-color="#0d1927"/><stop offset="1" stop-color="#0b111b"/></radialGradient>')
grad('metal',['56748e','8babc4','365875','537996','94b1c6'],(0,1,1,0))
grad('silver',['1f3c57','e4f5ff','b9d6ed','7092ab','40617e','10273e','6889a6'],(0,0,1,0))
grad('brass',['7f5024','df9953','fff4c3','e8bc68','a2672a','624022','cc9544'],(0,0,1,0))
grad('alloy',['274861','5f819a','314860','24405b','6188a7'],(0,0,1,.25))
grad('plate',['49657f','1e374e','152b41','263f5a'],(0,0,1,.9))
grad('shine',['8dafcd','d9ebf8','7093b2','365573','95b1c9'])
grad('board',['214750','143341','0f242f','1c464d'])
grad('carbon',['0a111e','0e1a28','182c40','0e1c2c'],(0,0,.6,1))
grad('topbox',['415975','273c55','21354b','142437'],(.5,0,.7,1))
grad('solar',['112538','122e45','0a1e35','163855'],(0,1,.92,.1))
grad('cell',['133460','21508d','2a5fa1','184374','0d2342'],(0,.5,1,.5))
grad('glaze',[(0,'4f80c2',.06),(.22,'75d5ff',.33),(.31,'649ef2',.15),(.315,'3876fe',.06),(.67,'003995',.03),(.75,'64bcff',.31),(.96,'265588',.1)],(.55,0,.25,1))
grad('window',[(0,'87b0d1',.05),(.25,'406081',.12),(.32,'a5d4fa',.18),(.321,'6699ca',.04),(.54,'6798bc',.1),(.69,'4c6e9c',.22),(1,'5189b1',.03)],(.92,.45,.05,.68))
defn('bolt')
circ(0,0,1.18,'#152538',ice,.2); circ(-.05,-.08,.92,'shine',shadow,.15)
poly([(.52*cos(i*pi/3),.52*sin(i*pi/3)) for i in range(6)],'#182b3e',lit,.075)
end()
defn('contact')
circ(0,0,1.1,'#6c5626',gold,.22); circ(0,0,.76,'#ffc674'); circ(0,0,.43,'#623412')
end()
defn('hole')
circ(0,0,1.4,'#0c1729',lit,.2); path('M-1.1 .5 A1.25 1.25 0 0 1 1.1 -.5','none','#5f7e95',.36)
end()
defn('tick')
line(-5,0,5,0,ice,1.4,.6);line(0,-5,0,5,ice,1.4,.6)
end()
defn('micro')
rect(0,0,2.05,1.04,'#bd8f55','#efdbb2',.12,1,.12)
rect(.29,-.02,1.46,1.08,'#5a4231',None,0,1,.14)
end()
defn('chip')
for j in range(7):
 x=1.5+j
 for y in [-1,8.6]:rect(x,y,.4,1.4,'metal',ice,.12)
 for y in [-1,8.6]:rect(y,x,1.4,.4,'metal',ice,.12)
rect(0,0,9,9,'#0b111b',linec,.25,1,.7)
rect(1.2,1.2,6.6,6.6,'plate',linec,.1,1,.3)
circ(.9,.9,.28,gold)
end()
defn('solarcell')
p=[(0,.9),(.9,0),(38.4,0),(39.3,.9),(39.3,6.1),(38.4,7),(.9,7),(0,6.1)]
poly(p,'cell','#8bb5dd',.22)
for i in range(1,6): line(.52,1.18*i,38.8,1.18*i,'#5da5ec',.14,.8)
for j in range(1,30): line(j*1.31,.2,j*1.31,6.8,'#7ebcf0',.08,.57)
for j in [7,19.65,32.3]:
 line(j,.1,j,6.9,'#d2b273',.32,.89)
 rect(j-.6,-.18,1.2,.46,gold);rect(j-.6,6.7,1.2,.46,gold)
end()
add('''<pattern id="grid" patternUnits="userSpaceOnUse" width="72" height="38">
<path fill="none" stroke="#5b92be" stroke-width=".8" opacity=".19" d="M0 0 72 38M72 0 0 38"/></pattern>
<pattern id="major" patternUnits="userSpaceOnUse" width="360" height="190"><path fill="none" stroke="#5b92be" stroke-width="1" opacity=".19" d="M0 0 360 190M360 0 0 190"/></pattern>''')
add('</defs>')
rect(0,0,1200,800,'sky')
rect(0,0,1200,800,'grid',o=.68)
rect(0,0,1200,800,'major',o=.64)
# extension lines, axis and dimensioning
for i in [0,100]:
 for j in [0,100]:
  line3((-40,i,j),(140,i,j),'#7aabd8',.76,.6,'stroke-dasharray="22 6 3 6"')
  line3((i,-40,j),(i,140,j),'#7aabd8',.76,.6,'stroke-dasharray="22 6 3 6"')
  line3((i,j,-24),(i,j,124),'#8eb9df',.85,.44,'stroke-dasharray="20 6 3 6"')
for x,y in [(122,120),(1078,680),(122,680),(1078,120),(602,53),(602,737)]: use('tick',x,y,1.4)
for x,y in [(202,395),(1002,395)]: use('tick',x,y,1.0)
def dimension(start,stop,extension):
 x,y=pr(*start); X,Y=pr(*stop); dx,dy=extension
 for u,v in [(x,y),(X,Y)]: line(u+dx*.18,v+dy*.18,u+dx*1.2,v+dy*1.2,ice,.76,.55)
 line(x+dx,y+dy,X+dx,Y+dy,'#8fc2ea',.83,.78)
 for u,v in [(x,y),(X,Y)]:
  line(u+dx-4,v+dy+4,u+dx+4,v+dy-4,lit,1.2,.94)
  circ(u+dx,v+dy,2.3,ice)
dimension((100,100,0),(100,100,100),(67,0))
dimension((0,0,0),(100,0,0),(-36,52))
dimension((0,100,100),(100,100,100),(38,-48))
# back acrylic walls
front(100); rect(0,0,100,100,'#182a40',ice,.45,.8); rect(2,2,96,96,'window',linec,.24,.8);end()
right(0);rect(0,0,100,100,'#163048',ice,.43,.76);rect(1.75,1.75,96.5,96.5,'window',ice,.22);end()
# chassis base
box(0,0,0,100,100,2,('plate','metal','alloy'),ice,.38)
top(2); rect(3,3,94,94,'carbon',linec,.33,1,1.3)
for i in range(5): line(4,17+i*16,96,17+i*16,linec,.19,.46)
for i in range(5): line(17+i*16,4,17+i*16,96,linec,.19,.46)
for j in [6,94]:
 for i in [6,21,38,54,70,86,94]:
  use('bolt',i,j,.86); use('bolt',j,i,.86)
end()
# far rails and posts
for z in [2,88]:
 box(0,96,z,100,4,10,('shine','alloy','metal'),ice,.32)
 box(0,0,z,4,96,10,('metal','plate','alloy'),ice,.32)
 front(96,0,z+10)
 for x in [8,21,29,50,71,79,92]: use('bolt',x,4)
 end()
 right(4,0,z+10)
 for x in [8,21,29,50,71,79,92]: use('bolt',x,4)
 end()
for x,y in [(96,96),(0,0)]:box(x,y,12,4,4,75.9,('metal','plate','alloy'),ice,.4)
# computer supports
for x in [20,69]:
 for y in [22,83]:
  post(x,y,2,2,2.6);post(x,y,4,22,1.63);post(x,y,26,1.4,2.16)
box(15,17,27.4,66,71,2,('board','#274751','#346076'),ice,.28)
top(29.4,15,88)
rect(1,1,64,69,'none','#b58c49',.18,1,1.2)
for x in [5,54]:
 for y in [5,66]:use('bolt',x,y,1.27)
for i in range(13):
 path(f'M{8+i*1.7} 8v{10+i*.3:.1f}l8 8h6','none','#88ac95',.17,.77)
for i in range(9):
 path(f'M{55-i*1.2} 50v{-5-i*.3:.1f}l-6 -6h-8','none','#cda863',.15,.7)
for i in range(12):
 use('micro',5+i*3.22,57)
 use('micro',5+i*3.22,53)
 use('micro',55,9+i*2)
use('chip',30,27,2.2); use('chip',10,29,1.35);use('chip',42,5,.98)
end()
# upper unit
for x in [20,69]:
 for y in [22,83]:
  post(x,y,29.4,36.5,1.55);post(x,y,64.4,1.5,2.3)
# sockets + pin headers
box(26,25,29.4,41,4,3.2,('carbon','carbon','plate'),linec,.22)
for j in range(20):
 for i in range(2):post(27.5+j*2,26+i*2,32.6,3.5,.32,'brass')
for y in [73,57]:
 box(71,y,29.4,19,12,10,('metal','alloy','shine'),ice,.21)
 right(90,y,39.4);rect(.72,.86,10.56,8.29,'#06111d',ice,.26,1,.6)
 rect(1.3,4.8,9.4,2.5,'#284980','#53759a',.2)
 for i in range(6): rect(1.63+i*1.51,4.83,.86,.94,gold)
 end()
box(72,44,29.4,15,10,5.8,('metal','plate','shine'),ice,.23)
right(87,44,35.2);rect(.8,.9,8.4,4,'#0f1929',ice,.23,1,1.1);rect(1.8,2,6.4,1.5,'metal');end()
# miniature daughterboard
for x in [80.5,93.4]:
 for y in [16,39]:post(x,y,2,17,1.27,'brass')
box(78,13,19,18,29,1.5,('board','#214446','#31665f'),ice,.23)
top(20.5,78,42)
rect(.7,.7,16.6,27.6,'none',gold,.17,1,.6)
for i in range(5):
 path(f'M{2+i*1.03} 5v5l2 2v6l3 3v5','none','#8dae8e',.2)
 use('micro',13.5,6+3.7*i)
use('chip',3.6,9,1)
for x in [2.5,15.4]:
 for y in [3,26]:use('contact',x,y,.96)
for j in range(6): use('contact',4.2+1.9*j,22,.56)
end()
box(4,6,66,92,88,2,('shine','alloy','metal'),ice,.2)
def rounded(z,sz,r,color,outline,width=.28):
 top(z); rect(sz,sz,100-sz*2,100-sz*2,color,outline,width,1,r);end()
for z in [68,69,70,71,72]:
 rounded(z,4.2,6,'plate',linec,.18)
box(4.2,4.2,71,91.6,91.6,15,('topbox','plate','carbon'),linec,.27)
right(95.8,4.2,86)
rect(.9,1.1,89.8,12.7,'carbon','#415a71',.23,1,1.6)
line(2,12.5,89.6,12.5,'#172d3c',.6)
for i in [4,31,60,87]: use('bolt',i,7,.84)
end()
rounded(86.2,4.2,3,'alloy',ice);rounded(86.85,4.75,3,'topbox','#7998ae')
rounded(87.4,5.3,2.75,'topbox','#94b1ca')
top(87.4)
rect(6.3,6.3,87.4,87.4,'none','#1d384e',.32,1,2.6)
for x in [14,86]:
 for y in [14,86]: use('bolt',x,y,1.02)
for x in [27,73]:
 for y in [26,74]: use('bolt',x,y,.91)
rect(15,7.4,31,21,'plate','#627e98',.37,1,1.5)
rect(16,8.4,29,19,'#07111e',ice,.19,1,1.4)
rect(17,10,27,16,'carbon',linec,.15,1,.95)
for j in range(6):line(18,11+j*2.6,42,11+j*2.6,'#2f4558',.19,.6)
end()
# raised cutout
box(15,72,87.4,31,1.25,2.3,('metal','plate','alloy'),linec,.19)
box(44.8,73,87.4,1.2,19,2.3,('metal','plate','alloy'),linec,.19)
# front edge upright and side window
box(96,0,12,4,4,76,('metal','plate','alloy'),ice,.31)
right(100); rect(0,0,100,100,'window',ice,.36);rect(1.45,1.45,97.1,97.1,'none',ice,.17,.66)
for i in [2.7,97.3]:
 for j in [16,50,84]:use('bolt',i,j,.68)
end()
# top and bottom rails
for z in [0,88]:
 box(0,0,z,100,3.2,12,('shine','alloy','metal'),ice,.31)
 box(96.8,3.2,z,3.2,96.8,12,('shine','alloy','metal'),ice,.31)
 for proj,var in [(front,0),(right,100)]:
  proj(var,0,z+12)
  rect(0,0,100,12,'window',ice,.42)
  line(0,.91,100,.91,lit,.27)
  line(0,10.9,100,10.9,'#26415a',.37)
  for x in (3.6,96.4): use('bolt',x,6,1.19)
  for x in [19,30,50,70,81]: use('hole',x,6,.78 if x!=50 else 1.14)
  for x in [11.3,88.7]:line(x,1,x,11,ice,.21)
  end()
# thin cover + frame
top(100)
rect(0,0,100,100,'window',lit,.44)
rect(3.2,3.2,93.6,93.6,'none',ice,.35)
for i in [9,26,50,74,91]:
 for j in [1.58,98.42]:
  use('bolt',i,j,.83);use('bolt',j,i,.83)
for x in [1.6,98.4]:
 for y in [1.6,98.4]:use('bolt',x,y,.95)
end()
# panel
box(5,-3,0,90,3,100,('alloy','carbon','metal'),ice,.32)
front(-3,5)
rect(.88,.87,88.24,98.26,'solar',ice,.24)
for j in [1.7,45,88.3]:
 line(j,2,j,98,gold,.46,.92)
for j in [2.35,44.4,45.6,87.65]: line(j,2,j,98,'#8598a4',.17,.8)
for i in range(12):
 for x in [3.55,47.15]: use('solarcell',x,2.81+i*7.94)
rect(1,1,88,98,'glaze')
for x in [1.72,45,88.28]:
 for y in [1.8,50,98.2]:use('bolt',x,y,.93)
end()
right(95,-3)
for i in [8,14,86,92]: use('bolt',1.5,i,.65)
end()
# edge reflections
for p,q in [((0,100,100),(100,100,100)),((100,0,100),(100,100,100)),((100,0,0),(100,0,100)),((5,-3,100),(95,-3,100))]:line3(p,q,lit,1.38,.94)
add('</svg>')
pathlib.Path('cubesat.svg').write_text('\n'.join(sv))
