"""Original 2022 Hannover RTW 92 exterior, reference BOS V189427; dimensions estimated."""
def build_rtw_detail(d):
    L,W,H=d['size']; a=-L/2; b=L/2-.06; cabw=1.99; front=a+1.00; rear=front+d['wb']; boxa=-.96; r=.365
    orange=mat('RTW Leuchtorange','ff4a08',.1,.29)
    reflect=mat('Reflex Hannover gelb','cddd38',.02,.37)
    blackgloss=mat('Spalt Grill schwarz','101416',.03,.3)
    # Longitudinal sections, shaped bonnet, windshield slope and roof dome.
    hull_van('Sprinter Kabine tragende Schale',[
        (a+.09,1.66,.47,.86,1.04,1.44),(a+.22,1.86,.43,1.05,1.22,1.62),
        (a+.76,1.98,.43,1.21,1.30,1.76),(a+1.07,1.99,.43,1.49,1.49,1.80),
        (a+1.62,1.99,.43,1.98,2.24,1.68),(a+1.91,1.99,.43,2.05,2.49,1.70),
        (boxa+.035,1.99,.43,2.15,2.56,1.73)],orange)
    # Front windshield sits on sloped cab, not vertical.
    skin('Windschutzscheibe Gummidichtung',[(-.85,a+1.052,1.49),(.85,a+1.052,1.49),(.837,a+1.609,2.24),(-.837,a+1.609,2.24)],black)
    skin('Windschutzscheibe VS30',[(-.813,a+1.045,1.52),(.813,a+1.045,1.52),(.803,a+1.585,2.215),(-.803,a+1.585,2.215)],glass)
    # Roof visor front surface above windshield.
    skin('Sonnenblende',[(-.83,a+1.604,2.22),(.83,a+1.604,2.22),(.84,a+1.875,2.475),(-.84,a+1.875,2.475)],blackgloss)
    # Text adheres to slanted panels using projected vector geometry.
    def sloped_text(n,t,p,size,width,m,slope):
        o=label(n,t,p,size,width,m,'front')
        o.rotation_euler.x=math.atan2(slope,1)
        return o
    sloped_text('Dachblende Rettungsdienst','Rettungsdienst',(0,a+1.708,2.34),.195,1.55,reflect,1.03)
    # Grille with tapered outer frame and convex chrome ring.
    def face(n,pts,y,m):return skin(n,[(x,y,z) for x,z in pts],m)
    face('Sprinter Grill Chromrahmen',[(-.57,1.145),(.57,1.145),(.48,.82),(.32,.76),(-.32,.76),(-.48,.82)],a+.053,chrome)
    face('Sprinter Grill Einsatz',[(-.525,1.115),(.525,1.115),(.435,.85),(.30,.805),(-.30,.805),(-.435,.85)],a+.043,blackgloss)
    for z,ww in [(.87,.86),(.95,.94),(1.035,1.01)]:
        cube('Grill Doppel Lamelle',(0,a+.024,z),(ww,.025,.037),black,.009)
        cube('Grill Zierkante',(0,a+.006,z+.016),(ww*.96,.014,.008),silver,.002)
    ring_logo('Mercedes Stern',a-.012,.968,.132,'Mercedes-Benz')
    # Front bumper formed with width taper; black lower air intake.
    cube('Sprinter Stossfaenger weiss',(0,a+.105,.65),(1.86,.34,.39),ivory,.088)
    face('Lufteinlass unten',[(-.48,.735),(.48,.735),(.33,.555),(-.33,.555)],a-.072,blackgloss)
    for i in range(-4,5):cube('Lufteinlass Streben',(i*.088,a-.081,.642),(.023,.018,.13),silver)
    cube('Orange Frontschuerze',(0,a-.071,.48),(1.58,.018,.045),orange,.009)
    plate(d,a-.10,.43,'front')
    for s in (-1,1):
        # Eyebrow lights wrapping the front corner, separate lens/projectors.
        # Swept white fascia wraps into the wheel fender.
        skin('Sprinter weisse Frontmaske',[(s*.49,a+.045,.83),(s*.58,a+.055,1.14),(s*.91,a+.21,1.20),(s*.98,a+.79,1.14),(s*.997,a+.79,.82),(s*.90,a+.23,.68),(s*.49,a+.045,.76)],ivory)
        skin('VS30 Scheinwerfer Gehaeuse',[(s*.57,a+.044,1.13),(s*.90,a+.202,1.20),(s*.925,a+.254,1.10),(s*.78,a+.137,1.025),(s*.57,a+.044,1.025)],black)
        skin('VS30 Klarglas Scheinwerfer',[(s*.61,a+.036,1.115),(s*.88,a+.183,1.18),(s*.90,a+.223,1.11),(s*.78,a+.115,1.055),(s*.61,a+.034,1.05)],glasslight)
        rod('LED Projektor',(s*.76,a+.095,1.112),(s*.76,a+.079,1.112),.035,white,20)
        rod('LED Tagfahrlicht',(s*.61,a+.024,1.085),(s*.86,a+.165,1.15),.012,white,12)
        cube('Hänsch Sputnik Frontblitzer',(s*.39,a-.015,.89),(.12,.027,.049),bluehi,.008)
        cube('Nebelscheinwerfer Einfassung',(s*.70,a-.073,.62),(.16,.02,.095),black,.018)
        rod('Nebelscheinwerfer',(s*.70,a-.084,.62),(s*.70,a-.095,.62),.037,white,20)
        # White contour across lower cab and front fender, sloping window, door seam.
        # Separate paint strips follow the actual cut-out and do not cover the tire.
        ycut=front+.438
        plane_side('Kabine Unterkante weiss',s,cabw,[(ycut,.45),(boxa-.02,.45),(boxa-.02,.80),(ycut,.80)],ivory,.008)
        for k in range(20):
            t0=math.pi*k/20;t1=math.pi*(k+1)/20
            pts=[(front+.438*math.cos(t0),r+.438*math.sin(t0)),(front+.438*math.cos(t1),r+.438*math.sin(t1))]
            if min(z for y,z in pts)>.46:
                plane_side('Fender weisse Kontur',s,cabw,[pts[0],pts[1],(front+.52*math.cos(t1),r+.52*math.sin(t1)),(front+.52*math.cos(t0),r+.52*math.sin(t0))],ivory,.01)
        plane_side('Sprinter Tuerfenster Dichtung',s,cabw,[(a+1.04,1.46),(a+1.63,2.13),(boxa-.18,2.13),(boxa-.18,1.47)],black,.012)
        plane_side('Sprinter Tuerfenster',s,cabw,[(a+1.12,1.50),(a+1.67,2.08),(boxa-.23,2.08),(boxa-.23,1.51)],glass,.018)
        for yy in (a+1.03,boxa-.115):cube('Tuerfalz',(s*(cabw/2+.011),yy,1.16),(.012,.016,.69),dark)
        cube('Tuergriff',(s*(cabw/2+.034),boxa-.26,1.38),(.043,.16,.049),black,.015)
        rod('Spiegelhalter',(s*.97,a+1.23,1.58),(s*1.16,a+1.22,1.66),.039,black)
        cube('Sprinter Aussenspiegel',(s*1.185,a+1.21,1.75),(.155,.22,.33),black,.045)
        cube('Spiegelglas',(s*1.19,a+1.337,1.76),(.115,.015,.25),glasslight,.025)
        crest(s,cabw,a+1.53,1.37)
        # Characteristic Hannover diagonal stripes on cab.
        plane_side('Hannover Kabinenfolie',s,cabw,[(a+1.33,.80),(a+1.55,.80),(a+1.91,1.47),(a+1.69,1.47)],reflect,.02)
        plane_side('Hannover Kabinenfolie fein',s,cabw,[(a+1.62,.80),(a+1.66,.80),(a+2.02,1.47),(a+1.98,1.47)],reflect,.02)
    # Hood lettering and yellow pinstripe, all modeled from scratch.
    h=skin('Motorhaube Hannover Folie',[(-.78,a+.37,1.245),(.66,a+.37,1.245),(.78,a+.74,1.31),(-.83,a+.74,1.31)],orange)
    label('Motorhaube FEUERWEHR','FEUERWEHR',(0,a+.50,1.322),.13,1.05,reflect,'roof')
    label('Motorhaube HANNOVER','HANNOVER',(0,a+.66,1.35),.13,1.05,reflect,'roof')
    # WAS500: white perimeter rails, orange box sides, roof warning modules.
    cube('WAS 500 Koffer Grundkoerper',(0,(boxa+b)/2,1.77),(W,b-boxa,2.24),orange,.065)
    cube('WAS Alu Dachabschluss',(0,(boxa+b)/2,2.895),(W+.008,b-boxa+.008,.12),ivory,.045)
    for y0,y1 in [(boxa,rear-.45),(rear+.45,b)]:
        cube('WAS Unterkante',(0,(y0+y1)/2,.65),(W+.012,y1-y0,.07),silver,.020)
    for s in (-1,1):
        for yy in (boxa+.045,b-.045):cube('WAS Eckprofil',(s*(W/2-.025),yy,1.82),(.08,.095,2.08),ivory,.027)
        # Rear wheel arch white outline; tire aperture cut in second pass.
        arch(s,W,rear,r,.5,ivory)
        # Large forward side text and characteristic yellow stripe.
        side_text('Hannover Koffer FEUERWEHR','FEUERWEHR',s,W,boxa+(.85 if s<0 else 2.98),2.15,.22,1.17,reflect)
        side_text('Hannover Koffer HANNOVER','HANNOVER',s,W,boxa+(.85 if s<0 else 2.98),1.94,.22,1.17,reflect)
        plane_side('Hannover Diagonal breit',s,W,[(boxa+1.23,.84),(boxa+1.40,.84),(boxa+2.36,2.90),(boxa+2.19,2.90)],reflect,.015)
        plane_side('Hannover Diagonal fein',s,W,[(boxa+1.49,.84),(boxa+1.53,.84),(boxa+2.49,2.90),(boxa+2.45,2.90)],reflect,.016)
        side_text('Notruf 112','112',s,W,b-.40,2.57,.34,.68,reflect)
        # Left equipment hatch, right patient sliding door.
        y0,y1=(b-.81,b-.14) if s<0 else (boxa+.12,boxa+1.16)
        z0,z1=(1.03,2.30) if s<0 else (.89,2.72)
        for yy in (y0,y1):cube('WAS Tuer Dichtung',(s*(W/2+.009),yy,(z0+z1)/2),(.023,.021,z1-z0),ivory,.005)
        for zz in (z0,z1):cube('WAS Tuer Dichtung',(s*(W/2+.009),(y0+y1)/2,zz),(.023,y1-y0,.022),ivory,.005)
        cube('WAS Einlass Griff',(s*(W/2+.031),y1-.14,1.63),(.039,.075,.16),black,.012)
        if s>0:
            plane_side('Patientenfenster',s,W,[(y0+.10,2.14),(y1-.09,2.14),(y1-.09,2.61),(y0+.10,2.61)],glass,.022)
            cube('Schiebetuer Laufschiene',(s*(W/2+.03),boxa+1.13,2.75),(.035,1.64,.034),silver,.006)
        for yy in (boxa+.25,b-.43):
            cube('WAS LED Umfeldleuchte',(s*(W/2+.016),yy,2.80),(.037,.24,.075),silver,.008)
            cube('WAS LED Umfeld Linse',(s*(W/2+.04),yy,2.80),(.019,.205,.048),white,.008)
        # Front upper warning fascia with bank of small LEDs.
        cube('WAS New Design Blaulicht vorne',(s*.79,boxa-.12,2.73),(.65,.31,.31),blue,.045)
        for i in range(5):cube('WAS Blaulicht LED vorn',(s*.79+(i-2)*.10,boxa-.286,2.77),(.059,.017,.049),bluehi,.008)
        cube('WAS New Design Blaulicht hinten',(s*.91,b+.01,2.81),(.35,.25,.16),blue,.035)
        for i in range(3):cube('WAS Blaulicht LED hinten',(s*.91+(i-1)*.075,b+.144,2.81),(.046,.015,.044),bluehi,.005)
        # Rear doors, window and hinges.
        cube('WAS Hecktuer',(s*.525,b+.018,1.83),(1.02,.055,1.93),orange,.034)
        cube('WAS Heckfenster Dichtung',(s*.52,b+.052,2.20),(.75,.032,.64),black,.045)
        cube('WAS Heckfenster Glas',(s*.52,b+.073,2.20),(.67,.018,.57),glass,.035)
        cube('WAS Hecktuer Griff',(s*.12,b+.073,1.60),(.095,.045,.18),black,.019)
        for zz in (1.22,2.45):cube('WAS Hecktuer Scharnier',(s*.98,b+.069,zz),(.10,.06,.12),silver,.012)
        for zz in (.99,1.14,1.29):cube('WAS Heckleuchte',(s*1.055,b+.075,zz),(.093,.028,.115),tail if zz!=1.14 else amber,.014)
        # Rear yellow-red diagonal warning panels (approximate appearance).
        for i in range(4):
            x=s*(.12+i*.22)
            skin('Heck Warnmarkierung',[(x,b+.052,.92),(x+s*.13,b+.052,.92),(x+s*.31,b+.052,1.35),(x+s*.18,b+.052,1.35)],reflect)
    cube('WAS Front Blaulicht Mittelsteg',(0,boxa-.11,2.84),(.94,.28,.13),blue,.031)
    cube('WAS Heckwarnsystem',(0,b+.085,2.78),(.95,.06,.085),black,.012)
    for i in range(6):cube('Heckwarnsystem LED',((i-2.5)*.136,b+.124,2.78),(.088,.016,.042),amber,.006)
    label('Heck RETTUNGSDIENST','RETTUNGSDIENST',(0,b+.078,2.64),.13,1.65,reflect,'rear')
    cube('Hecktritt Antirutsch',(0,b+.18,.56),(1.78,.32,.10),black,.03)
    cube('Hecktritt Aluminium',(0,b+.20,.62),(1.72,.26,.025),silver,.015)
    plate(d,b+.075,.79,'rear')
    cube('WAS Dach Klimahaube',(0,boxa+1.2,2.98),(1.03,.94,.13),ivory,.054)
    cube('WAS Dachluke',(0,b-.92,2.98),(.63,.67,.085),ivory,.025)
    rod('Antenne',(0,a+1.99,2.59),(0,a+2.05,2.88),.009,black,10)
    cube('Fahrgestell Rahmen',(0,(front+rear)/2,.43),(1.52,4.92,.17),black,.035)
    for i,yy in enumerate((front,rear)):
        wheels(1.95 if i==0 else 2.10,yy,r,.225,i+1)
        if i==0:
            for s in (-1,1):arch(s,cabw,yy,r,.43,ivory)
