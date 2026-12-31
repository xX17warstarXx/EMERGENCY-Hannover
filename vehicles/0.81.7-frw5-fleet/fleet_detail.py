"""Original model geometry for Hannover fleet; real vehicle family features, no external donor assets."""
# A rounded longitudinal cross-section shell. Shape profiles specify height and widths at every
# cross section; each ring has chamfer bands rather than a single slab.
def profile_shell(name, rows, material):
    vs=[];n=16
    for y,w,lo,should,top,rw in rows:
        a=w/2;rw=rw/2;h=should-lo;t=top-should
        coords=[(-a*.75,lo),(a*.75,lo),(a*.92,lo+.045),(a,lo+.12),
                (a,lo+h*.55),(a*.985,should-.035),(a*.94,should+.12*t),
                (rw,top-.045),(rw*.80,top),(-rw*.80,top),(-rw,top-.045),
                (-a*.94,should+.12*t),(-a*.985,should-.035),(-a,lo+h*.55),
                (-a,lo+.12),(-a*.92,lo+.045)]
        vs.extend((x,y,z) for x,z in coords)
    fs=[tuple(reversed(range(n)))];fs += [(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(rows)-1) for k in range(n)]
    fs.append(tuple((len(rows)-1)*n+k for k in range(n)))
    o=obj(name,vs,fs,material)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o

def polygon_outline(name,pts,material,th=.009):
    for p,q in zip(pts,pts[1:]+pts[:1]):rod(name,p,q,th,material,8)
def wheel_well(shell,ys,r,low,width):
    # Boolean actual wheel apertures, rather than tires buried in a slab of bodywork.
    for y in ys:
        tool=rod('TEMP wheel aperture',(-width,y,r),(width,y,r),r+.065,dark,48)
        bpy.context.view_layer.objects.active=shell
        mod=shell.modifiers.new('Radhaus','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
        try:bpy.ops.object.modifier_apply(modifier=mod.name)
        except RuntimeError:shell.modifiers.remove(mod)
        bpy.data.objects.remove(tool,do_unlink=True)

def build_small_detail(d):
    L,W,H=d['size'];a=-L/2+.065;b=L/2-.06;fam=d['family'];car=fam=='vw_passat';nv=fam=='nissan_nv';t6='t6' in fam
    nef=fam.endswith('nef');elw=fam.endswith('elw');service=fam.endswith('service');r=.32 if car else .33
    front=a+(.89 if car else .78);back=min(b-.62,front+d['wb']);low=.30 if car else .36
    high=H-(.18 if car else (.35 if elw else .18));hood=.85 if car else (1.01 if nv else 1.06)
    hoodend=a+(.99 if car else .64);glassend=hoodend+(.79 if car else (.62 if nv else .49))
    shoulder=hood+.035;rw=W*.84
    # Different upper body, hood and tail for estate, MPV and Transporter families.
    rows=[(a,W*.86,low+.09,hood-.13,hood-.07,W*.77),(a+.10,W*.97,low+.035,hood-.045,hood,W*.80),
          (a+.28,W,low,hood,hood+.015,W*.83),(hoodend,W,low,shoulder,hood+.035,W*.86),
          ((hoodend+glassend)/2,W,low,shoulder,(hood+high)/2,rw),(glassend,W,low,shoulder,high-.035,rw),
          (glassend+.22,W,low,shoulder,high,rw),(b-.32,W*.99,low,shoulder,high-.02,rw*.99),
          (b-.08,W*.96,low+.05,shoulder,high-(.12 if car else .055),rw*.93),(b,W*.90,low+.09,shoulder-.04,high-(.22 if car else .13),rw*.86)]
    shell=profile_shell('Karosserie gerundete Schale',rows,red);wheel_well(shell,[front,back],r,low,W)
    # Belt-line trim and individually shaped windows, inset edges, pillars.
    frontwin=[(-W*.39,hoodend+.025,hood+.055),(W*.39,hoodend+.025,hood+.055),(W*.39,glassend-.035,high-.074),(-W*.39,glassend-.035,high-.074)]
    skin('Windschutzscheibe',frontwin,glass);polygon_outline('Windschutzscheibe Dichtung',frontwin,dark,.018)
    for s in (-1,1):
        x=s*(W*.465+.009)
        # glass lies close to sloped upper body; avoid broad floating plates
        def win(n,y0,y1,z0,z1,slant=0):
            p=[(x,y0,z0),(x,y1,z0),(s*W*.43,y1-.025,z1),(s*W*.43,y0+slant,z1)]
            skin(n,p,glass);polygon_outline(n+' Rahmen',p,dark,.014)
        z0=hood+.065;z1=high-.105
        doorend=min(glassend+.86,b-1.42)
        win('Vordere Seitenscheibe',hoodend+.17,doorend,z0,z1,glassend-hoodend-.09)
        if not service:
            win('Hintere Seitenscheibe',doorend+.09,min(doorend+.99,b-.38),z0,z1,.06)
            if b-doorend>1.45:win('Fond Seitenscheibe',doorend+1.06,b-.23,z0,z1-.035,.04)
        for y in [doorend+.04, b-.18]:
            rod('Türspalt',(s*W*.493,y,low+.13),(s*W*.493,y,shoulder-.015),.006,dark)
        for y in [doorend-.17,min(doorend+.75,b-.27)]:
            cube('Türgriffmulde',(s*W*.50,y,hood-.075),(.028,.17,.066),dark,.018);cube('Türgriff',(s*W*.518,y,hood-.075),(.022,.137,.03),black,.009)
        for y in [front,back]:
            for i in range(24):
                t=i*pi/24;t1=(i+1)*pi/24
                ps=[(y+(r+.073)*cos(t),r+(r+.073)*sin(t)),(y+(r+.073)*cos(t1),r+(r+.073)*sin(t1)),(y+(r+.116)*cos(t1),r+(r+.116)*sin(t1)),(y+(r+.116)*cos(t),r+(r+.116)*sin(t))]
                if min(z for yy,z in ps)>low:plane_side('Radlaufkante',s,W*.99,ps,black,.009)
        cube('Schweller schwarz',(s*W*.469,(front+back)/2,low+.025),(.095,back-front-.88,.10),black,.025)
        rod('Spiegelarm',(s*W*.47,hoodend+.28,z0+.1),(s*(W/2+.12),hoodend+.23,z0+.19),.025,black,12)
        cube('Spiegel Gehäuse',(s*(W/2+.145),hoodend+.23,z0+.22),(.16,.18,.19 if not car else .12),black,.045)
        cube('Spiegel Glas',(s*(W/2+.145),hoodend+.33,z0+.22),(.115,.015,.12 if not car else .07),glasslight,.018)
        # Reflective Hanover striping, avoid tire apertures.
        zlow=low+.27;zhigh=min(hood-.04,zlow+.36);yy=glassend+.13
        slash(s,W,yy,zlow,zhigh,.19)
        plane_side('Reflexkontur Schweller',s,W,[(front+.48,low+.12),(back-.46,low+.12),(back-.46,low+.17),(front+.48,low+.17)],yellow,.009)
        side_text('Feuerwehr Hannover','FEUERWEHR HANNOVER',s,W,min(b-.68,doorend+.39),hood-.21,.14,min(2.05,b-doorend+.4),yellow)
        crest(s,W,glassend+.25,hood-.13)
        side_text('Funkrufkennung',d['id'].replace('-', '/',1),s,W,b-.40,hood-.18,.095,.64,ivory)
    # Vehicle-specific front treatments, with layered lens pods and grille.
    gwidth=W*(.64 if t6 or car else .54 if not nv else .46)
    gz=hood-.22;gy=a-.021
    cube('Kühlergrill Kontur',(0,gy,gz),(gwidth,.045,.23 if nv else .28),chrome,.048)
    cube('Kühlergrill Einsatz',(0,gy-.029,gz),(gwidth-.045,.035,.20 if nv else .24),dark,.039)
    count=1 if nv else (3 if t6 else 4 if car else 2)
    for j in range(count):
        z=gz-.085+(.17/(max(count-1,1)))*j
        cube('Grill horizontale Strebe',(0,gy-.055,z),(gwidth-.08,.018,.02),chrome,.006)
    ring_logo('Hersteller Emblem',gy-.067,gz+.01,.079 if car else .092,d['make'])
    for s in (-1,1):
        xx=s*W*.36;le=hood-.12
        if nv:shape=[(s*W*.25,gy-.008,le+.055),(s*W*.43,gy+.07,le+.14),(s*W*.46,gy+.12,le-.10),(s*W*.29,gy-.008,le-.13)]
        elif t6:shape=[(s*W*.28,gy-.008,le+.035),(s*W*.46,gy+.045,le+.07),(s*W*.455,gy+.07,le-.088),(s*W*.285,gy-.008,le-.075)]
        else:shape=[(s*W*.27,gy-.008,le-.025),(s*W*.45,gy+.05,le+.07),(s*W*.45,gy+.07,le-.105),(s*W*.28,gy-.008,le-.12)]
        skin('Scheinwerfer Klarglas',shape,glasslight);polygon_outline('Scheinwerfer Fassung',shape,chrome,.011)
        for z,dx in [(le-.015,.035),(le-.035,-.065)]:
            rod('Projektor',(xx+s*dx,gy-.018,z),(xx+s*dx,gy-.04,z),.045 if not car else .036,white,22)
        p0=shape[3];p1=shape[2];rod('LED Tagfahrlicht',(p0[0],p0[1]-.017,p0[2]+.018),(p1[0],p1[1]-.017,p1[2]+.018),.009,white,12)
        cube('Nebelscheinwerfer Fassung',(s*W*.35,a-.035,low+.13),(.23,.075,.105),black,.022)
        rod('Nebelscheinwerfer',(s*W*.35,a-.078,low+.13),(s*W*.35,a-.09,low+.13),.04,white,20)
        cube('Frontblitzer',(s*W*.21,a-.061,gz+.06),(.115,.025,.048),bluehi,.008)
    cube('Stoßfänger',(0,a+.012,low+.085),(W*.96,.17,.20),ivory,.055)
    cube('Lufteinlass unten',(0,a-.087,low+.105),(W*.48,.035,.095),dark,.022)
    plate(d,a-.10,low+.08,'front')
    label('Front Feuerwehr Schrift','NOTARZT' if nef else 'FEUERWEHR',(0,hoodend-.22,hood+.052),.15,W*.70,yellow,'roof')
    for s in (-1,1):
        rod('Scheibenwischer',(s*W*.32,hoodend+.03,hood+.075),(s*W*.07,hoodend+.25,hood+.20),.012,black,10)
    # Tailgate shape; window fits actual rear face, dynamic rear lamps separate.
    cube('Heckstoßfänger',(0,b+.015,low+.10),(W*.97,.16,.22),black,.05)
    if not service:
        cube('Heckscheibe Dichtung',(0,b-.035,(hood+high)/2),(W*.75,.04,max(.29,high-hood-.19)),dark,.045)
        cube('Heckscheibe',(0,b-.008,(hood+high)/2),(W*.70,.026,max(.25,high-hood-.24)),glass,.047)
        rod('Heckwischer',(-W*.22,b+.015,hood+.13),(W*.15,b+.015,hood+.18),.011,dark)
    for s in (-1,1):
        zz=hood-.015 if car else hood+.08;hh=.22 if car else .44
        cube('Heckleuchte Gehäuse',(s*W*.415,b+.018,zz),(.21,.08,hh),dark,.045)
        cube('Heckleuchte Rot',(s*W*.415,b+.062,zz),(.16,.022,hh*.64),tail,.022)
        cube('Heckleuchte Weiss',(s*W*.415,b+.076,zz-hh*.35),(.15,.021,hh*.14),white,.012)
        for i in range(3):cube('Hecklicht Lichtleiter',(s*W*.415,b+.079,zz+(i-1)*hh*.16),(.12,.012,.014),itwred)
    plate(d,b+.075,low+.24,'rear')
    label('Heckschrift','NOTARZT' if nef else 'FEUERWEHR',(0,b+.032,hood-.16),.14,W*.67,yellow,'rear')
    if elw:
        cube('ELW Dachaufbau',(0,glassend+.48,high+.075),(W*.86,1.12,.18),ivory,.06)
        for x in (-.41,.4):
            rod('Funkantenne',(x,b-1.14,high),(x,b-1.17,H+.13),.008,dark,10)
        cube('ELW Funkhaube',(0,b-.68,high+.07),(.39,.46,.13),ivory,.033)
    bar(glassend+.18,high+.13,W*.80,'full')
    if nef:
        label('NOTARZT Dach','NOTARZT',(0,glassend+1.10,high+.012),.32,W*.85,ivory,'roof')
        for s in (-1,1):side_text('NEF NOTARZT','NOTARZT',s,W,doorend+.34,hood-.075,.17,1.26,yellow)
    if service:
        for s in (-1,1):side_text('GW Service','KFZ-SERVICE',s,W,doorend+.49,high-.27,.17,1.52,yellow)
    if nv:label('e-NV200 Heck','e-NV200',(W*.24,b+.04,hood-.28),.08,.38,chrome,'rear')
    for i,y in enumerate((front,back),1):wheels(W,y,r,.215,i)
    cube('Unterboden',(0,(front+back)/2,low+.01),(W*.65,back-front-.17,.13),dark,.02)

_old_cab_truck=cab_truck
def cab_truck(d,y0,y1,w,z0,top,kind,axle,r,paint=red,acc=yellow):
    # Real chassis distinguish MAN TGS/TGL/TGM, Actros MP2 and low FAUN carrier.
    f=d['family']; length=y1-y0; isfaun=kind=='faun'; actros=f=='actros_tmb'
    zbase=.61 if not isfaun else .53;fz=top-(.98 if not isfaun else .79);roofz=top-.12
    nose=y0;end=y1
    # Rounded cabin profile: upper glass frame, rounded roof, sloping windscreen face.
    rows=[(nose,w*.87,zbase+.10,fz-.19,fz+.04,w*.78),
          (nose+.08,w*.96,zbase+.04,fz+.055,roofz-.13,w*.87),
          (nose+.22,w,zbase,fz+.06,top-.035,w*.90),
          (nose+.44,w,zbase,fz+.07,top,w*.91),
          (end-.16,w,zbase,fz+.065,top-.018,w*.91),(end,w*.94,zbase+.04,fz+.02,top-.09,w*.84)]
    shell=profile_shell('LKW Kabine gewölbt',rows,paint);wheel_well(shell,[axle],r,zbase,w)
    # Windshield with real sloped plane, front panel and brand-specific grille.
    vs=[(-w*.39,nose+.072,fz+.07),(w*.39,nose+.072,fz+.07),(w*.414,nose+.214,roofz-.07),(-w*.414,nose+.214,roofz-.07)]
    skin('LKW Frontscheibe',vs,glass);polygon_outline('LKW Scheibendichtung',vs,dark,.023)
    for s in (-1,1):
        x=s*w*.47
        pts=[(x,nose+.28,fz+.14),(x,end-.20,fz+.14),(s*w*.45,end-.23,roofz-.065),(s*w*.45,nose+.38,roofz-.065)]
        skin('LKW Seitenscheibe',pts,glass);polygon_outline('LKW Seitenscheibe Dichtung',pts,black,.021)
        rod('Fenster Teilsteg',(s*w*.475,nose+length*.63,fz+.13),(s*w*.449,nose+length*.63,roofz-.07),.022,dark)
        rod('Türfalz',(s*w*.50,end-.15,zbase+.14),(s*w*.50,end-.15,fz-.015),.007,dark)
        cube('Türgriff',(s*w*.506,end-.30,fz-.13),(.035,.18,.075),black,.015)
        for zz in (zbase-.12,zbase+.06):
            cube('Zugang Tritt Lochblech',(s*w*.43,nose+.31,zz),(.30,.54,.065),silver,.019)
        slash(s,w,nose+length*.47,zbase+.32,fz-.06,.24,acc)
        crest(s,w,end-.36,fz-.18)
        rod('Spiegelbügel',(s*w*.45,nose+.26,roofz-.18),(s*(w*.5+.22),nose+.015,roofz-.24),.036,black,16)
        cube('Spiegelgehäuse',(s*(w*.5+.23),nose,roofz-.36),(.19,.21,.42),black,.042)
        cube('Spiegelglas',(s*(w*.5+.23),nose+.118,roofz-.36),(.145,.015,.35),glasslight,.023)
        cube('Weitwinkelspiegel',(s*(w*.5+.23),nose+.025,roofz-.66),(.15,.16,.16),black,.03)
        rod('Scheibenwischer',(s*w*.34,nose+.045,fz+.11),(s*w*.10,nose+.125,fz+.39),.015,black)
    # Actros: broad three bars/stern; TGS: deep black grille and top brand fascia; TGL/TGM shorter.
    gw=w*(.73 if actros else .70 if not isfaun else .54);gh=.66 if f.startswith('tgs') or actros else .43;gz=fz-.38;gy=nose-.055
    cube('Kühlergrill Einfassung',(0,gy,gz),(gw,.10,gh),chrome if actros else black,.065)
    cube('Kühlergrill Lufteinlass',(0,gy-.065,gz),(gw-.075,.05,gh-.07),dark,.045)
    bars=3 if actros else 6 if f.startswith('tgs') else 4
    for i in range(bars):
        zz=gz-gh*.36+i*gh*.72/max(1,bars-1)
        cube('Kühlergrill Lamellen',(0,gy-.095,zz),(gw-.13,.024,.044 if actros else .021),chrome if actros else black,.009)
    if d['make']=='MAN':
        cube('MAN Markenblende',(0,gy-.072,gz+gh/2+.055),(gw*.88,.04,.16),black,.018)
        label('MAN Schriftzug','M A N',(0,gy-.1,gz+gh/2+.055),.113,gw*.61,chrome,'front')
        # Raised relief of a stylised lion with mane, trunk and paws.
        cube('MAN Löwe Rumpf',(0,gy-.111,gz+.06),(.18,.024,.048),chrome,.012)
        cube('MAN Löwe Kopf',(-.086,gy-.111,gz+.10),(.072,.025,.068),chrome,.012)
        for xx in (-.068,.068):rod('MAN Löwe Bein',(xx,gy-.115,gz+.065),(xx+.03,gy-.115,gz+.016),.012,chrome)
    else:ring_logo('Markenzeichen',gy-.12,gz,.185 if actros else .13,d['make'])
    cube('Frontstoßfänger',(0,nose-.015,zbase+.13),(w*.98,.20,.27),ivory if not isfaun else red,.055)
    for s in (-1,1):
        cube('Scheinwerfer Fassung',(s*w*.37,nose-.118,zbase+.23),(.37,.08,.23),black,.045)
        cube('Scheinwerfer Klarglas',(s*w*.37,nose-.164,zbase+.25),(.31,.03,.155),glasslight,.035)
        for i in (-1,1):
            rod('Scheinwerfer Projektor',(s*w*.37+i*.076,nose-.185,zbase+.25),(s*w*.37+i*.076,nose-.197,zbase+.25),.048,white,20)
        cube('Blinker Streifen',(s*w*.37,nose-.184,zbase+.155),(.25,.023,.04),amber,.009)
        cube('Frontwarn LED',(s*gw*.32,gy-.115,gz-.12),(.13,.027,.05),bluehi,.007)
        cube('Dachblaulicht Sockel',(s*w*.34,nose+.38,top+.018),(.37,.43,.075),dark,.019)
        cube('Dachblaulicht',(s*w*.34,nose+.38,top+.083),(.33,.39,.14),blue,.044)
        for i in range(4):cube('Dachblaulicht LED',(s*w*.34+(i-1.5)*.069,nose+.17,top+.08),(.04,.023,.049),bluehi,.009)
    plate(d,nose-.143,zbase+.075,'front')
    label('Front Beschriftung','INTENSIVVERLEGUNG' if f=='tgm_itw' else 'FEUERWEHR',(0,nose-.025,fz+.005),.17,w*.82,acc,'front')

def truck_extras(d):
    fam=d['family'];L,W,H=d['size'];a=-L/2+.15;b=L/2-.08;c=a+(2.12 if fam in ('tgl_gw','tgm_itw') else 2.45)
    if fam=='econic_dlk':
        if not any(o.name.startswith('Kennzeichen') and o.location.y>0 for o in C.objects):plate(d,4.91,.86,'rear')
        return
    if fam=='econic_hlf':return
    # Peripheral detail: contour lamps, tank/steps, roof hatches, operational markings.
    for s in (-1,1):
        for yy in (c+.25,b-.44):
            cube('Seitlicher Konturreflektor',(s*(W/2+.019),yy,1.12),(.018,.15,.048),amber,.008)
        if fam not in ('faun_crane','tgs_wlf'):
            side_text('Funkkennung seitlich',d['id'].replace('-', '/',1),s,W,b-.43,1.05,.10,.64,ivory)
        if fam in ('tgs_gtlf','tgl_gw'):
            z=H-.16
            for yy in (c+.22,b-.23):cube('Dach Eckleuchte',(s*(W/2-.035),yy,z+.055),(.12,.20,.105),blue,.026)
            rod('Dach Handlauf',(s*W*.43,c+.35,z+.075),(s*W*.43,b-.35,z+.075),.024,silver)
            for yy in (c+.35,b-.35):rod('Handlaufstütze',(s*W*.43,yy,z),(s*W*.43,yy,z+.075),.021,silver)
    if fam=='tgs_gtlf':
        z=H-.16
        for yy in (c+.65,b-1.45):
            cube('Hydrant Rohrlager',(0,yy,z+.035),(1.2,.25,.07),silver,.02)
            for x in (-.45,.45):rod('Saugschlauch',(x,c+.55,z+.12),(x,b-.35,z+.12),.065,black,20)
        for s in (-1,1):
            for i in range(5):cube('Heckaufstieg',(s*W*.40,b+.04,1.34+i*.29),(.26,.13,.052),silver,.009)
        cube('Pumpen Bedienfeld',(0,b+.032,1.80),(W*.52,.06,.45),dark,.025)
        for i in range(4):
            rod('Pumpendruck Anzeige',((i-1.5)*.23,b+.069,1.89),((i-1.5)*.23,b+.083,1.89),.06,ivory,24)
    elif fam=='tgl_gw':
        for x in (-.37,.37):cube('Seiltechnik Dachkiste',(x,b-1.05,H-.08),(.53,1.33,.16),silver,.035)
    elif fam=='tgm_itw':
        for s in (-1,1):
            for yy in (c+.30,b-.30):
                cube('ITW integrierte Eckwarnleuchte',(s*(W/2-.10),yy,H-.07),(.21,.31,.16),blue,.04)
            cube('ITW Schiebetür Rahmen',(s*(W/2+.014),c+1.70,1.88),(.035,1.06,1.48),itwred,.025)
            cube('ITW Seitentür Griff',(s*(W/2+.04),c+2.10,1.51),(.04,.10,.14),black,.016)
            cube('ITW Trittstufe',(s*W*.42,c+1.68,.91),(.34,1.13,.09),silver,.02)
        for yy in (c+.77,b-.91):cube('ITW Dach Klima',(0,yy,H+.022),(1.16,.84,.13),ivory,.045)
        cube('Heck Hebebühne Riffelblech',(0,b+.085,1.41),(W*.80,.045,.90),silver,.022)
    elif fam=='actros_tmb':
        for s in (-1,1):
            rod('Bronto Hubzylinder',(s*.45,b-1.72,1.89),(s*.45,b-4.1,2.68),.115,silver,22)
            for yy in (a+2.0,b-2.0):
                rod('Bronto Gelenkbolzen',(s*.61,yy,2.78),(s*.70,yy,2.78),.12,silver,24)
            for yy in (c+.76,b-1.23):cube('Abstützfuß Riffelplatte',(s*W*.45,yy,.53),(.31,.38,.085),black,.015)
    elif fam=='faun_crane':
        for s in (-1,1):
            cube('Kran Oberwagen Zugang',(s*W*.43,b-3.3,1.35),(.25,1.35,.13),silver,.021)
            rod('Kran Hubzylinder',(s*.44,b-2.85,1.73),(s*.44,b-5.0,2.59),.15,silver,24)
        for j in range(3):rod('Ausleger Seilrolle',(-.32,a+.58+j*.15,3.10),(.32,a+.58+j*.15,3.10),.063,dark,22)
        cube('Kran Kabinen Seitenfenster',(-W*.45,b-3.95,2.34),(.03,.81,.65),glass,.04)
    elif fam=='tgs_wlf':
        # Rebuild vehicle as a bare carrier with hook-lift, not a permanent fictitious AB.
        for o in list(C.objects):
            if o.parent==ROOT and o.name.startswith(('Aufbau','Dachkante','Keder unten','Konturreflex','LED Umfeld','Rollladen','WLF Schrift','Heckrahmen','Heck Feuerwehr','Heckblitzer')):
                bpy.data.objects.remove(o,do_unlink=True)
        for s in (-1,1):
            cube('Abrollschiene',(s*.68,(c+b)/2,1.17),(.17,b-c-.25,.14),dark,.022)
        cube('Hakenlift Schwenkarm',(0,(c+b)/2+.36,1.28),(.42,b-c-1.24,.27),red,.045)
        rod('Hakenlift Zylinder',(0,b-.92,1.06),(0,c+1.68,1.44),.13,silver,24)
        rod('Hakenlift Hubarm',(0,c+1.48,1.25),(0,c+1.48,2.46),.22,red,12)
        rod('Hakenlift Haken',(0,c+1.48,2.46),(0,c+1.33,2.60),.13,dark,24)

def build_ab(d):
    L,W,H=d['size'];a=-L/2+.10;b=L/2-.10;z=.20
    # Independent cargo asset with standard hook geometry, roller and ISO-like side rails.
    cube('AB Bodenrahmen',(0,0,.25),(W,L-.15,.27),dark,.035)
    for s in (-1,1):
        cube('AB Längsträger',(s*.68,0,.13),(.15,L-.15,.20),black,.024)
        rod('AB Abrollrolle',(s*W*.37-.13,b-.06,.17),(s*W*.37+.13,b-.06,.17),.15,silver,24)
    for s in (-1,1):rod('AB Hakenrahmen',(s*.42,a,.20),(s*.42,a,1.52),.085,red,12)
    rod('AB Aufnahmejoch',(-.51,a,1.52),(.51,a,1.52),.10,red,18)
    if d['family']=='ab_rescue':
        boxbody(W,a+.16,b,.4,H,red)
        for s in (-1,1):
            shutters(s,W,a+.27,b-.10,.54,H-.19,4)
            side_text('AB Rüst','AB-RÜST',s,W,0,H-.23,.22,2.06,yellow)
        cube('Heck Rolltor',(0,b+.02,1.46),(W*.74,.05,1.61),silver,.025)
        for i in range(18):cube('Heck Lamelle',(0,b+.05,.69+i*.085),(W*.69,.012,.009),dark)
    else:
        cube('AB Kran Ladeboden',(0,0,.49),(W-.10,L-.35,.20),silver,.025)
        for s in (-1,1):cube('AB Gerätebox',(s*.83,b-1.15,.88),(.53,1.77,.67),red,.04)
        rod('AB Kransockel',(0,a+.85,.42),(0,a+.85,1.69),.23,dark,24)
        rod('AB Kran Hauptarm',(0,a+.85,1.68),(0,a+2.52,2.25),.24,red,12)
        rod('AB Kran Knickarm',(0,a+2.52,2.25),(0,b-1.0,1.43),.19,red,12)
        rod('AB Kran Hydraulik',(0,a+.85,1.32),(0,a+2.1,2.02),.085,silver,24)
        for s in (-1,1):cube('AB Kran Bordwand',(s*(W/2-.055),0,.73),(.10,L-.35,.39),red,.02)
    for s in (-1,1):side_text('AB Kennung',d['type'].upper(),s,W,0,.48 if d['family']=='ab_crane' else .43,.11,1.4,yellow)
