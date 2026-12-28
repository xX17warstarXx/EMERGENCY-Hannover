"""Generate FRW5 shell without baked door leaves, independent overhead leaves, and hall fittings."""
from pathlib import Path
import sys
R=Path(__file__).parent
src=Path(sys.argv[1]).read_text()
start=src.index('def gate(');end=src.index('def roof(',start)
src=src[:start]+'''gates_meta=[]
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
''' +src[end:]
src=src.replace("box(x0,4.35,z0,x1,4.8,z1,'floor');","interior(x0,x1,z0,z1,gates,[-1,1]);box(x0,4.35,z0,x1,4.8,z1,'floor');")
src=src.replace("front(x0,x1,4.22,H-.35,z,'cream',.08,side);roof", "interior(x0,x1,z0,z1,centers,[side]);front(x0,x1,4.22,H-.35,z,'cream',.08,side);roof")
src=src.replace("start=len(V)\n if gated", "start=len(V);startg=len(gates_meta)\n if gated")
src=src.replace("center=world((cx,0,cz))", """for gm in gates_meta[startg:]:
  u,v=gm['x']-cx,gm['z']-cz
  gm['x'],gm['z']=cx-v,cz+u
  gm['workshop']=True
 center=world((cx,0,cz))""")
# save shell and gate geometry separately; keep original atlas exactly
src=src[:src.index('# Wavefront model & atlas')]+'''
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
'''
(R/'Generate0797.py').write_text(src)
