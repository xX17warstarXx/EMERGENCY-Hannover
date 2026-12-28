"""Original FRW5 mesh. Dimensions from research chat; placement synthesized on existing map axis."""
import math, json, pathlib, random, struct, zipfile, hashlib, io, sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).parent
P=R/'Payload'; M=R/'Modell'
P.mkdir(exist_ok=True);M.mkdir(exist_ok=True)
# local x = along front, y=height, z=depth towards court. Map world origin is main building center.
origin=np.array([-1209.,0.,-504.])
a=np.array([.415,0,.9098269]); a/=np.linalg.norm(a); c=np.array([a[2],0,-a[0]])
# Atlas: 4x4 tiles, 256 px each, independent generated materials.
colors={'brick':(120,89,79),'cream':(235,236,231),'yellow':(251,233,141),'roof':(150,155,155),'glass':(44,76,93),'frame':(199,200,192),'door':(37,60,79),'red':(183,37,42),'floor':(181,176,160),'asphalt':(99,101,100),'dark':(52,54,55),'grass':(76,106,49),'metal':(126,133,134),'sign':(107,130,63),'white':(244,242,225),'concrete':(185,180,167)}
names=list(colors); atlas=Image.new('RGB',(1024,1024)); D=ImageDraw.Draw(atlas);random.seed(5)
for i,(n,col) in enumerate(colors.items()):
 x=(i%4)*256;y=(i//4)*256
 tile=Image.new('RGB',(256,256),col);d=ImageDraw.Draw(tile)
 if n=='brick':
  d.rectangle((0,0,255,255),fill=(144,135,125))
  for j in range(16):
   for k in range(-1,9):
    bx=k*32+(j%2)*16;by=j*16
    shade=random.randint(-9,9);d.rectangle((bx+1,by+1,bx+30,by+14),fill=tuple(max(0,min(255,p+shade)) for p in col))
 elif n in ('roof','floor','asphalt','concrete','grass'):
  for j in range(5000):
   xx=random.randrange(256);yy=random.randrange(256);s=random.randint(-11,11);d.point((xx,yy),fill=tuple(max(0,min(255,p+s)) for p in col))
  if n=='roof':
   for pos in (0,64,128,192,255):d.line((pos,0,pos,255),fill=(132,138,138),width=1)
 elif n in ('glass','door'):
  for yy in range(256):
   s=round(18*(1-yy/255));d.line((0,yy,255,yy),fill=tuple(p+s for p in col))
 elif n in ('sign','white'):
  tile=Image.new('RGB',(256,256),col)
 if i>=12:tile=tile.resize((256,128),Image.Resampling.BOX)
 atlas.paste(tile,(x,y))
# Reserve two padded, full-width sign strips in the atlas. Baked signs replace all
# floating text triangles; they are sampled on the actual outward wall face.
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',120)
def signtext(im,txt,cx,cy,w,h):
 bb=font.getbbox(txt)
 mask=Image.new('L',(bb[2]-bb[0]+4,bb[3]-bb[1]+4))
 ImageDraw.Draw(mask).text((2-bb[0],2-bb[1]),txt,font=font,fill=255)
 mask=mask.resize((w,h),Image.Resampling.LANCZOS)
 im.paste(colors['red'],(cx-w//2,cy-h//2),mask)
def sign_strip(upper):
 im=Image.new('RGB',(1024,64),colors['yellow' if upper else 'cream'])
 d=ImageDraw.Draw(im)
 if upper:
  signtext(im,'FEUERWEHR HANNOVER',512,32,570,38)
  for cx in (143,866):
   for j in (0,15):d.polygon([(cx+j,49),(cx+j+8,49),(cx+j+23,15),(cx+j+15,15)],fill=colors['red'])
 else:
  signtext(im,'FEUERWACHE 5',535,32,410,40)
  # Small city shield, independently drawn from the municipal blazon:
  # red field, silver crenellated twin towers and wall, golden lion, green clover.
  # Wagner-style shield only (not the full achievement with helmet/supporters).
  emblem=Image.new('RGBA',(160,180),(0,0,0,0));e=ImageDraw.Draw(emblem)
  red=(184,38,44,255); silver=(245,244,238,255); gold=(245,194,44,255); green=(35,126,60,255); black=(73,57,51,255)
  e.polygon([(7,5),(153,5),(153,111),(146,134),(134,150),(113,164),(80,178),(47,164),(26,150),(14,134),(7,111)],fill=red,outline=black,width=3)
  # Wall and two crenellated towers; clearly distinguishable from a cross.
  e.rectangle((20,90,140,126),fill=silver,outline=black,width=2)
  for tx in (22,111):
   e.rectangle((tx,48,tx+27,129),fill=silver,outline=black,width=2)
   for xx in (tx-3,tx+9,tx+21):
    e.rectangle((xx,40,xx+9,54),fill=silver,outline=black,width=1)
   e.rectangle((tx+11,66,tx+16,79),fill=black)
  for xx in (47,65,84,102):
   e.rectangle((xx,83,xx+10,96),fill=silver)
  # Door arch with small golden shield and green trefoil.
  e.ellipse((63,98,97,135),fill=red,outline=black,width=2)
  e.rectangle((63,116,97,139),fill=red)
  e.line((63,118,63,131),fill=black,width=2);e.line((97,118,97,131),fill=black,width=2)
  e.polygon([(68,110),(92,110),(92,129),(80,140),(68,129)],fill=gold,outline=black,width=1)
  for cx,cy in ((80,119),(74,125),(86,125)):e.ellipse((cx-5,cy-5,cx+5,cy+5),fill=green)
  e.line((80,124,80,134),fill=green,width=2)
  # Walking lion facing heraldic right (viewer left), above the silver wall.
  e.ellipse((61,48,99,63),fill=gold);e.ellipse((52,40,70,55),fill=gold)
  e.polygon([(55,43),(48,42),(49,49),(57,50)],fill=gold)
  e.polygon([(59,54),(61,63),(52,72),(45,72),(45,76),(57,76),(70,64),(70,55)],fill=gold)
  e.polygon([(72,58),(72,69),(65,76),(73,78),(82,64),(82,58)],fill=gold)
  e.polygon([(87,57),(90,72),(84,76),(94,77),(99,70),(97,58)],fill=gold)
  e.line([(96,53),(108,47),(112,36),(107,25),(100,29)],fill=gold,width=5)
  e.ellipse((97,23,106,31),fill=gold)
  e.point((56,45),fill=black)
  # Physical badge proportion is corrected for the wide UV panel.
  emblem=emblem.resize((20,46),Image.Resampling.LANCZOS)
  im.paste(emblem,(296,9),emblem)

 return im
atlas.paste(sign_strip(True),(0,896));atlas.paste(sign_strip(False),(0,960))
atlas.save(M/'FRW5-Atlas.png')
V=[]; groups={};group='Main'
def uv(n,u,v):
 if n in ('sign_upper','sign_lower'):
  return ((3+1018*u)/1024,((896 if n=='sign_upper' else 960)+3+58*v)/1024)
 i=names.index(n);return ((i%4*256+3+250*u)/1024,(i//4*256+3+(122 if i>=12 else 250)*v)/1024)
def world(p):return a*p[0]+np.array([0,p[1],0])+c*p[2]
def quad(p,n,normal):
 # Normal and winding checked in world, since map local axes are reflected.
 w=np.array([world(q) for q in p]);norm=np.array(world(normal));norm=norm/np.linalg.norm(norm)
 tex=[uv(n,0,1),uv(n,1,1),uv(n,1,0),uv(n,0,0)]
 for ii in [(0,1,2),(0,2,3)]:
  if np.dot(np.cross(w[ii[1]]-w[ii[0]],w[ii[2]]-w[ii[0]]),norm)<0:ii=ii[::-1]
  assert np.dot(np.cross(w[ii[1]]-w[ii[0]],w[ii[2]]-w[ii[0]]),norm)>1e-8
  groups.setdefault(group,[]).append((len(V)//3,n))
  for i in ii:V.append([*w[i],*norm,*tex[i]])
def box(x0,y0,z0,x1,y1,z1,n,frontmat=None):
 if min(x1-x0,y1-y0,z1-z0)<=1e-6:return
 quad([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],n,(0,0,1))
 if frontmat:quad([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],frontmat,(0,0,-1))
 else:quad([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],n,(0,0,-1))
 quad([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],n,(-1,0,0))
 quad([(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],n,(1,0,0))
 quad([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],n,(0,1,0))
 quad([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],n,(0,-1,0))
def front(x0,x1,y0,y1,z,n,depth=.06,side=1):
 zz=sorted([z,z+side*depth]);box(x0,y0,zz[0],x1,y1,zz[1],n)
def lettering(x0,x1,y0,y1,z,txt):
 # Crisp geometry lettering: convert the user-requested font glyph silhouettes into
 # merged planar rectangles. No texture filtering/mipmap can erase the letters.
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',120)
 bb=font.getbbox(txt)
 mask=Image.new('L',(bb[2]-bb[0]+2,bb[3]-bb[1]+2))
 ImageDraw.Draw(mask).text((1-bb[0],1-bb[1]),txt,font=font,fill=255)
 W,H=1024,84
 bitmap=np.asarray(mask.resize((W,H),Image.Resampling.LANCZOS))>=128
 active={}
 def emit(run,r0,r1):
  l,r=run;xl=x0+(x1-x0)*l/W;xr=x0+(x1-x0)*r/W
  yt=y1-(y1-y0)*r0/H;yb=y1-(y1-y0)*r1/H
  quad([(xl,yb,z),(xr,yb,z),(xr,yt,z),(xl,yt,z)],'red',(0,0,-1))
 for row in range(H):
  runs=set(); edges=np.flatnonzero(np.diff(np.r_[False,bitmap[row],False].astype(np.int8)))
  for l,r in zip(edges[::2],edges[1::2]):runs.add((int(l),int(r)))
  for run in sorted(set(active)-runs):emit(run,active.pop(run),row)
  for run in sorted(runs-set(active)):active[run]=row
 for run,r0 in sorted(active.items()):emit(run,r0,H)
def wall(x0,x1,y0,y1,z,side=1):
 # repeated ~2 m wide brick panels to preserve brick density, no shared coplanar faces
 count=max(1,math.ceil((x1-x0)/2.0))
 for j in range(count):
  l=x0+(x1-x0)*j/count;r=x0+(x1-x0)*(j+1)/count
  zz=sorted([z,z-side*.35]);ny=max(1,math.ceil((y1-y0)/2.0))
  for k in range(ny):
   bot=y0+(y1-y0)*k/ny;top=y0+(y1-y0)*(k+1)/ny
   box(l,bot,zz[0],r,top,zz[1],'brick')
def endwall(x0,x1,y0,y1,z0,z1):
 nz=max(1,math.ceil((z1-z0)/2.0));ny=max(1,math.ceil((y1-y0)/2.0))
 for j in range(nz):
  for k in range(ny):
   box(x0,y0+(y1-y0)*k/ny,z0+(z1-z0)*j/nz,x1,y0+(y1-y0)*(k+1)/ny,z0+(z1-z0)*(j+1)/nz,'brick')
def window(x,y,z,side=1,w=1.3,h=1.6):
 front(x-w/2-.08,x+w/2+.08,y-.08,y+h+.08,z,'cream',.07,side)
 front(x-w/2,x+w/2,y,y+h,z+side*.08,'glass',.045,side)
 front(x-.025,x+.025,y,y+h,z+side*.13,'frame',.02,side)
 front(x-w/2,x+w/2,y+h*.63,y+h*.63+.035,z+side*.13,'frame',.02,side)
gates_meta=[]
def gate(x,z,side=1,w=3.9,h=4.,label=None):
 # Leave the full 3.9 m opening clear; retain jambs and guide rails.
 gates_meta.append(dict(group=group,x=float(x),z=float(z-side*.34),side=side))
 for xx in (x-w/2-.10,x+w/2+.10):
  front(xx-.14,xx+.14,.12,h+.15,z,'cream',.17,side)
  front(xx-.045,xx+.045,.225,h-.025,z-side*.29,'metal',.09,-side)
 front(x-w/2-.16,x+w/2+.16,h,h+.17,z,'cream',.16,side)
 # Ceiling rails avoid protrusions into the doorway.
 for xx in (x-w/2+.06,x+w/2-.06):
  zz=sorted([z-side*.32,z-side*4.25])
  box(xx-.034,3.98,zz[0],xx+.034,4.07,zz[1],'metal')
def interior(x0,x1,z0,z1,centers,door_sides):
 # Real floor above map ground, bay striping, ceiling luminaires and columns.
 box(x0+.36,.205,z0+.35,x1-.36,.228,z1-.35,'concrete')
 for x in centers:
  for zz in (z0+.8,z1-.8):
   if (zz<0 and -1 in door_sides) or 1 in door_sides:pass
  for xx in (x-1.6,x+1.6):
   box(xx-.035,.229,z0+.55,xx+.035,.242,z1-.55,'yellow')
  box(x-.8,.229,(z0+z1)/2-.035,x+.8,.242,(z0+z1)/2+.035,'white')
  for z in np.linspace(z0+2.4,z1-2.4,3):
   box(x-.85,4.08,z-.14,x+.85,4.18,z+.14,'white')
 for x in [(centers[i]+centers[i+1])/2 for i in range(len(centers)-1)]:
  # Narrow load-bearing column, placed between bays, not in traffic line.
  box(x-.14,.229,(z0+z1)/2-.14,x+.14,4.28,(z0+z1)/2+.14,'cream')
  box(x-.145,.228,(z0+z1)/2-.145,x+.145,.65,(z0+z1)/2+.145,'yellow')
 # Shallow wall-mounted tool cupboards and hose shelves, outside vehicle paths.
 for xx in (x0+.38,x1-.88):
  for zz in (z0+2.4,z1-3.5):
   box(xx,.23,zz,xx+.50,1.58,zz+1.1,'metal')
   for y in (.60,1.05):
    box(xx-.012,y,zz-.012,xx+.512,y+.06,zz+1.112,'dark')
def roof(x0,x1,z0,z1,h,par=.8):
 box(x0-.1,h-par-.16,z0-.1,x1+.1,h-par,z1+.1,'roof')
 for xx in (x0-.12,x1-.14):box(xx,h-par,z0-.12,xx+.26,h,z1+.12,'concrete')
 for zz in (z0-.12,z1-.14):box(x0+.14,h-par,zz,x1-.14,h,zz+.26,'concrete')
 # parapet cap
 for zz in (z0-.16,z1-.18):box(x0-.16,h-.08,zz,x1+.16,h+.03,zz+.34,'metal')
def roof_detail(x0,x1,z0,z1,h,par=.35):
 # Roof membrane seam zones, vent housings and edge cap based on aerial images.
 y=h-par
 for x,z,w,d in [(x0+2.5,z0+2.1,1.3,1.0),(x0+5.0,z1-2.0,1.8,1.1),(x0+(x1-x0)*.46,0,1.0,.8),(x1-5,z0+3.1,1.35,.9)]:
  if z0+1<z<z1-1:
   box(x-w/2,y,z-d/2,x+w/2,y+.46,z+d/2,'metal')
   box(x-w/2-.06,y+.46,z-d/2-.06,x+w/2+.06,y+.53,z+d/2+.06,'cream')
 for x in np.linspace(x0+2,x1-2,max(2,int((x1-x0)/5))):
  box(x-.025,y+.012,z0+.35,x+.025,y+.025,z1-.35,'metal')
def stripe(x,y0,y1,z):
 quad([(x,y0,z),(x+.34,y0,z),(x+.84,y1,z),(x+.50,y1,z)],'red',(0,0,-1))
def badge(x,y,z):
 # Small stylized red/white shield inspired by the visible reference emblem.
 quad([(x-.32,y+.32,z),(x+.32,y+.32,z),(x+.32,y-.12,z),(x-.32,y-.12,z)],'red',(0,0,-1))
 quad([(x-.32,y-.12,z),(x+.32,y-.12,z),(x+.03,y-.39,z),(x-.03,y-.39,z)],'red',(0,0,-1))
 front(x-.08,x+.08,y-.11,y+.23,z-.015,'white',.015,-1)
 front(x-.21,x+.21,y+.02,y+.12,z-.015,'white',.015,-1)
def main():
 global group
 group='Hauptwache'
 x0,x1=-23.75,23.75;z0,z1=-7.6,7.6
 box(x0,0,z0,x1,.12,z1,'floor')
 gates=[(i-3.5)*5.05 for i in range(8)]
 for z,side in [(z0,-1),(z1,1)]:
  last=x0
  for x in gates:
   wall(last,x-1.95,.12,4.,z,side);gate(x,z,side);last=x+1.95
  wall(last,x1,.12,4.,z,side);wall(x0,x1,4.,11.62,z,side)
  # Long white lintel and floor bands, full-height white structural piers.
  if side==-1:
   box(x0,4.16,z-.11,x1,5.25,z,'cream','sign_lower')
   box(x0,10.43,z-.11,x1,11.67,z,'yellow','sign_upper')
  else:
   front(x0,x1,4.16,5.25,z,'cream',.11,side)
   front(x0,x1,10.43,11.67,z,'cream',.11,side)
  front(x0,x1,7.72,8.02,z,'cream',.11,side)
  for x in [-23.40]+[(gates[i]+gates[i+1])/2 for i in range(7)]+[23.40]:
   front(x-.13,x+.13,5.25,10.43,z,'cream',.14,side)
  # Nine/ten upper windows instead of 22 per row; openings match bay rhythm.
  windows=[-21.7]+gates+[21.7]
  for x in windows:
   for y in (5.62,8.44):window(x,y,z,side,1.85,1.38)
  # A separate entrance at the terminal bay.
  front(-23.3,-21.6,.18,2.4,z,'glass',.1,side)
 endwall(x0,x0+.35,.12,11.62,z0,z1);endwall(x1-.35,x1,.12,11.62,z0,z1)
 for xx in (x0-.035,x1+.035):
  for y0,y1 in [(4.16,5.25),(7.72,8.02),(10.43,11.67)]:
   box(xx-.04,y0,z0,xx+.04,y1,z1,'cream')
 interior(x0,x1,z0,z1,gates,[-1,1]);box(x0,4.35,z0,x1,4.8,z1,'floor');box(x0,7.8,z0,x1,8.0,z1,'floor')
 roof(x0,x1,z0,z1,12,.35);roof_detail(x0,x1,z0,z1,12,.35)
def hall(cx,cz,L,W,H,gates,groupname,side=-1):
 global group
 group=groupname;x0=cx-L/2;x1=cx+L/2;z0=cz-W/2;z1=cz+W/2
 box(x0,0,z0,x1,.12,z1,'floor')
 z=z0 if side==-1 else z1;opp=z1 if side==-1 else z0
 centers=[cx+(i-(gates-1)/2)*4.75 for i in range(gates)]
 last=x0
 for x in centers:
  wall(last,x-1.95,.12,4.,z,side);gate(x,z,side);last=x+1.95
 wall(last,x1,.12,4.,z,side);wall(x0,x1,4.,H-.6,z,side)
 wall(x0,x1,.12,H-.6,opp,-side);endwall(x0,x0+.35,.12,H-.6,z0,z1);endwall(x1-.35,x1,.12,H-.6,z0,z1)
 interior(x0,x1,z0,z1,centers,[side]);front(x0,x1,4.22,H-.35,z,'cream',.08,side);roof(x0,x1,z0,z1,H,.28)
 for x in np.linspace(x0+2,x1-2, max(2,int(L/4))):window(x,2.3,opp,-side,1.3,1.3)
def block(cx,cz,L,W,H,groupname,side=1):
 global group
 group=groupname;x0=cx-L/2;x1=cx+L/2;z0=cz-W/2;z1=cz+W/2
 box(x0,0,z0,x1,.12,z1,'floor')
 for z,s in [(z0,-1),(z1,1)]:
  wall(x0,x1,.12,H-.6,z,s)
  for x in np.linspace(x0+1.6,x1-1.6,max(2,int(L/2.5))):
   for y in (1.,4.):window(x,y,z,s,1.3,1.6)
  front(x0,x1,3.35,3.95,z,'cream',.08,s)
 endwall(x0,x0+.35,.12,H-.6,z0,z1);endwall(x1-.35,x1,.12,H-.6,z0,z1)
 roof(x0,x1,z0,z1,H,.6)
def workshop_block(cx,cz,L,W,H,gated):
 global group
 # Local rotation: purpose-built workshop frontage faces east (+X) toward courtyard.
 start=len(V);startg=len(gates_meta)
 if gated:hall(cx,cz,L,W,H,3,group,-1)
 else:block(cx,cz,L,W,H,group)
 for gm in gates_meta[startg:]:
  u,v=gm['x']-cx,gm['z']-cz
  gm['x'],gm['z']=cx-v,cz+u
  gm['workshop']=True
 center=world((cx,0,cz))
 for i in range(start,len(V)):
  p=np.array(V[i][:3])-center;n=np.array(V[i][3:6]);u=np.dot(p,a);v=np.dot(p,c);nu=np.dot(n,a);nv=np.dot(n,c)
  V[i][:3]=center+(-v*a+u*c)+np.array([0,p[1],0]);V[i][3:6]=-nv*a+nu*c+np.array([0,n[1],0])
def marking(x0,z0,x1,z1,width=.105,y=.239):
 dx,dz=x1-x0,z1-z0;L=math.hypot(dx,dz)
 ox,oz=-dz*width/(2*L),dx*width/(2*L)
 quad([(x0+ox,y,z0+oz),(x1+ox,y,z1+oz),(x1-ox,y,z1-oz),(x0-ox,y,z0-oz)],'white',(0,1,0))
def parking(x0,z0,count,w=2.65,d=5.1):
 for i in range(count+1):marking(x0+i*w,z0,x0+i*w,z0+d)
 marking(x0,z0,x0+count*w,z0)
def tree(x,z,h=6,rad=2):
 # Low polygon clustered crowns; no gameplay collision or road obstruction.
 box(x-.10,.22,z-.10,x+.10,h*.62,z+.10,'dark')
 def crown(cx,cy,cz,rx,ry,rz,mat):
  rings=[]
  # avoid degenerate poles with an octagonal two-ring crown capped by four diamonds.
  for yy,rr in [(-.62,.60),(0,1),(.58,.68)]:
   rings.append([(cx+rx*rr*math.cos(i*math.tau/8),cy+ry*yy,cz+rz*rr*math.sin(i*math.tau/8)) for i in range(8)])
  for row in range(2):
   for j in range(8):
    k=(j+1)%8;mid=(j+.5)*math.tau/8
    quad([rings[row][j],rings[row][k],rings[row+1][k],rings[row+1][j]],mat,(math.cos(mid),.15 if row else -.15,math.sin(mid)))
  for j in range(0,8,2):
   k=(j+1)%8;l=(j+2)%8
   quad([rings[2][j],rings[2][k],rings[2][l],(cx,cy+ry*.9,cz)],mat,(0,1,0))
   quad([rings[0][j],rings[0][k],rings[0][l],(cx,cy-ry*.86,cz)],mat,(0,-1,0))
 crown(x,h*.72,z,rad,h*.35,rad,'grass')
 crown(x-.7,h*.80,z+.45,rad*.66,h*.24,rad*.66,'sign')
 crown(x+.85,h*.66,z-.48,rad*.68,h*.23,rad*.68,'grass')
main()
hall(-6,57.5,55,14.5,5.5,10,'Hintere Fahrzeughalle',-1)
group='Werkstatt-Trakt'
workshop_block(-32,42.0,16.5,13.2,5.8,True)
group='Werkstatt-Buero'
workshop_block(-32,27.05,13.4,13.2,7.1,False)
# Adjacent two-storey annex matches the old parcel bounds and street frontage.
block(-33.7,-1.7,19.9,15.0,6.6,'Ehemaliges Wohnhaus')
group='Innenhof'
# Pavement overlay solely inside the property; native road geometry/routing remains intact.
# Road mesh at this site lies at y=.2. Keep the visual surface just above it.
box(-24.4,.205,7.8,24.5,.225,50.2,'floor')
box(-23.9,.205,-19.5,23.9,.225,-7.75,'concrete')
group='Parkflaechen'
parking(-6.9,23.0,5);parking(-6.9,28.6,5)
parking(-19.1,43.0,3)
for xx,zz in [(-6.9,23.0),(-6.9,28.6)]:
 marking(xx,zz,xx+2.65,zz+5.1);marking(xx+2.65,zz,xx,zz+5.1)
group='Gruenstreifen'
strips=[(-40.0,-12.1,5.6,2.1),(-30.8,-12.1,5.8,2.1),(27.0,-5.5,3.8,6.8),(27.0,2.9,3.8,2.1),(27.0,23,3.5,22.0),(25.2,56.3,4.1,15.0),(-43.8,21.2,3.0,3.3),(-43.8,42.5,3.0,14.0)]
for x,z,w,d in strips:
 box(x-w/2,.22,z-d/2,x+w/2,.29,z+d/2,'grass')
trees=[(-42,-11.4,5.7,2.0),(-29,-11.3,4.7,1.7),(27,-5.3,6.4,2.1),(27,19,5.5,1.8),(27,39,6.2,2.0),(26.5,57,6.8,2.3),(-43.8,22,5.1,1.7),(-43.8,39,5.9,2.1),(-43.8,47,5.3,1.8)]
for x,z,h,r in trees:
 tree(x,z,h,r)
arr=np.asarray(V,dtype='<f4');assert len(arr)%3==0 and np.isfinite(arr).all()
A=arr.reshape(-1,3,8);norm=np.cross(A[:,1,:3]-A[:,0,:3],A[:,2,:3]-A[:,0,:3]);assert np.min(np.sum(norm*A[:,0,3:6],axis=1))>0
np.save(M/'mesh-vertices.npy',arr)

np.save(M/'hall-shell.npy',arr)
# Generic mesh origin is the upper door hinge. Local +Z points into the hall.
V=[];groups={};group='GateLeaf';a0,c0=a.copy(),c.copy()
a=np.array([1.,0.,0.]);c=np.array([0.,0.,1.])
box(-1.91,-3.76,-.065,1.91,0.,.065,'door')
for side in (-1,1):
 for j in range(4):
  lo=-3.48+j*.86;hi=lo+.65;zz=side*.067
  front(-1.78,1.78,lo,hi,zz,'glass',.022,side)
  for xx in (-.60,.60):front(xx-.026,xx+.026,lo,hi,side*.091,'frame',.016,side)
 for yy in (-2.85,-1.99,-1.13,-.27):
  front(-1.89,1.89,yy,yy+.045,side*.09,'metal',.012,side)
np.save(M/'gate-leaf.npy',np.asarray(V,dtype='<f4'))
a,c=a0,c0
for gm in gates_meta:
 name=gm['group'];i=sum(1 for g in gates_meta[:gates_meta.index(gm)+1] if g['group']==name and g['side']==gm['side'])
 gm['number']=i
 gm['open']=(i in (4,6) if name=='Hauptwache' else i in (2,5,8) if name=='Hintere Fahrzeughalle' else i==2)
 direction=(-a if gm.get('workshop') else -gm['side']*c)
 gm['yaw']=math.atan2(direction[0],direction[2])
 gm['pivot']=(origin+world((gm['x'],4.11,gm['z']))).tolist()
(R/'gates.json').write_text(json.dumps(gates_meta,indent=2,ensure_ascii=False))
print('Shell triangles',len(arr)//3,'Gate leaves',len(gates_meta),'initially open',sum(g['open'] for g in gates_meta))
