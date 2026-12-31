"""Original 2018 Hannover Econic/Magirus ladder body; metre-scale.
Five independently nested ladder stages, articulated joint, basket, turntable,
four support units. Pivots are preparation for integration, not real controls.
"""
from contextlib import contextmanager

def pivot(name, p, parent=None):
    parent=parent or ROOT
    bpy.context.view_layer.update()
    o=bpy.data.objects.new(name,None); C.objects.link(o)
    o.parent=parent; o.location=parent.matrix_world.inverted() @ Vector(p)
    o.empty_display_type='ARROWS';o.empty_display_size=.18
    bpy.context.view_layer.update()
    return o

def attach(o,parent):
    bpy.context.view_layer.update()
    world=o.matrix_world.copy()
    o.parent=parent;o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_world=world
    bpy.context.view_layer.update()

@contextmanager
def moving(parent):
    before=set(C.objects)
    yield
    # Consolidate only same-material mesh pieces within this moving assembly.
    groups={}
    for o in set(C.objects)-before:
        if o.parent==ROOT and o.type=='MESH':
            key=(o.name.split('.')[0],o.data.materials[0].name if len(o.data.materials) else '')
            groups.setdefault(key,[]).append(o)
    for group in groups.values():
        o=group[0]
        if len(group)>1:
            bpy.ops.object.select_all(action='DESELECT')
            for g in group:g.select_set(True)
            bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
        attach(o,parent)
    for o in set(C.objects)-before:
        if o.parent==ROOT and o.type=='FONT':attach(o,parent)

def sidepanel(n,s,w,cy,z,dy,dz):
    cube(n+' Rahmen',(s*(w/2+.009),cy,z),(.028,dy,dz),dark,.018)
    cube(n+' Alu',(s*(w/2+.029),cy,z),(.023,dy-.05,dz-.04),silver,.014)
    for j in range(1,int(dz/.09)):
        cube(n+' Lamelle',(s*(w/2+.042),cy,z-dz/2+j*.09),(.008,dy-.065,.009),dark)
    cube(n+' Griff',(s*(w/2+.051),cy,z-dz/2+.10),(.020,min(.43,dy-.13),.04),black,.009)

def magirus_logo(n,s,w,y,z,size=.15):
    side_text(n,'MAGIRUS',s,w,y,z,size,1.05,ivory)
    # Geometric stylisation of the manufacturer emblem, not a copied texture.
    h=size*.85
    plane_side(n+' M',s,w,[(y-.75,z-h/2),(y-.75,z+h/2),(y-.67,z+h/2),(y-.59,z),(y-.51,z+h/2),(y-.43,z+h/2),(y-.43,z-h/2),(y-.50,z-h/2),(y-.50,z+.01),(y-.59,z-h*.27),(y-.68,z+.01),(y-.68,z-h/2)],ivory,.015)

def build_dlk_detail(d):
    L,W,H=d['size']; a=-4.15;c=-1.85;b=4.87; deck=1.65;r=.52
    front=a+1.50;back=front+d['wb'];cabtop=2.47
    # Use the established Econic cab style, shortened low-roof; omit HLF-specific winch.
    before=set(C.objects)
    hlf_cab(d,a,c,W,cabtop,front,r)
    for o in set(C.objects)-before:
        if o.name.startswith(('Rotzler Windenabdeckung','Winden Seilführung')):bpy.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith('Econic Dach') and o.type=='MESH' and o.data.materials[0]==ivory:o.data.materials[0]=red
    cube('DLK Leiterrahmen',(0,(a+b)/2,.65),(W*.61,b-a,.30),black,.035)
    for i,y in enumerate((front,back),1):
        wheels(W,y,r,.34,i)
        for s in (-1,1):arch(s,W,y,r,.67,red)
        rod('Achse',(-W*.42,y,r),(W*.42,y,r),.076,dark)
    # Separate tall forward equipment tower behind the low cab; low flat podium.
    boxbody(W,c+.08,-.59,.88,2.49,red)
    cube('Podium Unterbau',(0,(-.58+b)/2,1.31),(W, b+.58,.61),red,.045)
    cube('Podium Riffelblech',(0,(-.56+b)/2,deck),(W-.04,b+.56,.08),silver,.02)
    for s in (-1,1):
        sidepanel('Hoch Geräteraum',s,W,-1.30,1.90,.92,.99)
        for text,zz in [('FEUERWEHR',2.16),('HANNOVER',1.98)]:
            side_text('Hochschrank Schrift',text,s,W+.095,-1.30,zz,.128,.86,yellow)
        sidepanel('Mittlerer Geräteraum',s,W,.28,1.24,1.31,.60)
        sidepanel('Hinterer Geräteraum',s,W,3.52,1.24,.72,.60)
        sidepanel('Heck Geräteraum',s,W,4.35,1.24,.74,.60)
        cube('Podium Konturmarkierung',(s*(W/2+.02),2.10,deck-.11),(.025,5.25,.046),yellow,.003)
        for y in (-.43,4.48):
            cube('Podium LED Umfeld',(s*(W/2+.035),y,1.56),(.035,.22,.07),white,.012)
        for z,y in ((.73,3.78),(.94,3.78),(1.15,3.78)):
            cube('Aufstieg Riffeltritt',(s*1.07,y,z),(.28,.35,.055),silver,.01)
        rod('Aufstieg Handlauf',(s*1.20,3.60,1.06),(s*1.20,3.60,1.84),.024,silver)
        rod('Aufstieg Handlauf',(s*1.20,3.91,1.06),(s*1.20,3.91,1.84),.024,silver)
        crest(s,W,-.76,1.22)
    # Four independently extendable stabilizers, each with a separate vertical pad.
    for i,y in enumerate((-.52,4.34),1):
        for s,side in ((-1,'L'),(1,'R')):
            cube('Abstützung Gehäuse',(s*.76,y,.86),(.92,.44,.28),dark,.025)
            beam=pivot(f'STABILIZER_{i}_{side}_SLIDE',(s*1.03,y,.86))
            with moving(beam):
                cube(f'Abstützung Schubträger {i}{side}',(s*1.00,y,.86),(.42,.34,.23),silver,.018)
                cube(f'Abstützung Kopf {i}{side}',(s*1.14,y,.86),(.22,.38,.32),red,.025)
            leg=pivot(f'STABILIZER_{i}_{side}_LEG',(s*1.15,y,.69),beam)
            with moving(leg):
                rod(f'Abstützung Zylinder {i}{side}',(s*1.15,y,.86),(s*1.15,y,.53),.081,silver,12)
                cube(f'Abstützung Teller {i}{side}',(s*1.15,y,.49),(.28,.32,.075),black,.02)
    # Rear fascia with high visibility panels and lighting clusters.
    cube('Heckblende',(0,b,1.32),(W,.08,.68),red,.03)
    for s in (-1,1):
        lo,hi=sorted((s*.79,s*1.22))
        rear_chevron('DLK Heckwarnmarkierung',b+.046,lo,hi,1.02,1.60,s)
        cube('Hecklicht',(s*1.08,b+.067,.98),(.25,.045,.12),tail,.022)
        cube('Heckblitzer',(s*1.08,b+.067,1.50),(.15,.040,.075),blue,.01)
    label('Heck FEUERWEHR','FEUERWEHR HANNOVER',(0,b+.052,1.47),.13,1.48,yellow,'rear')
    cube('Heck Stossfänger',(0,b+.014,.70),(W,.15,.19),ivory,.03)
    # Turntable axis and operator control pedestal at the rear.
    py=3.23; z=2.48
    rod('Drehkranz Unterteil',(0,py,deck),(0,py,deck+.14),.65,dark,32)
    turn=pivot('DLK_TURNTABLE_YAW',(0,py,deck+.14))
    with moving(turn):
        rod('Drehkranz Oberteil',(0,py,deck+.14),(0,py,deck+.30),.63,silver,32)
        cube('Magirus Drehstuhl',(0,py,deck+.45),(1.28,1.56,.54),red,.08)
        cube('Drehstuhl Bedienpult',(.79,py+.15,2.13),(.44,.55,.44),dark,.03)
        cube('Bedienersitz',(.81,py+.58,2.10),(.35,.38,.16),black,.03)
        cube('Bedienersitz Lehne',(.81,py+.74,2.34),(.35,.12,.43),black,.06)
        for i in range(4):cube('Bedienknopf',(.65+i*.085,py-.05,2.36),(.034,.04,.027),amber,.003)
        magirus_logo('Magirus Drehstuhl',-1,1.3,py,2.06,.14)
        cube('Leiterbasis Lager links',(-.49,py,z-.04),(.24,.74,.48),red,.055)
        cube('Leiterbasis Lager rechts',(.49,py,z-.04),(.24,.74,.48),red,.055)
        rod('Leiter Lagerachse',(-.65,py,z),(.65,py,z),.086,silver,16)
    elevation=pivot('DLK_ELEVATION',(0,py,z),turn)
    with moving(elevation):
        for side in (-1,1):
            rod('Aufrichtzylinder Gehäuse',(side*.38,py+.12,1.97),(side*.38,py-.84,2.29),.092,red,16)
            rod('Aufrichtzylinder Kolben',(side*.38,py-.84,2.29),(side*.38,py-1.42,2.48),.053,chrome,16)
    parent=elevation
    # The five nested stages use separate coordinate frames along a shared axis.
    # Their rails are drawn as actual open trusses and have a fixed stored length;
    # later game code can slide stages, but may not assume real kinematics.
    for i in range(5):
        yy=py-.16*i; length=6.89-.205*i; end=yy-length; ww=1.18-.14*i
        zz=z+.085*i
        stage=pivot(f'DLK_STAGE_{i+1}_SLIDE',(0,yy,zz),parent)
        with moving(stage):
            for s in (-1,1):
                x=s*ww/2
                rod(f'Leiter {i+1} Untergurt',(x,yy,zz),(x,end,zz),.031,silver,8)
                rod(f'Leiter {i+1} Obergurt',(x,yy,zz+.19),(x,end,zz+.19),.028,silver,8)
                # Fluorescent rail finish on outer visible sections.
                if i==0:
                    cube('Leiter gelbe Reflexleiste',(x,(yy+end)/2,zz+.207),(.065,length,.024),yellow,.004)
                n=round(length/.44)
                for j in range(n):
                    y1=yy-j*length/n;y2=yy-(j+1)*length/n
                    rod(f'Leiter {i+1} Fachwerk',(x,y1,zz),(x,y2,zz+.19),.017,silver,6)
                    rod(f'Leiter {i+1} Steg',(x,y1,zz),(x,y1,zz+.19),.015,silver,6)
            for j in range(round(length/.28)+1):
                y=yy-j*length/round(length/.28)
                rod(f'Leiter {i+1} Sprosse',(-ww/2,y,zz),(ww/2,y,zz),.018,silver,8)
        parent=stage
    # Stowed articulation hinge at the front. Short beam represented in the travel position;
    # 3.5 m and 1.2 m nominal reach are metadata, not claimed mechanically accurate.
    joint=pivot('DLK_JOINT_PITCH',(0,-3.48,2.91),parent)
    with moving(joint):
        for s in (-1,1):
            rod('Gelenk Seitenprofil',(s*.36,-3.48,2.91),(s*.36,-4.24,2.68),.044,silver,10)
            rod('Gelenk Obergurt',(s*.36,-3.48,3.03),(s*.36,-4.24,2.78),.028,silver,8)
            rod('Gelenk Lasche',(s*.39,-3.55,2.90),(s*.39,-3.68,2.82),.065,red,12)
        rod('Gelenk Querachse',(-.44,-3.48,2.91),(.44,-3.48,2.91),.067,silver,12)
    ext=pivot('DLK_JOINT_EXTENSION',(0,-4.19,2.72),joint)
    with moving(ext):
        for s in (-1,1):rod('Gelenk Teleskop',(s*.23,-3.93,2.78),(s*.23,-4.33,2.65),.034,silver,8)
    cage=pivot('DLK_BASKET_LEVEL',(0,-4.36,2.56),ext)
    with moving(cage):
        # Four-person rescue basket above the front bumper, open rail geometry.
        cy=-4.52;bz=2.43;cw=1.74;depth=.91
        cube('RC400C Korbboden',(0,cy,bz),(cw,depth,.11),silver,.04)
        for s in (-1,1):
            for yy in (cy-depth/2+.06,cy+depth/2-.06):
                rod('RC400C Korbpfosten',(s*.81,yy,bz),(s*.81,yy,3.12),.027,silver,12)
            rod('RC400C Korbhandlauf',(s*.81,cy-depth/2+.06,3.12),(s*.81,cy+depth/2-.06,3.12),.029,silver,12)
            rod('RC400C Zwischenholm',(s*.81,cy-depth/2+.06,2.78),(s*.81,cy+depth/2-.06,2.78),.022,silver,10)
            cube('Korb LED Fluter',(s*.64,cy-.46,2.74),(.22,.06,.12),white,.018)
            cube('Korb Bediengehäuse',(s*.66,cy+.18,2.89),(.30,.30,.18),dark,.025)
            cube('Korb seitliche Verkleidung',(s*.83,cy,2.60),(.045,.65,.25),red,.022)
        for yy in (cy-.40,cy+.40):rod('RC400C Korb Querholm',(-.81,yy,3.12),(.81,yy,3.12),.029,silver,12)
        cube('Korb Front Warnpanel',(0,cy-.445,2.65),(1.69,.06,.34),red,.025)
        # Angled warning stripes, separately built front panel polygons.
        for s in (-1,1):
            for i in range(3):
                x=s*(.11+i*.24)
                skin('RC400C Front Warnstreifen',[(x-s*.10,cy-.477,2.51),(x+s*.05,cy-.477,2.51),(x+s*.17,cy-.477,2.74),(x+s*.02,cy-.477,2.74)],yellow)
        label('Korb Feuerwehr Hannover','FEUERWEHR HANNOVER',(0,cy-.483,2.78),.115,1.55,ivory,'front')
        label('Korb Typ','RC 400 C',(0,cy+.455,2.50),.085,.65,dark,'rear')
    ROOT['Leiterteile']=5;ROOT['Gelenk_Nennlaenge_m']=3.5;ROOT['Gelenk_Teleskop_Nennlaenge_m']=1.2
    ROOT['RigStatus']='Independent pivots; prototype geometry; no engine control or real kinematics'
