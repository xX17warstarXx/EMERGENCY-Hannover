"""Original 2022 Hannover RTW 92 exterior, reference BOS V189427; dimensions estimated."""
exec(compile((R/'sprinter_cab.py').read_text(encoding='utf-8'),str(R/'sprinter_cab.py'),'exec'),globals())
def build_rtw_detail(d):
    L,W,H=d['size']; a=-L/2; b=L/2-.06; cabw=1.99; front=a+1.00; rear=front+d['wb']; boxa=-.96; r=.365
    orange=mat('RTW Leuchtorange','ff4a08',.1,.29)
    reflect=mat('Reflex Hannover gelb','cddd38',.02,.37)
    blackgloss=mat('Spalt Grill schwarz','101416',.03,.3)
    sculpted_sprinter(d,a,boxa,front,r,orange,reflect,blackgloss)
    # WAS500: white perimeter rails, orange box sides, roof warning modules.
    cube('WAS 500 Koffer Grundkoerper',(0,(boxa+b)/2,1.77),(W,b-boxa,2.24),orange,.065)
    cube('WAS Alu Dachabschluss',(0,(boxa+b)/2,2.895),(W+.008,b-boxa+.008,.12),ivory,.045)
    for y0,y1 in [(boxa,rear-.45),(rear+.45,b)]:
        cube('WAS Unterkante',(0,(y0+y1)/2,.65),(W+.012,y1-y0,.07),silver,.020)
    for s in (-1,1):
        for yy in (boxa+.045,b-.045):cube('WAS Eckprofil',(s*(W/2-.025),yy,1.82),(.08,.095,2.08),ivory,.027)
        # Rear wheel arch white outline; tire aperture cut in second pass.
        for k in range(36):
            t0=math.pi*k/36;t1=math.pi*(k+1)/36
            vi=[(rear+.438*math.cos(t0),r+.438*math.sin(t0)),(rear+.438*math.cos(t1),r+.438*math.sin(t1)),(rear+.50*math.cos(t1),r+.50*math.sin(t1)),(rear+.50*math.cos(t0),r+.50*math.sin(t0))]
            if min(z for y,z in vi)>.64:plane_side('WAS Radlauf',s,W,vi,ivory,.010)
        # Large forward side text and characteristic yellow stripe.
        side_text('Hannover Koffer FEUERWEHR','FEUERWEHR',s,W,boxa+(.85 if s<0 else 2.98),2.15,.28,1.43 if s<0 else 1.33,reflect)
        side_text('Hannover Koffer HANNOVER','HANNOVER',s,W,boxa+(.85 if s<0 else 2.98),1.91,.27,1.43 if s<0 else 1.33,reflect)
        plane_side('Hannover Diagonal breit',s,W,[(boxa+1.23,.84),(boxa+1.40,.84),(boxa+2.36,2.90),(boxa+2.19,2.90)],reflect,.015)
        plane_side('Hannover Diagonal fein',s,W,[(boxa+1.49,.84),(boxa+1.53,.84),(boxa+2.49,2.90),(boxa+2.45,2.90)],reflect,.016)
        side_text('Notruf 112','112',s,W,b-.37,2.60,.39,.69,reflect)
        # stylised telephone receiver next to the emergency number
        yp=b-.85;zp=2.57
        ps=[(yp-.07,zp+.09),(yp-.075,zp+.035),(yp-.035,zp-.045),(yp+.04,zp-.095),(yp+.10,zp-.075)]
        for p,q in zip(ps,ps[1:]):rod('Notruf Telefon', (s*(W/2+.014),*p),(s*(W/2+.014),*q),.022,reflect,10)
        for y,z in (ps[0],ps[-1]):cube('Notruf Telefon Endstück',(s*(W/2+.016),y,z),(.018,.075,.075),reflect,.013)
        # Left equipment hatch, right patient sliding door.
        y0,y1=(b-.81,b-.14) if s<0 else (boxa+.12,boxa+1.16)
        z0,z1=(1.03,2.30) if s<0 else (.89,2.72)
        for yy in (y0,y1):cube('WAS Tuer Dichtung',(s*(W/2+.009),yy,(z0+z1)/2),(.023,.021,z1-z0),ivory,.005)
        for zz in (z0,z1):cube('WAS Tuer Dichtung',(s*(W/2+.009),(y0+y1)/2,zz),(.023,y1-y0,.022),ivory,.005)
        cube('WAS Einlass Griff',(s*(W/2+.031),y1-.14,1.63),(.039,.075,.16),black,.012)
        if s<0:
            y0a,y1a=boxa+.10,boxa+1.22
            for zz in (.74,1.06):cube('WAS tiefes Staufach Falz',(s*(W/2+.011),(y0a+y1a)/2,zz),(.02,y1a-y0a,.014),silver,.003)
            for yy in (y0a,y1a):cube('WAS tiefes Staufach Falz',(s*(W/2+.011),yy,.90),(.02,.016,.32),silver,.003)
            cube('WAS tiefes Staufach Griff',(s*(W/2+.025),(y0a+y1a)/2,.89),(.032,.15,.058),black,.011)
        if s>0:
            plane_side('Patientenfenster',s,W,[(y0+.10,2.14),(y1-.09,2.14),(y1-.09,2.61),(y0+.10,2.61)],glass,.022)
            cube('Schiebetuer Laufschiene',(s*(W/2+.03),boxa+1.13,2.75),(.035,1.64,.034),silver,.006)
        for yy in (boxa+.25,b-.43):
            cube('WAS LED Umfeldleuchte',(s*(W/2+.016),yy,2.80),(.037,.24,.075),silver,.008)
            cube('WAS LED Umfeld Linse',(s*(W/2+.04),yy,2.80),(.019,.205,.048),white,.008)
        # Front upper warning fascia with bank of small LEDs.
        cube('WAS New Design Blaulicht vorne',(s*.79,boxa-.09,2.77),(.65,.23,.24),blue,.042)
        # The corner modules continue downward along the WAS front fairing.
        cube('WAS New Design seitlicher Lichtturm',(s*.976,boxa-.075,2.51),(.236,.214,.57),blue,.045)
        cube('WAS seitliche Linsenfassung',(s*.982,boxa-.190,2.52),(.125,.018,.36),black,.014)
        for j in range(6):
            for k in range(2):cube('WAS seitliche LED Matrix',(s*.982+(k-.5)*.045,boxa-.204,2.385+j*.051),(.028,.018,.027),bluehi,.004)
        for i in range(5):cube('WAS Blaulicht LED vorn',(s*.79+(i-2)*.10,boxa-.213,2.77),(.059,.017,.049),bluehi,.008)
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
    cube('WAS Front Blaulicht Mittelsteg',(0,boxa-.09,2.79),(.98,.23,.22),blue,.031)
    for i in range(8):cube('WAS zentrale LED Warnleiste',((i-3.5)*.108,boxa-.212,2.82),(.047,.014,.042),bluehi,.006)
    cube('WAS Front Leuchtenträger Einfassung',(0,boxa-.055,2.91),(2.16,.19,.09),ivory,.025)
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

