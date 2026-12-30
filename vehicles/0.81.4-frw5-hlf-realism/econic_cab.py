"""Original curved Econic high-roof cabin reconstruction from vehicle photographs.
Visible shape is modelled using lofts, curved fascia panels, a real wheel arch,
glazing and several distinct front fascia inserts. Inferred points, not CAD.
"""
def hlf_cab(d,a,c,W,top,axle,r):
 w=W*.97;half=w/2;length=c-a
 # Mesh sections with a round front corner and a subtle bowed front face.
 # x/y section profile runs clockwise around the cabin.
 def section(z,f,back,ww,corner=.22):
  p=[(-ww+corner,f+.015),(-ww+corner*.45,f+.035),(-ww+.035,f+corner*.52),(-ww,f+corner),
     (-ww,back-.08),(-ww+.08,back),(ww-.08,back),(ww,back-.08),(ww,f+corner),
     (ww-.035,f+corner*.52),(ww-corner*.45,f+.035),(ww-corner,f+.015),(ww*.47,f-.012),(0,f-.025),(-ww*.47,f-.012)]
  return [(x,y,z) for x,y in p]
 def loft(n,rings,m,cap=True):
  N=len(rings[0]);v=[p for ring in rings for p in ring];faces=[]
  for j in range(len(rings)-1):faces.extend([(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for i in range(N)])
  if cap:faces.extend([tuple(reversed(range(N))),tuple((len(rings)-1)*N+i for i in range(N))])
  o=obj(n,v,faces,m)
  for p in o.data.polygons:p.use_smooth=True
  return o
 # Body belt follows the actual low-entry cab; wheel aperture cut in the sides.
 belt=1.62;bottom=.62;roofbase=top-.23
 loft('Econic Kabine Metallträger',[section(.68,a+.025,c-.03,half-.16,.18),section(.85,a,c-.02,half-.005),section(belt-.035,a+.015,c,half-.005)],red)
 # Side arch relief: remove lower cab side faces below the wheel arch by replacing
 # the exterior strip with formed fender cheeks; the internal core is narrowed.
 # Red nose shell hides the wheel clearance behind the original rounded skin.
 # Main panoramic glazing has curved front corner panes instead of pasted rectangle.
 glassm=mat('Econic Glas tiefgrau','142228',.05,.14);seal=mat('Econic Gummidichtung','101416',0,.52)
 loft('Econic Panorama gewölbt',[section(belt+.015,a+.005,c-.035,half-.012,.24),section(2.42,a+.055,c-.045,half-.024,.23),section(roofbase-.05,a+.115,c-.06,half-.045,.22)],glassm)
 # Black thin border strips follow the window geometry. Upper painted roof crown
 # gently slopes from the larger base to a narrower, slightly set-back crown.
 loft('Econic Dachrahmen rot',[section(roofbase-.065,a+.095,c-.055,half-.030,.23),section(roofbase+.018,a+.11,c-.055,half-.024,.22)],red)
 loft('Econic Dachhaube gewölbt',[section(roofbase+.018,a+.11,c-.055,half-.024,.22),section(top-.10,a+.19,c-.14,half-.09,.25),section(top,a+.35,c-.29,half-.24,.26)],ivory)
 # Window pillars, rubber gasket and a shallow reflective edge.
 for s in (-1,1):
  x=s*(half-.19)
  rod('Econic A-Säule Profil',(x,a+.019,belt+.015),(x*.97,a+.135,roofbase-.055),.038,seal,12)
  rod('Econic Eckfenster Dichtung',(s*(half-.022),a+.28,belt),(s*(half-.055),a+.35,roofbase-.05),.018,seal,10)
  # Door frame lines and lower glass section specific to passenger side.
  for y in (a+.28,c-.17):
   rod('Econic Türfalz',(s*(half+.003),y,.70),(s*(half+.005),y,belt-.025),.010,seal,8)
  y=a+length*.57
  rod('Econic Fensterführung',(s*(half-.001),y,belt+.02),(s*(half-.035),y,roofbase-.055),.013,seal,8)
  cube('Econic Türgriff vertikal',(s*(half+.017),a+1.00,1.35),(.034,.076,.22),seal,.015)
  # Coordinate orientation: with front -Y, +X is driver's side.
  if s>0:
   # Wide upright diagonal Hannover warning strips, matching front photograph.
   for i,(l,ww) in enumerate([(0,.34),(.40,.062),(.51,.035)]):
    plane_side('Econic Hannover Schraffur',s,w,[(a+.38+l,.73),(a+.38+l+ww,.73),(a+.86+l+ww,belt-.03),(a+.86+l,belt-.03)],yellow,.014+i*.002)
  else:
   plane_side('Econic tiefe Beifahrer Falttür',s,w,[(a+.27,.73),(a+1.10,.73),(a+1.10,belt+.10),(a+.27,belt+.10)],glassm,.019)
   rod('Econic Falttür Teilung',(s*(half+.027),a+.68,.75),(s*(half+.027),a+.68,belt+.06),.019,seal,10)
   # yellow stripes on rear painted door surround
   plane_side('Econic Beifahrertür Reflex',s,w,[(a+1.17,.73),(a+1.33,.73),(a+1.62,belt-.02),(a+1.46,belt-.02)],yellow,.025)
  # Larger black A-pillar mirror arm assembly, with curved brackets and two housings.
  for zz in (2.24,2.77):
   rod('Econic Spiegel Gestänge',(s*(half-.01),a+.28,zz),(s*(half+.22),a+.14,zz),.024,seal,16)
  rod('Econic Spiegel Träger',(s*(half+.22),a+.14,2.24),(s*(half+.22),a+.14,2.77),.026,seal,16)
  for z,h in ((2.53,.32),(2.20,.20)):
   cube('Econic Spiegelgehäuse',(s*(half+.25),a+.14,z),(.15,.16,h),seal,.035)
   cube('Econic Spiegelfläche',(s*(half+.25),a+.228,z),(.105,.012,h-.07),glasslight,.015)
  # Rim of the actual red fender and wheel arch, dark inner flange.
  for rr,th,mt in ((r+.024,.035,seal),(r+.073,.082,red)):
   v=[]
   for radi in (rr,rr+th):
    for k in range(25):
     ang=pi*k/24
     v.append((s*(half+.014+(rr-r)*.10),axle+radi*cos(ang),r+radi*sin(ang)))
   obj('Econic Kotflügel Bogen',v,[(i,i+1,26+i,25+i) for i in range(24)],mt)
  side_text('Econic Wachenkennzeichen','5',s,w,c-.33,roofbase-.22,.36,.33,yellow)
  cube('Econic Seitenblinker',(s*(half+.045),axle-.23,1.22),(.021,.055,.05),amber,.009)
  cube('Econic Trittstufe',(s*(half-.10),a+.75,.62),(.22,.62,.08),silver,.015)
  cube('Econic Türlinie unten',(s*(half+.016),a+.77,.74),(.015,.91,.025),ivory,.004)
 # Bowed trapezoidal black grille with shaped perimeter and three perforated bars.
 # Image shows narrowing towards the lower fascia; build with curved polylines.
 def front_band(n,zlo,zhi,wlo,whi,depth,mt):
  N=20;verts=[]
  for z,wx in ((zlo,wlo),(zhi,whi)):
   for i in range(N+1):
    t=-1+2*i/N;x=wx*t;y=a-depth+.045*(abs(t)**2)
    zz=z+.045*(abs(t)**2) if z<1.17 else z
    verts.append((x,y,zz))
  return obj(n,verts,[(i,i+1,N+2+i,N+1+i) for i in range(N)],mt)
 grillemat=mat('Econic Graphit Kühlergrill','353b41',.25,.36)
 front_band('Econic Kühlergrill Grundform',.86,1.49,.78,1.02,.089,dark)
 for z0,z1,l,h in ((.90,1.03,.78,.85),(1.095,1.225,.89,.95),(1.29,1.435,.97,1.015)):
  front_band('Econic Kühlergrill Lamellenkörper',z0,z1,l,h,.107,grillemat)
  # Mesh pattern: small dark apertures on the gray molded grille, real geometry.
  verts=[];faces=[]
  for row in range(3):
   zz=z0+.033+row*.034;ww=l+(h-l)*(zz-z0)/(z1-z0)
   for i in range(-int(ww/.045)+1,int(ww/.045)):
    x=i*.045+(row%2)*.018
    if abs(x)+.016>ww:continue
    y=a-.112+.045*(abs(x)/ww)**2
    zz1=zz+(.045*(abs(x)/ww)**2 if zz<1.17 else 0)
    k=len(verts);verts += [(x+.016*cos(t*pi/3),y,zz1+.011*sin(t*pi/3)) for t in range(6)]
    faces.append(tuple(range(k,k+6)))
  obj('Econic Grill Lochstruktur',verts,faces,black)
 ring_logo('Mercedes Stern',a-.137,1.23,.205,'Mercedes-Benz')
 # White molded bumper front and lower side return; upper stripe/lighting fascia.
 loft('Econic Stoßfänger geformt',[section(.57,a-.055,a+.50,half-.12,.17),section(.64,a-.12,a+.60,half-.008,.21),section(.88,a-.10,a+.64,half+.003,.23),section(.91,a-.048,a+.65,half-.035,.20)],ivory)
 front_band('Econic FEUERWEHR Blende',1.485,1.64,.94,.98,.060,red)
 label('Front FEUERWEHR','FEUERWEHR',(0,a-.098,1.565),.215,1.65,yellow,'front')
 label('Windschutzscheiben Funkkennung',d['unit'],(-.82,a+.045,roofbase-.28),.41,.63,yellow,'front')
 # Actual lamp groups: two round lamps inside black trapezoid-shaped housing.
 for s in (-1,1):
  x=s*.98
  cube('Econic Scheinwerfer Einsatz',(x,a-.098,.76),(.215,.055,.285),seal,.038)
  for zz in (.72,.83):
   rod('Econic Leuchten Chromring',(x,a-.130,zz),(x,a-.151,zz),.063,chrome,24)
   rod('Econic Leuchten Linse',(x,a-.151,zz),(x,a-.162,zz),.048,white,24)
  for j in range(3):
   cube('Econic LED Tagfahrlicht',(x+(j-1)*.040,a-.141,.658),(.026,.011,.021),white,.004)
  cube('Econic Blinker Front Glas',(s*1.04,a-.007,1.54),(.24,.065,.092),ivory,.025)
  for xx in (s*.52,s*.58):
   cube('Econic Frontblitzer',(xx,a-.126,1.168),(.052,.014,.028),bluehi,.005)
  # Roof lamps embedded into the curved high-roof fairing.
  cube('Econic Dachblaulicht Keil',(s*.70,a+.47,top-.004),(.46,.51,.12),blue,.054)
  for j in range(5):cube('Econic Dachblitzer LED',(s*.70+(j-2)*.063,a+.225,top-.034),(.042,.014,.030),bluehi,.006)
 plate(d,a-.135,.685,'front')
 # Sculpted cap and tow coupling; correct placement left of the front plate.
 cube('Rotzler Windenabdeckung',(-.75,a-.20,.65),(.39,.30,.28),red,.077)
 rod('Winden Seilführung',(-.75,a-.35,.65),(-.75,a-.382,.65),.075,dark,20)
 # Separate blades and arms; lowered angle and larger wiper frame.
 for x,dx in ((-.79,.60),(.83,-.63)):
  rod('Econic Wischerarm',(x,a-.023,belt+.07),(x+dx,a-.014,belt+.29),.014,seal,12)
  rod('Econic Wischerblatt',(x+dx*.20,a-.032,belt+.115),(x+dx*.94,a-.019,belt+.365),.018,seal,12)
 rod('Econic Frontspiegel Halter',(0,a+.145,roofbase+.03),(0,a-.14,roofbase-.18),.022,seal,12)
 cube('Econic Frontspiegel',(0,a-.19,roofbase-.19),(.20,.13,.10),seal,.025)
