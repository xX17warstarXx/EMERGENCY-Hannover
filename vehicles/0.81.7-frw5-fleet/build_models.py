"""Original real-world-inspired FRW5 exteriors. Blender 4.3; metres, -Y front, Z up.
All geometry constructed here; no imported meshes or third-party photos/textures."""
import bpy, math, json, os, sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
R=Path(__file__).resolve().parent
DATA=json.loads((R/'fleet_models.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection' and not c.objects:bpy.data.collections.remove(c)
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def mat(n,hex,metal=0,rough=.45):
 v=tuple(lin(int(hex[i:i+2],16)/255) for i in (0,2,4));m=bpy.data.materials.new(n);m.diffuse_color=(*v,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*v,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
red=mat('Feuerwehr Leuchtorange','ff360c',.12,.28);yellow=mat('Reflex gelbgruen','ddea27',.1,.42);ivory=mat('Weiss RAL 9016','f0f0eb',.08,.32);black=mat('Kunststoff anthrazit','242b31',0,.6);rubber=mat('Reifen','17191a',0,.75);silver=mat('Aluminium','aab4ba',.68,.3);chrome=mat('Chrom Emblem','d5d9db',.85,.22);dark=mat('Spalt','12191d',.02,.58);glass=mat('Getoentes Glas','17313d',.25,.18);glasslight=mat('Glass Reflexion','385d6d',.2,.22);blue=mat('Blaulicht','123dce',.18,.18);bluehi=mat('LED blau','4aa3ff',.05,.26);white=mat('LED weiss','f5f0d8',.08,.26);tail=mat('Ruecklicht','a90a10',.1,.25);amber=mat('Blinker','ffb115',.08,.24);itwyellow=mat('ITW Grundgelb','f2e548',.08,.35);itwred=mat('ITW Streifenrot','e33429',.08,.38);green=mat('Wappen gruen','178835');gold=mat('Wappen gold','f6b42f');crestred=mat('Wappen rot','b81b27')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
font=bpy.data.fonts.load(fontpath) if Path(fontpath).exists() else bpy.data.fonts[0]
C=None;ROOT=None;COUNT=0;WHEELS=[]
def obj(n,verts,faces,m):
 global COUNT
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);C.objects.link(o);o.parent=ROOT
 if m:mesh.materials.append(m)
 COUNT+=1;return o
def cube(n,p,d,m,b=0):
 # chamfered cuboid using 8-sided horizontal cross-section, with flat bevel strips.
 x,y,z=p; a,c,e=[v/2 for v in d];q=min(b,a*.37,c*.37,e*.48)
 if q<1e-5:
  v=[(x+i*a,y+j*c,z+k*e) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  return obj(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 ring=[(-a+q,-c),(a-q,-c),(a,-c+q),(a,c-q),(a-q,c),(-a+q,c),(-a,c-q),(-a,-c+q)]
 v=[]
 for zz,sh in [(-e,q),(-e+q,0),(e-q,0),(e,q)]:
  for xx,yy in ring:v.append((x+xx*(a-sh)/a,y+yy*(c-sh)/c,z+zz))
 f=[tuple(reversed(range(8))),tuple(range(24,32))]
 for k in range(3):
  f += [(k*8+i,k*8+(i+1)%8,(k+1)*8+(i+1)%8,(k+1)*8+i) for i in range(8)]
 return obj(n,v,f,m)
def skin(n,v,m):return obj(n,v,[tuple(range(len(v)))],m)
def rod(n,a,b,r,m,segments=12,r2=None):
 a=Vector(a);b=Vector(b);axis=(b-a).normalized();temp=Vector((0,0,1)) if abs(axis.z)<.88 else Vector((0,1,0));u=axis.cross(temp).normalized();v=axis.cross(u);verts=[]
 for center,rad in [(a,r),(b,r if r2 is None else r2)]:verts.extend([tuple(center+rad*(cos(2*pi*i/segments)*u+sin(2*pi*i/segments)*v)) for i in range(segments)])
 faces=[tuple(reversed(range(segments))),tuple(range(segments,2*segments))]
 faces += [(i,(i+1)%segments,segments+(i+1)%segments,segments+i) for i in range(segments)]
 o=obj(n,verts,faces,m)
 for p in o.data.polygons[2:]:p.use_smooth=True
 return o
def label(n,t,p,size,width,m,face):
 if not t:return
 cr=bpy.data.curves.new(n,'FONT');cr.body=t;cr.font=font;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=size;cr.resolution_u=3
 o=bpy.data.objects.new(n,cr);C.objects.link(o);o.parent=ROOT
 orient={'front':((1,0,0),(0,0,1),(0,-1,0)),'rear':((-1,0,0),(0,0,1),(0,1,0)),'right':((0,1,0),(0,0,1),(1,0,0)),'left':((0,-1,0),(0,0,1),(-1,0,0)),'roof':((1,0,0),(0,1,0),(0,0,1))}[face]
 o.rotation_euler=Matrix(orient).transposed().to_euler();o.location=p;cr.materials.append(m)
 bpy.context.view_layer.update()
 # font local width is dimensions projected against chosen local-X, not world X
 w=o.dimensions.x if face in ('front','rear','roof') else o.dimensions.y
 if w>width>0:o.scale*=width/w
 return o
def side_text(n,t,s,w,y,z,size,maxw,m):return label(n,t,(s*(w/2+.011),y,z),size,maxw,m,'right' if s>0 else 'left')
def plane_side(n,s,w,coords,m,offset=.009):
 return skin(n,[(s*(w/2+offset),y,z) for y,z in (coords if s>0 else coords[::-1])],m)
def ring_logo(n,y,z,r,brand):
 # actual stylized emblems modelled as separate raised chrome parts
 def line(a,b,rr=r*.085):rod(n,(a[0],y,a[1]),(b[0],y,b[1]),rr,chrome,8)
 if brand in ('Mercedes-Benz','Volkswagen','Nissan'):
  for i in range(32):
   a=2*pi*i/32;b=2*pi*(i+1)/32;line((r*cos(a),z+r*sin(a)),(r*cos(b),z+r*sin(b)),r*.065)
 if brand=='Mercedes-Benz':
  for a in (pi/2,pi/2+2*pi/3,pi/2+4*pi/3):line((0,z),(r*.92*cos(a),z+r*.92*sin(a)),r*.075)
 elif brand=='Volkswagen':
  pts=[(-.70,.57),(0,-.05),(.70,.57)]
  for a,b in zip(pts,pts[1:]):line((r*a[0],z+r*a[1]),(r*b[0],z+r*b[1]))
  pts=[(-.79,.05),(-.39,-.69),(0,.03),(.39,-.69),(.79,.05)]
  for a,b in zip(pts,pts[1:]):line((r*a[0],z+r*a[1]),(r*b[0],z+r*b[1]))
 elif brand=='Nissan':
  cube('NISSAN Querbalken',(0,y,z),(r*2.15,.016,r*.5),dark,.01);label('Nissan Logo','NISSAN',(0,y-.012,z),r*.44,r*1.9,chrome,'front')
 else:
  label('Hersteller Front', 'MAN' if brand=='MAN' else 'FAUN',(0,y,z),r*1.34,r*3.9,chrome,'front')
def crest(s,w,y,z):
 sc=.105
 def p(n,pts,m,off=.012):plane_side(n,s,w,[(y+a*sc,z+b*sc) for a,b in pts],m,off)
 p('Stadtwappen Schild',[(-.78,.9),(.78,.9),(.68,-.35),(0,-1),(-.68,-.35)],crestred)
 p('Stadtwappen Mauer',[(-.63,-.25),(.63,-.25),(.63,.62),(.4,.62),(.4,.28),(-.4,.28),(-.4,.62),(-.63,.62)],ivory,.015)
 p('Stadtwappen Tor',[(-.2,-.25),(.2,-.25),(.2,.08),(0,.25),(-.2,.08)],dark,.017)
 p('Stadtwappen Loewe',[(-.3,.52),(.25,.52),(.35,.68),(.48,.6),(.27,.44),(-.26,.44)],gold,.017)
 p('Stadtwappen Herzschild',[(-.14,-.27),(.14,-.27),(.1,-.48),(0,-.58),(-.1,-.48)],gold,.018)
 p('Stadtwappen Kleeblatt',[(-.07,-.35),(0,-.28),(.07,-.35),(0,-.44)],green,.02)
def plate(d,y,z,face):
 if not d['plate']:return
 cube('Kennzeichentraeger',(0,y,z),(.53,.04,.125),dark,.008)
 s=-1 if face=='front' else 1
 cube('Kennzeichen weiss',(0,y+s*.024,z),(.515,.015,.109),ivory,.005)
 cube('EU Streifen',(-.234 if s<0 else .234,y+s*.034,z),(.038,.008,.102),blue)
 label('Kennzeichen',d['plate'],(0,y+s*.034,z),.082,.438,black,face)
def wheels(w,y,r,tw,i):
 for s,lr in [(-1,'L'),(1,'R')]:
  ctr=s*(w/2-tw*.43);a=ctr-tw/2;b=ctr+tw/2
  before=set(C.objects)
  # Rubber carcass with shoulder bevel and central rim.
  rings=[(a,r*.90),(a+tw*.12,r*.98),(a+tw*.24,r),(b-tw*.24,r),(b-tw*.12,r*.98),(b,r*.90)]
  verts=[(x,y+rr*cos(2*pi*k/32),r+rr*sin(2*pi*k/32)) for x,rr in rings for k in range(32)]
  faces=[]
  for j in range(len(rings)-1):faces.extend([(j*32+k,j*32+(k+1)%32,(j+1)*32+(k+1)%32,(j+1)*32+k) for k in range(32)])
  # annulus ending at rim
  for x,rr in [(a,r*.56),(b,r*.56)]:verts.extend([(x,y+rr*cos(2*pi*k/32),r+rr*sin(2*pi*k/32)) for k in range(32)])
  faces.extend([(k,(k+1)%32,192+(k+1)%32,192+k) for k in range(32)])
  faces.extend([(160+k,160+(k+1)%32,224+(k+1)%32,224+k) for k in range(32)])
  o=obj(f'wheel_{i:02}_{lr}_tire',verts,faces,rubber)
  for p in o.data.polygons:p.use_smooth=True
  outer=ctr+s*tw*.5
  rod(f'wheel_{i:02}_{lr}_rim',(outer-s*.025,y,r),(outer+s*.012,y,r),r*.57,silver,32)
  rod('Radnabe',(outer+s*.014,y,r),(outer+s*.045,y,r),r*.21,dark,20)
  for k in range(8):
   a0=2*pi*k/8
   rod('Radschraube',(outer+s*.016,y+r*.36*cos(a0),r+r*.36*sin(a0)),(outer+s*.037,y+r*.36*cos(a0),r+r*.36*sin(a0)),r*.037,chrome,8)
  # Tire tread bands around circumferential edges.
  for k in range(0):
   a0=k*2*pi/24
   # geometric tread block, small enough not to make silhouette jagged
   t=cube('Reifenprofil',(ctr,y+(r-.008)*cos(a0),r+(r-.008)*sin(a0)),(tw*.68,.03,.021),black)
   # move mesh around true wheel centroid, orientation follows tangential axis
   # tread already lies on tire; subdued details only
  pivot=bpy.data.objects.new(f'wheel_{i:02}_{lr}_PIVOT',None);C.objects.link(pivot);pivot.parent=ROOT;pivot.location=(ctr,y,r)
  for part in set(C.objects)-before-{pivot}:
   part.parent=pivot;part.matrix_parent_inverse=Matrix.Translation(Vector((-ctr,-y,-r)))
def arch(s,w,y,r,zbottom,paint):
 # quarter ring plate over wheel, separate fender arc with finite width
 x=s*(w/2+.005);vi=[]
 for rr in (r+0.035,r+.17):
  vi.extend([(x,y+rr*cos(pi*k/18),r+rr*sin(pi*k/18)) for k in range(19)])
 for k in range(18):skin('Radlauf',[(vi[k]),vi[k+1],vi[19+k+1],vi[19+k]],paint)
def bar(y,z,w,style='full'):
 cube('Blaulicht Sockel',(0,y,z-.025),(w,.29,.07),black,.025)
 cube('Blaulicht links',(-w*.32,y,z+.035),(w*.30,.27,.15),blue,.035)
 cube('Blaulicht rechts',(w*.32,y,z+.035),(w*.30,.27,.15),blue,.035)
 if style=='full':cube('Balken Mitte',(0,y,z+.035),(w*.34,.25,.13),ivory,.025)
 for s in (-1,1):
  for i in range(4):cube('LED Module',(s*w*.32+(i-1.5)*w*.055,y-.14,z+.035),(w*.04,.018,.045),bluehi)
def lights(y,w,z,front=True):
 sign=-1 if front else 1
 for s in (-1,1):
  cube('Leuchtengehäuse',(s*w*.37,y,z),(.34,.055,.23),dark,.04)
  cube('Abblendlicht' if front else 'Hecklicht',(s*w*.37,y+sign*.032,z+.025),(.26,.021,.12),white if front else tail,.025)
  cube('Blinker',(s*w*.37,y+sign*.033,z-.065),(.23,.021,.05),amber,.008)
def slash(s,w,y,z0,z1,span,paint=yellow):
 # geometrical diagonal double stripe, modelled from the reference family.
 h=z1-z0;shift=h*.48
 for i,(l,ww) in enumerate([(0,span),(span+.07,.055),(span+.18,.035)]):
  plane_side('Warnstreifen',s,w,[(y+l,z0),(y+l+ww,z0),(y+l+ww+shift,z1),(y+l+shift,z1)],paint,.012+i*.001)
def cab_truck(d,y0,y1,w,z0,top,kind,axle,r,paint=red,acc=yellow):
 length=y1-y0;mid=(y0+y1)/2;yf=y0
 # Low entry Econic cab versus upright MAN/Actros cab: separate roof, glazing, bumper.
 econic=kind=='econic';fz=1.38 if econic else 1.65
 cabbottom=max(z0,.62)
 cube('Kabine Unterteil',(0,mid,(cabbottom+fz)/2),(w,length,fz-cabbottom),paint,.105)
 # top glass casing and slightly narrower roof
 roofz=top-.12
 cube('Kabine Fensterrahmen',(0,mid+.045,(fz+roofz)/2),(w*.97,length-.12,roofz-fz),dark,.105)
 cube('Kabinen Dach',(0,mid,top-.10),(w,length,.20),ivory if econic else paint,.08)
 # broad windscreen, central split and subtle lower tint
 glassw=w*.85
 skin('Frontscheibe',[(-glassw/2,yf-.01,fz+.12),(glassw/2,yf-.01,fz+.12),(glassw/2,yf+.075,roofz-.13),(-glassw/2,yf+.075,roofz-.13)],glass)
 skin('Windschutzscheiben Reflex',[(-glassw*.35,yf+.013,fz+.23),(-glassw*.29,yf+.013,fz+.23),(-glassw*.05,yf+.070,roofz-.22),(-glassw*.13,yf+.070,roofz-.22)],glasslight)
 for x in (-glassw*.47,glassw*.47):rod('A-Saeule',(x,yf+.01,fz+.10),(x,yf+.075,roofz-.12),.043,black,8)
 for s in (-1,1):
  plane_side('Seitenfenster',s,w*.97,[(y0+.18,fz+.08),(y1-.21,fz+.08),(y1-.21,roofz-.12),(y0+.25,roofz-.12)],glass)
  plane_side('Fenster Teilung',s,w*.97,[(y0+length*.58,fz+.08),(y0+length*.61,fz+.08),(y0+length*.61,roofz-.12),(y0+length*.58,roofz-.12)],dark,.012)
  slash(s,w,y0+length*.43,cabbottom+.05,fz+.01,.23,acc)
  crest(s,w,y1-.42,fz-.22)
  cube('Tuergriff',(s*(w/2+.018),y1-.22,fz-.18),(.028,.16,.047),black,.01)
  cube('Trittstufe',(s*(w/2-.14),y0+.32,cabbottom-.11),(.27,.56,.11),silver,.015)
  rod('Spiegel Arm',(s*w*.47,y0+.22,roofz-.32),(s*(w/2+.22),y0-.02,roofz-.35),.035,black)
  cube('Spiegel Oberteil',(s*(w/2+.24),y0-.03,roofz-.40),(.15,.16,.34),black,.03)
  if econic:cube('Spiegel Unterteil',(s*(w/2+.24),y0-.04,roofz-.70),(.14,.15,.18),black,.02)
 # grille and bumper
 gz=fz-.42
 cube('Kuehlergrill',(0,y0-.035,gz),(w*.66,.075,.59),dark,.065)
 for j in range(6):cube('Kuehlergrill Lamelle',(0,y0-.079,gz-.22+j*.085),(w*.55,.025,.022),silver if j in (0,5) else black,.005)
 ring_logo('Markenlogo',y0-.095,gz,.205 if econic else .16,d['make'])
 cube('Stossfaenger',(0,y0-.027,cabbottom+.11),(w,.18,.27),ivory,.065)
 lights(y0-.12,w,cabbottom+.20,True)
 plate(d,y0-.129,cabbottom+.08,'front')
 label('FEUERWEHR Front','FEUERWEHR' if 'ITW' not in d['type'] else 'INTENSIVVERLEGUNG',(0,y0-.054,fz-.09),.235,w*.85,acc,'front')
 if econic:label('Wachenkennung',d['unit'],(-w*.34,y0+.006,roofz-.26),.34,.62,yellow,'front')
 for s in (-1,1):
  # roof blue lamps installed left and right
  cube('Dachblaulicht',(s*w*.34,y0+.35,top+.035),(.34,.42,.13),blue,.05)
  cube('Frontblitzer',(s*w*.32,y0-.109,gz+.12),(.12,.018,.05),bluehi,.008)
 # wipers, dark with angled arms
 rod('Scheibenwischer links',(-w*.33,y0-.018,fz+.13),(-w*.08,y0-.012,fz+.47),.019,dark,8)
 rod('Scheibenwischer rechts',(w*.35,y0-.018,fz+.13),(w*.06,y0-.012,fz+.48),.019,dark,8)
def shutters(s,w,y0,y1,z0,z1,n=3):
 gap=.055;step=(y1-y0)/n
 for i in range(n):
  a=y0+i*step+.035;b=y0+(i+1)*step-.035;c=(a+b)/2
  cube('Rollladen Rahmen',(s*(w/2+.009),c,(z0+z1)/2),(.045,b-a,z1-z0),dark,.012)
  cube('Rollladen Aluminium',(s*(w/2+.037),c,(z0+z1)/2),(.018,b-a-.045,z1-z0-.04),silver,.009)
  for j in range(1,int((z1-z0)/.084)):cube('Rollladen Lamelle',(s*(w/2+.051),c,z0+j*.084),(.012,b-a-.06,.011),dark)
  cube('Rollladen Griff',(s*(w/2+.065),c,z0+.1),(.025,min(.55,b-a-.11),.048),black,.009)
def boxbody(w,a,b,z0,z1,paint):
 cube('Aufbau',(0,(a+b)/2,(z0+z1)/2),(w,b-a,z1-z0),paint,.035)
 cube('Dachkante',(0,(a+b)/2,z1-.018),(w+.012,b-a+.012,.06),ivory,.015)
 for s in (-1,1):
  cube('Keder unten',(s*w/2,(a+b)/2,z0+.055),(.045,b-a,.055),silver,.008)
  cube('Konturreflex',(s*(w/2+.008),(a+b)/2,z1-.10),(.020,b-a-.13,.035),yellow,.003)
  for y in (a+.28,b-.28):cube('LED Umfeld',(s*(w/2+.028),y,z1-.22),(.027,.27,.075),white,.008)
def rear(d,w,y,z0,z1,m=red,lab='FEUERWEHR'):
 cube('Heckrahmen',(0,y-.01,(z0+z1)/2),(w,.05,z1-z0),m)
 lights(y+.04,w,z0+.2,False);plate(d,y+.07,z0+.14,'rear')
 label('Heck Feuerwehr',lab,(0,y+.024,z1-.19),.17,w*.85,yellow if m==red else red,'rear')
 for s in (-1,1):
  cube('Heckblitzer',(s*w*.40,y+.04,z1-.13),(.15,.025,.10),blue,.012)
def ladder(y0,y1,z,w,levels=4):
 for k in range(levels):
  a=y0+k*.20;b=y1-k*.13;ww=w*(1-k*.105);zz=z+k*.11
  for s in (-1,1):
   x=s*ww/2
   rod('Leiter Längsträger',(x,a,zz),(x,b,zz),.045,silver,8)
   rod('Leiter Obergurt',(x,a,zz+.14),(x,b,zz+.14),.033,silver,8)
  n=max(1,int((b-a)/.31))
  for j in range(n+1):
   y=a+(b-a)*j/n
   rod('Leiter Sprosse',(-ww/2,y,zz),(ww/2,y,zz),.023,silver,8)
   if j<n:
    y2=a+(b-a)*(j+1)/n
    for s in (-1,1):rod('Leiter Fachwerk',(s*ww/2,y,zz),(s*ww/2,y2,zz+.14),.018,silver,6)
def basket(y,z,w=1.35):
 cube('Rettungskorb Boden',(0,y,z),(w,.87,.10),silver,.03)
 for s in (-1,1):
  for yy in (y-.41,y+.41):rod('Korbpfosten',(s*w*.48,yy,z),(s*w*.48,yy,z+.59),.028,silver)
  rod('Korbgelaender',(s*w*.48,y-.41,z+.58),(s*w*.48,y+.41,z+.58),.032,silver)
 for yy in (y-.41,y+.41):
  rod('Korbquerrohr',(-w*.48,yy,z+.58),(w*.48,yy,z+.58),.032,silver)
def outriggers(w,y,z):
 for s in (-1,1):
  cube('Abstuetzkasten',(s*w*.46,y,z),(.32,.44,.28),silver,.025)
  cube('Stempel Warnrot',(s*w*.49,y,z-.16),(.20,.24,.14),red,.02)
exec(compile((R/'hlf_detail.py').read_text(encoding='utf-8'),str(R/'hlf_detail.py'),'exec'),globals())
exec(compile((R/'econic_cab.py').read_text(encoding='utf-8'),str(R/'econic_cab.py'),'exec'),globals())
exec(compile((R/'dlk_detail.py').read_text(encoding='utf-8'),str(R/'dlk_detail.py'),'exec'),globals())
def build_truck(d):
 if d['family']=='econic_dlk':return build_dlk_detail(d)
 if d['family']=='econic_hlf':return build_hlf_detail(d)
 L,W,H=d['size'];a=-L/2+.15;b=L/2-.08;family=d['family'];r=.48 if family in ('tgl_gw','tgm_itw') else .53
 econic=family.startswith('econic');faun=family=='faun_crane';cablen=2.45 if econic else (2.12 if family in ('tgl_gw','tgm_itw') else 2.45)
 c=a+cablen;top=min(H-.20,3.08 if econic else (2.7 if family in ('tgl_gw','tgm_itw') else 3.04))
 zbase=.83;front=ax=a+(1.42 if econic else 1.49)
 if family=='actros_tmb':axles=[a+1.35,a+2.78,a+7.25,a+8.8]
 elif faun:axles=[a+1.55,a+3.1,b-2.6,b-1.13]
 elif family in ('tgs_gtlf','tgs_wlf'):axles=[ax,min(ax+d['wb'],b-2.4),min(ax+d['wb']+1.35,b-.80)]
 else:axles=[ax,min(ax+d['wb'],b-1.0)]
 if faun:
  # Narrow low driver cab behind a wide bumper; independent rotating operator cabin.
  cube('Kran Fahrgestell',(0,(a+b)/2,.77),(W*.89,b-a,.67),red,.06)
  cab_truck(d,a,a+2.3,W*.94,.63,2.36,'faun',ax,r)
 else:
  cube('Fahrgestell Rahmen',(0,(a+b)/2,.68),(W*.62,b-a,.29),black,.025)
  cab_truck(d,a,c-.06,W*.97,.63,top,'econic' if econic else 'man',ax,r,itwyellow if family=='tgm_itw' else red,itwred if family=='tgm_itw' else yellow)
 for i,y in enumerate(axles):
  wheels(W,y,r,.34,i+1)
  for s in (-1,1):arch(s,W,y,r,.7,ivory)
  rod('Achse',(-W*.42,y,r),(W*.42,y,r),.076,dark)
 paint=itwyellow if family=='tgm_itw' else red
 if family=='econic_hlf':
  bodytop=H-.29;boxbody(W,c+.02,b,1.10,bodytop,red)
  # integrated separate crew compartment with door, window, grab bars
  endcrew=c+1.63
  for s in (-1,1):
   plane_side('Mannschaftsfenster',s,W,[(c+.28,2.05),(endcrew-.26,2.05),(endcrew-.26,bodytop-.35),(c+.28,bodytop-.35)],glass,.02)
   cube('Mannschaftstuer Rahmen',(s*(W/2+.021),(c+endcrew)/2,1.62),(.025,endcrew-c-.12,1.0),red,.02)
   cube('Mannschaftstuer Griff',(s*(W/2+.05),endcrew-.19,1.83),(.07,.15,.10),dark,.01)
   shutters(s,W,endcrew+.06,b-.08,1.34,bodytop-.17,3)
   side_text('Hannover Schrift','FEUERWEHR HANNOVER',s,W+.085,(c+endcrew)/2,1.75,.195,1.43,yellow)
   cube('Tritt Mannschaft',(s*W*.42,c+.65,.96),(.42,1.2,.15),silver,.01)
   slash(s,W,c+.13,1.13,1.76,.18)
  # top hose ladders and monitor assembly
  ladder(c+.3,b-.24,bodytop+.035,.72,1)
  rod('Löschmonitor',(0,b-1.18,bodytop+.04),(0,b-1.18,bodytop+.30),.075,silver)
  rod('Monitor Rohr',(0,b-1.18,bodytop+.30),(0,b-1.62,bodytop+.30),.065,red)
  rear(d,W,b,1.06,bodytop)
  cube('Heckrollladen',(0,b+.03,2.20),(W*.64,.04,1.55),silver)
  for i in range(18):cube('Heck Lamelle',(0,b+.056,1.45+i*.08),(W*.62,.016,.012),dark)
 elif family in ('tgs_gtlf','tgl_gw'):
  bodytop=H-.16;boxbody(W,c+.06,b,1.12,bodytop,red)
  for s in (-1,1):
   if family=='tgs_gtlf':
    shutters(s,W,c+.11,c+1.69,1.25,bodytop-.15,1);shutters(s,W,b-1.20,b-.06,1.25,bodytop-.15,1)
    side_text('Seiten Schrift','FEUERWEHR',s,W,(c+b)/2-.5,2.58,.25,2.3,yellow)
    side_text('Seiten Schrift','HANNOVER',s,W,(c+b)/2-.5,2.25,.25,2.3,yellow)
    slash(s,W,b-3.1,1.20,bodytop-.20,.45)
   else:
    shutters(s,W,c+.08,b-.06,1.30,bodytop-.17,3)
    side_text('GW Hoehe','GW-HÖHENRETTUNG',s,W,(c+b)/2,bodytop-.33,.17,b-c-.3,yellow)
  rear(d,W,b,1.12,bodytop)
  if family=='tgs_gtlf':
   for yy in (c+.35,b-1.15):
    rod('Wasserwerfer',(0,yy,bodytop),(0,yy,bodytop+.33),.095,silver)
    rod('Wasserwerfer Rohr',(0,yy,bodytop+.33),(0,yy-.42,bodytop+.33),.068,red)
 elif family=='tgm_itw':
  bodytop=H-.04;boxbody(W,c+.03,b,1.10,bodytop,itwyellow)
  for s in (-1,1):
   plane_side('ITW Rotstreifen',s,W,[(c+.04,1.45),(b-.04,1.45),(b-.04,2.02),(c+.04,2.02)],itwred)
   slash(s,W,(c+b)/2,1.13,2.37,.38,itwred)
   for yy in (c+.67,c+2.02):
    cube('ITW Fenster',(s*(W/2+.02),yy,2.53),(.035,.88,.53),glass,.06)
   side_text('ITW Hauptschrift','INTENSIVVERLEGUNGSDIENST',s,W,(c+b)/2,bodytop-.26,.18,b-c-.20,dark)
   side_text('ITW Niedersachsen','NIEDERSACHSEN',s,W,(c+b)/2,bodytop-.49,.17,b-c-.2,dark)
   side_text('Feuerwehr Hannover','FEUERWEHR HANNOVER',s,W,(c+b)/2-.5,1.73,.19,b-c-.3,yellow)
   crest(s,W,b-.55,2.46)
  rear(d,W,b,1.1,bodytop,itwyellow,'INTENSIVVERLEGUNG')
  cube('Ladebordwand',(0,b+.03,1.62),(W*.86,.085,1.15),silver,.03)
  cube('ITW Dach Klima',(0,c+.8,bodytop-.04),(1.2,.95,.16),ivory,.04)
 elif family=='econic_dlk':
  deck=1.64;boxbody(W,c+.04,b,1.03,deck,red)
  for s in (-1,1):
   shutters(s,W,c+.07,b-.05,1.10,deck-.05,3)
   side_text('Drehleiter Schrift','FEUERWEHR HANNOVER',s,W,(c+b)/2,1.11,.12,b-c-.15,yellow)
  for yy in (c+.8,b-1.08):outriggers(W,yy,.84)
  rod('Drehkranz',(0,b-1.65,deck),(0,b-1.65,deck+.48),.57,black,24)
  cube('Drehleiter Podest',(0,b-1.65,deck+.47),(1.4,1.52,.40),red,.04)
  zz=H-.59;ladder(a+.65,b-.38,zz,1.12,4);basket(a+.58,top-.23,1.63)
  rod('Aufrichtzylinder',(-.42,b-1.70,deck+.25),(-.42,b-3.15,zz),.10,silver)
  rear(d,W,b,1.0,deck)
 elif family=='actros_tmb':
  boxbody(W,c+.03,b,.99,1.82,red)
  for s in (-1,1):shutters(s,W,c+.12,b-.08,1.14,1.7,4);side_text('Bronto','BRONTO SKYLIFT',s,W,(c+b)/2,2.61,.24,3.8,ivory)
  for yy in (c+.9,b-1.2):outriggers(W,yy,.84)
  rod('Drehkranz',(0,b-1.8,1.83),(0,b-1.8,2.27),.58,black,24)
  # Bronto articulated nested box sections, rear pivot, front folded rescue cage
  cube('Bronto Hauptarm',(0,(a+1.25+b-1.2)/2,2.76),(1.03,b-1.2-(a+1.25),.65),red,.045)
  cube('Bronto Teleskop',(0,(a+.6+b-2.35)/2,3.17),(.73,b-2.35-(a+.6),.43),ivory,.035)
  cube('Bronto Gelenkarm',(0,a+2.15,3.47),(.52,3.0,.33),red,.03);basket(a+.66,2.89,1.74)
  rear(d,W,b,1.0,1.82)
 elif family=='faun_crane':
  for yy in (a+2.4,b-1.3):outriggers(W,yy,.91)
  rod('Kran Drehkranz',(0,b-2.9,1.04),(0,b-2.9,1.47),.79,black,32)
  cube('Kran Oberwagen',(0,b-3.0,1.84),(W*.85,2.9,.75),red,.09)
  cube('Kran Gegenwicht',(0,b-1.61,1.66),(W*.87,.75,.73),red,.06)
  cube('Kranführer Kabine',(-W*.33,b-3.92,2.17),(.72,1.28,1.25),red,.065)
  cube('Kranführer Glas',(-W*.33,b-4.58,2.34),(.60,.028,.76),glass,.03)
  cube('Kran Hauptausleger',(0,(a+.45+b-2.6)/2,2.70),(1.07,b-2.6-(a+.45),.70),red,.06)
  cube('Teleskopteile',(0,(a+.1+b-3.3)/2,3.06),(.76,b-3.3-(a+.1),.43),red,.04)
  for s in (-1,1):side_text('Tadano Faun','TADANO FAUN',s,1.07,(a+b)/2,2.73,.27,3.4,ivory)
  rod('Kran Seil',(0,a+.3,3.07),(0,a+.3,2.39),.035,dark)
  rod('Kran Haken',(0,a+.3,2.39),(0,a+.18,2.18),.092,dark)
  lights(b,W,.85,False);plate(d,b+.04,.75,'rear')
 elif family=='tgs_wlf':
  cube('AB Tragrahmen',(0,(c+b)/2,1.04),(W*.87,b-c,.19),black,.03)
  boxbody(W*.95,c+1.10,b,1.18,2.55,red)
  for s in (-1,1):
   shutters(s,W*.95,c+1.22,b-.07,1.35,2.42,3)
   side_text('WLF Schrift','FEUERWEHR HANNOVER',s,W*.95,(c+b)/2,2.44,.15,b-c-.4,yellow)
  rod('HIAB Kransaeule',(0,c+.66,1.09),(0,c+.66,2.6),.21,black,16)
  rod('HIAB Hauptarm',(0,c+.66,2.55),(0,c+2.1,3.11),.24,red,8)
  rod('HIAB Knickarm',(0,c+2.1,3.11),(0,c+3.8,2.66),.20,red,8)
  rod('HIAB Zylinder',(0,c+.71,2.08),(0,c+1.61,2.94),.09,silver)
  rear(d,W*.95,b,1.18,2.55)
 for s in (-1,1):
  ym=(a+b)/2;cube('Seitliche Positionsleuchte',(s*(W/2+.03),ym,.97),(.03,.11,.08),amber,.008)
  if family not in ('econic_hlf','tgm_itw','tgs_gtlf','faun_crane'):side_text('Aufbau Hersteller',d['builder'],s,W*.96,b-.45,1.88,.11,1.0,ivory)
def hull_van(n,sections,m):
 # longitudinal sections with 8-point chamfered cross sections (roof and shoulder)
 verts=[]
 for y,w,zlo,zshould,ztop,roofw in sections:
  a=w/2;rw=roofw/2;q=min(.13,a*.2)
  verts.extend([(-a+q,y,zlo),(a-q,y,zlo),(a,y,zlo+.10),(a,y,zshould),(rw,y,ztop),(-rw,y,ztop),(-a,y,zshould),(-a,y,zlo+.10)])
 faces=[tuple(reversed(range(8))),tuple(range((len(sections)-1)*8,len(sections)*8))]
 for j in range(len(sections)-1):faces.extend([(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for i in range(8)])
 return obj(n,verts,faces,m)
def build_van(d):
 L,W,H=d['size'];a=-L/2+.045;b=L/2-.045;fam=d['family'];rtw=fam.startswith('sprinter');passat=fam=='vw_passat';nissan=fam=='nissan_nv'
 r=.34 if rtw else (.305 if passat or nissan else .326);cabW=W*.86 if rtw else W
 hood=(.61 if passat else .68 if nissan else .62 if not rtw else .95)
 bodytop=H-(.26 if not rtw else .03);cabtop=2.34 if rtw else bodytop;low=.40 if not rtw else .62
 front=a+(.94 if rtw else .77);back=front+d['wb']
 if back>b-.55:back=b-.55
 y1=a+hood; y2=y1+(.58 if passat or rtw else .42);endcab=a+2.35 if rtw else b-.06
 high=cabtop-.09
 # tapered hood, slanted windshield and large side glazing
 hoodz=1.03 if not rtw else 1.22
 if passat:hoodz=.84
 sections=[(a,cabW*.91,low,hoodz-.16,hoodz,cabW*.80),(y1,cabW,low,hoodz,hoodz+.015,cabW*.86),(y2,cabW,low,high-.12,high,cabW*.84),(endcab,cabW,low,high-.12,high,cabW*.84)]
 hull_van('Fahrzeugkarosse Kabine',sections,red)
 # large slanted windshield bounded by narrower roof width
 skin('Windschutzscheibe',[(-cabW*.38,y1+.045,hoodz+.035),(cabW*.38,y1+.045,hoodz+.035),(cabW*.42,y2+.002,high-.005),(-cabW*.42,y2+.002,high-.005)],glass)
 for s in (-1,1):
  # Black side window with the front slant, not a generic box.
  plane_side('Fahrertuer Glas',s,cabW,[(y1+.08,hoodz+.11),(y2+.05,high-.16),(min(y2+.82,endcab-.15),high-.16),(min(y2+.82,endcab-.15),hoodz+.11)],glass)
  cube('Tuergriff',(s*(cabW/2+.012),min(y2+.79,endcab-.14),hoodz-.035),(.025,.15,.047),black,.008)
  rod('Spiegelstrebe',(s*(cabW/2-.03),y1+.15,hoodz+.16),(s*(cabW/2+.13),y1+.12,hoodz+.29),.02,black)
  cube('Seitenspiegel',(s*(cabW/2+.145),y1+.10,hoodz+.29),(.12,.15,.16 if not rtw else .27),black,.024)
  slash(s,cabW,y2-.09,low+.09,hoodz+.04,.20)
  crest(s,cabW,y2+.2,hoodz-.16)
  cube('Weisser Schweller',(s*(cabW/2-.04),(a+endcab)/2,low+.025),(.12,endcab-a,.13),ivory,.025)
  if not rtw and not fam.endswith('service'):
   for j,yy in enumerate([y2+1.12,y2+2.00]):
    if yy+.37<b-.11:
     plane_side('Fahrgastraum Glas',s,cabW,[(yy-.37,hoodz+.11),(yy+.37,hoodz+.11),(yy+.37,high-.16),(yy-.37,high-.16)],glass)
  if not rtw:
   side_text('Feuerwehr Schrift','FEUERWEHR HANNOVER',s,W,min(b-.65,y2+1.4),hoodz-.18,.13,2.1,yellow)
 # recognizable frontal grilles and scoped headlights
 gz=hoodz-.23
 cube('Frontgrill',(0,a-.013,gz),(cabW*.57,.035,.28 if rtw else .19),dark,.04)
 for j in range(3):cube('Grill Lamelle',(0,a-.037,gz-.07+j*.06),(cabW*.52,.012,.014),chrome,.002)
 ring_logo('Markenlogo',a-.045,gz,.118 if rtw else .082,d['make'])
 for s in (-1,1):
  x=s*cabW*.345
  # swept lamp shapes on the front plane
  skin('Scheinwerfer',[(x-s*.16,a-.012,hoodz-.18),(x+s*.17,a-.012,hoodz-.06),(x+s*.19,a-.012,hoodz-.26),(x-s*.13,a-.012,hoodz-.29)],white)
  cube('Blinker',(x,a-.02,hoodz-.28),(.21,.02,.025),amber,.003)
  cube('Frontblitzer',(s*cabW*.22,a-.045,gz+.06),(.10,.018,.035),bluehi,.004)
 cube('Stossfaenger',(0,a-.018,low+.12),(cabW*.98,.12,.19),ivory,.045)
 plate(d,a-.09,low+.11,'front')
 label('Front Schrift','RETTUNGSDIENST' if rtw else 'FEUERWEHR',(0,a-.025,hoodz-.045),.095,cabW*.52,yellow,'front')
 if rtw:
  bodya=endcab-.07; boxbody(W,bodya,b,.78,H-.055,red)
  for s in (-1,1):
   cube('RTW Unterteil weiss',(s*(W/2-.015),(bodya+b)/2,.86),(.08,b-bodya,.19),ivory,.018)
   plane_side('Patientenfenster',s,W,[(bodya+.28,2.06),(bodya+1.13,2.06),(bodya+1.13,2.67),(bodya+.28,2.67)],glass,.021)
   cube('Patiententuer Rand',(s*(W/2+.024),bodya+.20,1.7),(.026,.035,1.86),ivory,.003)
   cube('Patiententuer Griff',(s*(W/2+.043),bodya+1.28,1.66),(.075,.13,.055),black,.01)
   slash(s,W,bodya+1.06,.99,2.60,.40)
   side_text('Rettungsdienst Seitenschrift','FEUERWEHR',s,W,bodya+1.95,2.52,.22,1.8,yellow)
   side_text('Rettungsdienst Seitenschrift','HANNOVER',s,W,bodya+1.95,2.25,.22,1.8,yellow)
   side_text('Rettungsdienst Ruf','112',s,W,b-.42,1.56,.22,.85,yellow)
   crest(s,W,bodya+.35,1.56)
  rear(d,W,b,.82,H-.055,red,'RETTUNGSDIENST')
  for s in (-1,1):
   cube('Hecktuer Fenster',(s*W*.23,b+.033,2.18),(W*.30,.035,.66),glass,.04)
   cube('Hecktuer Falz',(s*.015,b+.04,1.70),(.025,.018,1.55),ivory)
  # Full integrated warning system at top cab/box interface
  bar(bodya-.13,H-.18,W*.88,'full')
  for yy in (bodya+.16,b-.15):
   for s in (-1,1):cube('Blaulicht Einbauecke',(s*W*.42,yy,H-.14),(.20,.23,.17),blue,.02)
 else:
  bar(y2+.24,high+.11,W*.76,'full')
  rear(d,W,b,low,high,red,'FEUERWEHR')
  if not fam.endswith('service'):cube('Heckscheibe',(0,b+.025,high-.33),(W*.76,.022,.45 if passat else .53),glass,.045)
  if 'elw' in fam:
   for x in (-.43,.43):rod('ELW Funkantenne',(x,b-1.2,high),(x,b-1.2,high+.23),.009,dark,8)
  if fam.endswith('service'):cube('Heck Werkzeugtuer Fuge',(0,b+.027,(low+high)/2),(.014,.02,high-low-.2),black)
 for i,yy in enumerate((front,back)):
  wheels(W,yy,r,.225 if not rtw else .27,i+1)
  for s in (-1,1):arch(s,W if yy==back else cabW,yy,r,.4,ivory)
exec(compile((R/'rtw_detail.py').read_text(encoding='utf-8'),str(R/'rtw_detail.py'),'exec'),globals())
exec(compile((R/'fleet_detail.py').read_text(encoding='utf-8'),str(R/'fleet_detail.py'),'exec'),globals())
def prep(d):
 global C,ROOT,COUNT
 C=bpy.data.collections.new(d['id']+' '+d['type']);bpy.context.scene.collection.children.link(C)
 ROOT=bpy.data.objects.new(d['id']+'_ROOT',None);C.objects.link(ROOT);ROOT.empty_display_size=.3
 ROOT['Funkrufname']='Florian Hannover '+d['id'].replace('-', '/',1);ROOT['Fahrgestell']=d['make']+' '+d['model'];ROOT['Aufbau']=d['builder'];ROOT['Quelle']=d['source'];ROOT['Zuordnung']=d['status'];ROOT['Massstatus']=d['dimension'];COUNT=0
 if d['family'].startswith('sprinter'):build_rtw_detail(d)
 elif d['family'].startswith(('vw_','nissan')):build_small_detail(d)
 elif d['family'].startswith('ab_'):build_ab(d)
 else:build_truck(d);truck_extras(d)
 # Resolve vector text to meshes for portability; named parts remain independently editable.
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 for o in list(C.objects):
  if o.type=='FONT':
   mm=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps);n=o.name;loc=o.location.copy();rot=o.rotation_euler.copy();sc=o.scale.copy()
   new=bpy.data.objects.new(n+' Mesh',mm);C.objects.link(new);new.parent=o.parent;new.matrix_parent_inverse=o.matrix_parent_inverse.copy();new.location=loc;new.rotation_euler=rot;new.scale=sc;bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.view_layer.update()
 # merge decorative pieces sharing names/material to keep drawcalls and files practical. Each individual wheel/tire, cabin and equipment retained.
 groups={}
 for o in list(C.objects):
  if o.type!='MESH' or o.parent!=ROOT:continue
  name=o.name.split('.')[0]
  if name.startswith('wheel_') or name in ('Aufbau','Fahrgestell Rahmen','Kabine Unterteil','Kabine Fensterrahmen','Fahrzeugkarosse Kabine','Drehkranz','Bronto Hauptarm'):continue
  key=(name,o.data.materials[0].name if len(o.data.materials) else '')
  groups.setdefault(key,[]).append(o)
 for key,oset in groups.items():
  if len(oset)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for o in oset:o.select_set(True)
  bpy.context.view_layer.objects.active=oset[0]
  bpy.ops.object.join()
 bpy.ops.object.select_all(action='DESELECT')
 for o in C.objects:o.select_set(True)
 bpy.context.view_layer.objects.active=ROOT
 ident=d['id'];path=R/'models'/f'{ident}.glb'
 if os.environ.get('HANNOVER_RAW_EXPORT')=='1':bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_materials='EXPORT',export_animations=False)
 tris=0;vs=[]
 for o in C.objects:
  if o.type=='MESH':
   o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles)
   for v in o.data.vertices:vs.append(o.matrix_world@v.co)
 bounds=[round(max(p[i] for p in vs)-min(p[i] for p in vs),3) for i in range(3)]
 print('MODEL',ident,d['family'],len(C.objects),'parts',tris,'triangles',bounds,flush=True)
 return C,ROOT,dict(id=ident,triangles=tris,parts=len(C.objects),bounds_xyz=bounds,bytes=path.stat().st_size if path.exists() else 0)
def camera_render(c,root,d):
 scene=bpy.context.scene
 # Hide other models for per-vehicle preview.
 for cl in scene.collection.children:
  if cl.name.startswith(('05-','06-')):cl.hide_render=(cl!=c)
 scene.render.engine='BLENDER_WORKBENCH'
 scene.display.shading.light='STUDIO';scene.display.shading.studio_light='paint.sl';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.display.shading.curvature_ridge_factor=1.35;scene.display.shading.curvature_valley_factor=1.05;scene.display.shading.show_specular_highlight=True;scene.display.shading.background_type='WORLD';scene.world.color=(.075,.085,.10)
 scene.render.resolution_x=660;scene.render.resolution_y=410;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
 if not scene.camera:
  camdata=bpy.data.cameras.new('Preview Camera');cam=bpy.data.objects.new('Preview Camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
 cam=scene.camera;L,W,H=d['size'];cam.location=(L*.72,-L*.94,H*.95+L*.30);target=Vector((0,0,H*.44));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=max(L*1.16,H*1.8)+1.1
 scene.render.filepath=str(R/'previews'/f'{d["id"]}.png');bpy.ops.render.render(write_still=True)
def main():
 (R/'models').mkdir(exist_ok=True);(R/'previews').mkdir(exist_ok=True)
 allmodels=[];reports=[];render=os.environ.get('HANNOVER_RENDER','0')=='1';only=os.environ.get('HANNOVER_ONLY','')
 for d in DATA:
  if d['id']=='05-83-01' or not d['family'] or (only and d['id'] not in only.split(',')):continue
  c,root,report=prep(d);allmodels.append((c,root,d));reports.append(report)
  if render:
   try:camera_render(c,root,d)
   except Exception as e:print('PREVIEW ERROR',e,flush=True)
 for i,(c,root,d) in enumerate(allmodels):
  c.hide_render=False;root.location=((i%5)*5.4,-(i//5)*15,0)
 # Remove preview camera from authoring file, keep all roots as separate collections.
 if bpy.context.scene.camera:bpy.data.objects.remove(bpy.context.scene.camera,do_unlink=True)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'FRW5-Fahrzeugmodelle.blend'),compress=True)
 (R/'build-report.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__':main()

