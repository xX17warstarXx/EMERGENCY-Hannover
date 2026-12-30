"""Original detailed HLF exterior. Imported by build_models.py after the common helpers.
References are to real-world vehicles; all geometry and markings are procedural.
"""
def rear_plane(n,y,coords,m):
 return skin(n,[(x,y,z) for x,z in coords[::-1]],m)

def rear_chevron(n,y,x0,x1,z0,z1,s):
 # Clip diagonal stripes to the actual silver/red warning panel.
 def clip(poly,axis,lim,keep):
  out=[]
  for a,b in zip(poly,poly[1:]+poly[:1]):
   inside=lambda p:(p[axis]>=lim if keep else p[axis]<=lim)
   ia,ib=inside(a),inside(b)
   if ia:out.append(a)
   if ia!=ib:
    t=(lim-a[axis])/(b[axis]-a[axis])
    out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
  return out
 rear_plane(n+' Basis',y,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],red)
 slope=s*.95
 for j in range(-10,14):
  q=z0+j*.32
  p=[(x0,q),(x1,q+slope*(x1-x0)),(x1,q+slope*(x1-x0)+.16),(x0,q+.16)]
  p=clip(clip(p,1,z0,True),1,z1,False)
  if len(p)>=3:rear_plane(n+' Reflex',y+.003,p,yellow)

def hlf_cab(d,a,c,W,top,axle,r):
 w=W*.97;mid=(a+c)/2;length=c-a;fz=1.48;roof=top-.12
 # Econic-specific low-floor shape: panoramic glass, white lightweight roof,
 # characteristic charcoal trapezoidal grille and white bumper.
 cube('Econic Unterkabine',(0,mid,1.10),(w,length,.76),red,.095)
 cube('Econic Panoramakabine',(0,mid+.045,(roof+fz)/2),(w*.985,length-.10,roof-fz),dark,.10)
 cube('Econic Dach',(0,mid,top-.10),(w,length-.02,.21),ivory,.10)
 cube('Leuchtrot Dachsaum',(0,mid,roof-.015),(w+.012,length-.03,.055),red,.025)
 # Broad glazing, slightly raked and bevelled corner panes.
 gw=w*.91
 skin('Econic Frontscheibe',[(-gw/2,a-.021,fz+.04),(gw/2,a-.021,fz+.04),(gw/2,a+.065,roof-.04),(-gw/2,a+.065,roof-.04)],glass)
 for s in (-1,1):
  rod('Econic A-Säule',(s*gw*.50,a-.026,fz+.03),(s*gw*.50,a+.062,roof-.04),.035,black,12)
 for s in (-1,1):
  plane_side('Econic Seitenverglasung',s,w*.985,[(a+.13,fz+.03),(c-.13,fz+.03),(c-.13,roof-.05),(a+.20,roof-.05)],glass,.013)
  plane_side('Econic Fensterteilung',s,w*.985,[(a+length*.57,fz+.03),(a+length*.60,fz+.03),(a+length*.60,roof-.05),(a+length*.57,roof-.05)],dark,.017)
  # Driver side painted door / passenger side full-height transit-style glass.
  if s>0:
   plane_side('Econic tiefgezogene Beifahrertür',s,w,[(a+.18,.73),(a+1.12,.73),(a+1.12,fz+.07),(a+.18,fz+.07)],glass,.021)
   plane_side('Beifahrertür Rahmen',s,w,[(a+.63,.73),(a+.67,.73),(a+.67,fz+.07),(a+.63,fz+.07)],dark,.024)
  else:
   slash(s,w,a+.24,.77,1.47,.35)
   cube('Fahrertür Griff',(s*(w/2+.028),a+.83,1.21),(.045,.065,.185),dark,.02)
  # Rear cab edge, fluorescent double slash and station designation.
  plane_side('Heckkabine Reflex',s,w,[(c-.19,.76),(c-.08,.76),(c-.08,roof-.05),(c-.19,roof-.05)],yellow,.016)
  side_text('Wachnummer Seitenscheibe',d['unit'][0],s,w*.985,c-.32,roof-.30,.34,.36,yellow)
  cube('Weiße Bodenlinie',(s*(w/2+.018),mid,.85),(.012,length-.14,.027),ivory)
  rod('Spiegelhalter',(s*w*.49,a+.30,roof-.37),(s*(w/2+.19),a+.15,roof-.37),.027,black,12)
  cube('Spiegel Hauptglas',(s*(w/2+.21),a+.11,roof-.49),(.13,.15,.32),black,.035)
  cube('Spiegel Nahbereich',(s*(w/2+.21),a+.11,roof-.74),(.13,.14,.17),black,.025)
  cube('Spiegelreflex',(s*(w/2+.28),a+.11,roof-.49),(.006,.105,.25),glasslight,.015)
  cube('Seitlicher Blinker',(s*(w/2+.026),axle-.25,1.24),(.018,.09,.047),amber,.009)
  crest(s,w,c-.48,1.18)
 # Trapezoidal grille and its lamellae; no generic rectangle grille.
 shape=[(-w*.39,.89),(w*.39,.89),(w*.46,1.44),(-w*.46,1.44)]
 skin('Econic Grill Form',[(x,a-.043,z) for x,z in shape],dark)
 for i in range(6):
  z=.94+i*.085;ww=w*(.78+(z-.89)*.22)
  cube('Econic Kühlergrill Spange',(0,a-.071,z),(ww,.040,.021),silver if i in (0,3,5) else black,.009)
 ring_logo('Mercedes Stern',a-.098,1.20,.207,'Mercedes-Benz')
 cube('Econic Frontschrift Blende',(0,a-.054,1.53),(w*.82,.045,.15),red,.014)
 label('Front FEUERWEHR','FEUERWEHR',(0,a-.081,1.53),.222,w*.74,yellow,'front')
 label('Windschutzscheiben Funkkennung',d['unit'],(-w*.32,a+.056,roof-.29),.39,.65,yellow,'front')
 cube('Econic Stoßfänger weiß',(0,a-.033,.74),(w,.18,.33),ivory,.075)
 for s in (-1,1):
  cube('Econic Scheinwerfer schwarzer Einsatz',(s*w*.40,a-.132,.78),(.235,.045,.27),dark,.037)
  for zz in (.73,.84):
   rod('Econic Rundscheinwerfer',(s*w*.40,a-.157,zz),(s*w*.40,a-.173,zz),.064,chrome,20)
   rod('Econic Scheinwerfer Glas',(s*w*.40,a-.174,zz),(s*w*.40,a-.180,zz),.047,white,20)
  cube('Econic Tagfahrlicht',(s*w*.40,a-.18,.66),(.14,.013,.024),white,.008)
  cube('Econic Front Positionslicht',(s*w*.42,a-.074,1.53),(.26,.022,.063),white,.018)
  cube('Front LED blau',(s*w*.27,a-.092,1.30),(.12,.018,.041),bluehi,.008)
  cube('Econic Dachblaulicht flach',(s*w*.35,a+.48,top+.015),(.42,.52,.14),blue,.060)
  for j in range(4):cube('Dachblaulicht LED',(s*w*.35+(j-1.5)*.064,a+.229,top+.015),(.042,.014,.032),bluehi,.006)
 plate(d,a-.133,.68,'front')
 # Front winch housing and tow coupling distinctive on the actual HLF.
 cube('Rotzler Windenabdeckung',(-w*.30,a-.16,.66),(.37,.32,.27),red,.065)
 rod('Winden Seilführung',(-w*.30,a-.328,.64),(-w*.30,a-.36,.64),.095,dark,16)
 rod('Scheibenwischer links',(-w*.39,a-.029,fz+.07),(-w*.08,a-.018,fz+.35),.017,dark,10)
 rod('Scheibenwischer rechts',(w*.36,a-.029,fz+.07),(w*.04,a-.017,fz+.31),.017,dark,10)
 # Camera above the panoramic windscreen.
 rod('Frontspiegel Halter',(0,a+.04,roof+.01),(0,a-.18,roof-.12),.022,black,10)
 cube('Frontspiegel',(0,a-.20,roof-.15),(.20,.11,.08),black,.022)

def build_hlf_detail(d):
 L,W,H=d['size'];a=-L/2+.23;b=L/2-.80;c=a+2.42;roof=H-.38;cabtop=3.33
 r=.52;front=a+1.50;back=front+d['wb']
 cube('HLF Leiterrahmen',(0,(a+b)/2,.67),(W*.60,b-a,.28),black,.035)
 hlf_cab(d,a,c,W,cabtop,front,r)
 # Narrow division between cab and independent AluFire AF3 crew compartment.
 crew0=c+.10;crew1=crew0+1.82;sh0=crew1+.025
 boxbody(W,crew0,b,1.06,roof,red)
 cube('Mannschaftsraum Dach weiß',(0,(crew0+crew1)/2,roof+.015),(W-.025,crew1-crew0,.09),ivory,.028)
 for s in (-1,1):
  cube('Lüftungsschacht',(s*(W/2+.023),crew0+.10,2.52),(.05,.16,1.50),silver,.01)
  for i in range(4):cube('Lüftung Lamelle',(s*(W/2+.049),crew0+.10,3.10-i*.095),(.015,.10,.045),dark,.004)
  cube('Mannschaftstür Rahmen',(s*(W/2+.017),(crew0+crew1)/2,2.19),(.036,1.21,2.15),red,.045)
  cube('Mannschaftsfenster Dichtung',(s*(W/2+.040),crew0+.98,2.60),(.033,.71,.75),dark,.06)
  cube('Mannschaftsfenster Glas',(s*(W/2+.058),crew0+.98,2.60),(.018,.61,.65),glass,.05)
  cube('Mannschaftstür Griff',(s*(W/2+.052),crew0+1.43,1.88),(.037,.135,.06),black,.015)
  cube('Mannschaftstür Tritt',(s*(W/2-.055),crew0+.95,.95),(.25,1.16,.11),silver,.018)
  crest(s,W,crew0+.35,1.80)
  side_text('Magirus-Lohr Schrift','MAGIRUS LOHR',s,W+.06,crew0+.94,1.19,.075,1.04,ivory)
  # Distinct AF3 shutter compartments, lower red skirts and aluminum strips.
  shutters(s,W,sh0,b-.08,1.38,roof-.17,3)
  for y in (crew0+.11,crew1+.05,b-.10):
   cube('AluFire Eckprofil',(s*(W/2+.032),y,(1.08+roof)/2),(.026,.037,roof-1.08),silver,.006)
  cube('Reflex Kontur unten',(s*(W/2+.026),(crew0+b)/2,1.10),(.018,b-crew0-.10,.026),ivory)
  cube('Roter Geräteraum Untergurt',(s*(W/2-.03),(sh0+b)/2,1.12),(.08,b-sh0,.22),red,.016)
  # Markings sit flush above the shutter lamellae, not under them.
  side_text('FEUERWEHR Seitenschrift','FEUERWEHR',s,W+.145,sh0+.64,2.81,.23,1.21,yellow)
  side_text('HANNOVER Seitenschrift','HANNOVER',s,W+.145,sh0+.64,2.55,.23,1.21,yellow)
  span=.35;ys=sh0+.88;zz=1.10;zt=roof-.18;shift=.95
  for i,(off,width) in enumerate(((0,span),(.43,.066),(.54,.034))):
   plane_side('AF3 Reflex diagonal',s,W,[(ys+off,zz),(ys+off+width,zz),(ys+off+width+shift,zt),(ys+off+shift,zt)],yellow,.078+i*.001)
  text=side_text('112 Heckgeräteraum','112',s,W+.15,b-.66,2.55,.44,1.05,yellow)
  if text:text.rotation_euler=(text.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-38*s),3,'Z')).to_euler()
  for y in (sh0+.30,b-.35):cube('Umfeldlicht',(s*(W/2+.035),y,roof-.12),(.025,.25,.058),white,.012)
 # Correct two axles and exact 4.20 m wheelbase, independent pivot nodes.
 for i,y in enumerate((front,back),1):
  wheels(W,y,r,.34,i)
  for s in (-1,1):arch(s,W,y,r,.72,red)
  rod('Achse',(-W*.42,y,r),(W*.42,y,r),.076,dark)
 # Rear profile with vertical chevrons, silver center shutter & round lamps.
 cube('Heck Abschlussprofil',(0,b+.010,(1.04+roof)/2),(W,.07,roof-1.04),silver,.018)
 cube('Heckrollladen Rahmen',(0,b+.052,2.23),(W*.64,.045,2.06),dark,.012)
 cube('Heckrollladen Aluminium',(0,b+.078,2.23),(W*.60,.022,2.0),silver,.008)
 for i in range(23):cube('Heckrollladen Lamellen',(0,b+.092,1.27+i*.082),(W*.58,.010,.009),dark)
 for s in (-1,1):
  lo,hi=sorted((s*W*.33,s*W*.49))
  rear_chevron('Heckwarnmarkierung',b+.060,lo,hi,1.12,roof-.10,s)
  for j,(zz,m) in enumerate(((1.04,tail),(1.18,amber),(1.32,white),(roof-.13,tail),(roof-.28,amber))):
   x=s*W*.49
   rod('Heck Rundlicht',(x,b+.076,zz),(x,b+.122,zz),.047,m,16)
  cube('Heck Eckblaulicht',(s*W*.42,b-.055,roof+.035),(.20,.18,.15),blue,.035)
 label('FEUERWEHR Heck','FEUERWEHR',(0,b+.107,roof-.43),.20,W*.58,yellow,'rear')
 label('HANNOVER Heck','HANNOVER',(0,b+.108,roof-.66),.20,W*.58,yellow,'rear')
 plate(d,b+.09,.95,'rear')
 cube('Heck Stoßfänger',(0,b+.055,.76),(W,.18,.18),black,.015)
 # One-person hose reel, cart and high-visibility wound hose independent geometry.
 reel_y=b+.43;reel_z=.60
 rod('Haspel Achse',(-.54,reel_y,reel_z),(.54,reel_y,reel_z),.048,silver,16)
 rod('Haspel Schlauchkern',(-.32,reel_y,reel_z),(.32,reel_y,reel_z),.315,yellow,32)
 for j in range(12):
  x=-.31+j*.056
  rod('Haspel Schlauchwindung',(x-.024,reel_y,reel_z),(x+.024,reel_y,reel_z),.335,yellow,32)
 for s in (-1,1):
  rod('Haspel Laufrad',(s*.47-.07,reel_y,reel_z),(s*.47+.07,reel_y,reel_z),.305,rubber,32)
  rod('Haspel Felge',(s*.47-.076,reel_y,reel_z),(s*.47+.076,reel_y,reel_z),.218,ivory,24)
  rod('Haspel Rahmen',(s*.40,reel_y,reel_z),(s*.36,b+.10,1.59),.031,silver,12)
  rod('Haspel Bügel',(s*.36,b+.10,1.59),(s*.36,reel_y,1.70),.029,silver,12)
 rod('Haspel Griff',(-.36,reel_y,1.70),(.36,reel_y,1.70),.028,silver,12)
 # Twin ladder racks: distinct from a single decorative roof ladder.
 for offset in (-.71,.71):
  before=set(C.objects)
  ladder(crew1-.25,b-.14,roof+.055,.58,2)
  for o in set(C.objects)-before:o.location.x+=offset
  for yy in (crew1,b-.32):cube('Leiterentnahmehilfe',(offset,yy,roof+.035),(.66,.27,.12),silver,.015)
 cube('Dach Gerätekasten',(0,crew1+.45,roof+.09),(.70,1.08,.16),silver,.025)
 rod('Lichtmast Grundkörper',(0,b-.90,roof),(0,b-.90,roof+.25),.071,dark,12)
 cube('Lichtmast LED',(0,b-.90,roof+.25),(.40,.16,.13),white,.02)
 label('Dach Kennzeichen',d['plate'],(0,crew0+.8,roof+.079),.21,1.45,black,'roof')
