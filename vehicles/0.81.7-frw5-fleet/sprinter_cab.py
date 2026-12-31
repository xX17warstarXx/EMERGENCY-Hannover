"""Original curved VS30 exterior; parametrically fitted panels, no donor meshes.
Profiles in metres approximate the 2022 photographed Hannover vehicle."""
def sculpted_sprinter(d,a,boxa,front,r,orange,reflect,blackgloss):
    # z, center front setback, front half width, corner setback, side half width.
    rows=[
      (.43,.20,.74,.21,.87),(.46,.065,.80,.23,.92),
      (.51,.025,.83,.23,.95),(.59,.005,.85,.25,.965),
      (.69,.006,.875,.24,.975),(.79,.025,.89,.23,.986),
      (.88,.07,.90,.235,.995),(.98,.075,.905,.23,1.005),
      (1.09,.105,.91,.235,1.006),(1.17,.155,.92,.21,1.005),
      (1.20,.24,.91,.19,1.004),(1.24,.47,.90,.16,1.002),
      (1.28,.76,.89,.14,1.000),(1.32,.93,.87,.13,.998),
      (1.40,1.025,.865,.12,.996),(1.49,1.08,.86,.12,.995),
      (1.65,1.20,.855,.115,.988),(1.83,1.34,.843,.11,.975),
      (2.01,1.48,.825,.105,.957),(2.18,1.615,.802,.10,.928),
      (2.28,1.68,.785,.10,.912),(2.37,1.76,.765,.105,.89),
      (2.45,1.86,.735,.105,.86),(2.51,1.98,.67,.085,.81),
      (2.55,2.14,.47,.04,.68),(2.565,2.27,.20,.015,.42)]
    nc3=d['family']=='sprinter_nc3'
    if nc3:
        # NCV3 generation: more upright nose, taller individual front lamps.
        rows=[(z,f*(.91 if z<1.32 else 1),w*.985,c*1.12,side) for z,f,w,c,side in rows]
    def val(z,i):
        if z<=rows[0][0]:return rows[0][i]
        if z>=rows[-1][0]:return rows[-1][i]
        j=next(j for j in range(len(rows)-1) if rows[j][0]<=z<=rows[j+1][0])
        x0,x1=rows[j][0],rows[j+1][0];h=x1-x0;t=(z-x0)/h;y0,y1=rows[j][i],rows[j+1][i]
        def m(k):
            if k==0:return (rows[1][i]-rows[0][i])/(rows[1][0]-rows[0][0])
            if k==len(rows)-1:return (rows[k][i]-rows[k-1][i])/(rows[k][0]-rows[k-1][0])
            l=(rows[k][i]-rows[k-1][i])/(rows[k][0]-rows[k-1][0]);r0=(rows[k+1][i]-rows[k][i])/(rows[k+1][0]-rows[k][0])
            return 0 if l*r0<=0 else 2*l*r0/(l+r0)
        return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*h*m(j)+(-2*t**3+3*t*t)*y1+(t**3-t*t)*h*m(j+1)
    def fy(x,z):return a+val(z,1)+val(z,3)*(abs(x)/max(.01,val(z,2)))**2.5
    def fpos(x,z,off=.006):return (x,fy(x,z)-off,z)
    def sx(y,z):
        f=a+val(z,1)+val(z,3);t=max(0,min(1,(y-f)/max(.001,boxa-f)))
        # Rapidly merge rounded nose into the broad side, and round rear pillar.
        return val(z,2)+(val(z,4)-val(z,2))*(1-(1-t)**5)-.017*t**6
    def spos(s,y,z,off=.007):return (s*(sx(y,z)+off),y,z)
    zs=[]
    for j in range(len(rows)-1):
        for k in range(3):zs.append(rows[j][0]+(rows[j+1][0]-rows[j][0])*k/3)
    zs.append(rows[-1][0]); nfront=36;nside=16
    verts=[]
    for z in zs:
        w=val(z,2)
        xs=[w*(-1+2*k/nfront) for k in range(nfront+1)]
        verts.extend([(x,fy(x,z),z) for x in xs])
        ystart=fy(w,z)
        yy=[ystart+(boxa+.035-ystart)*k/nside for k in range(1,nside+1)]
        verts.extend([(sx(y,z),y,z) for y in yy])
        verts.extend([(-sx(boxa+.035,z),boxa+.035,z)])
        verts.extend([(-sx(y,z),y,z) for y in yy[-2::-1]])
    n=nfront+1+2*nside
    faces=[tuple(reversed(range(n)))]; fm=[0]
    for j in range(len(zs)-1):
        z=(zs[j]+zs[j+1])/2
        for k in range(n):
            faces.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
            # White bumper moulding integrated into the body; hood remains orange.
            fm.append(1 if z<.82 and k<nfront else 0)
    faces.append(tuple((len(zs)-1)*n+k for k in range(n)));fm.append(0)
    body=obj('Sprinter Kabine tragende Schale',verts,faces,orange);body.data.materials.append(ivory)
    for p,m in zip(body.data.polygons,fm):p.material_index=m;p.use_smooth=(len(p.vertices)==4)
    # A bilinear patch with many small quads, transformed to exact surface.
    def patch(name,corners,mapper,material,nu=14,nv=10):
        vs=[]
        for i in range(nv+1):
            t=i/nv
            for j in range(nu+1):
                u=j/nu
                p=[(1-t)*((1-u)*corners[0][k]+u*corners[1][k])+t*((1-u)*corners[3][k]+u*corners[2][k]) for k in (0,1)]
                vs.append(mapper(*p))
        fs=[(i*(nu+1)+j,i*(nu+1)+j+1,(i+1)*(nu+1)+j+1,(i+1)*(nu+1)+j) for i in range(nv) for j in range(nu)]
        o=obj(name,vs,fs,material)
        for p in o.data.polygons:p.use_smooth=True
        return o
    def frontpatch(n,coords,m,off=.007,nu=14,nv=10):
        return patch(n,coords,lambda x,z:fpos(x,z,off),m,nu,nv)
    def sidepatch(n,s,coords,m,off=.007,nu=14,nv=10):
        return patch(n,coords,lambda y,z:spos(s,y,z,off),m,nu,nv)
    def frontline(n,pts,rad,m,off=.012):
        for p,q in zip(pts,pts[1:]):rod(n,fpos(*p,off),fpos(*q,off),rad,m,10)
    def sideline(n,s,pts,rad,m,off=.013):
        for p,q in zip(pts,pts[1:]):rod(n,spos(s,*p,off),spos(s,*q,off),rad,m,9)
    # Glass and black ceramic frit, rounded edges are modelled by a shaped patch.
    frontpatch('Windschutzscheibe Gummidichtung',[(-.79,1.395),(.79,1.395),(.748,2.205),(-.748,2.205)],black,.010,28,22)
    frontpatch('Windschutzscheibe VS30',[(-.767,1.425),(.767,1.425),(.722,2.177),(-.722,2.177)],glass,.013,28,22)
    frontpatch('Sonnenblende Keramik',[(-.76,2.205),(.76,2.205),(.70,2.415),(-.70,2.415)],blackgloss,.010,22,10)
    # Convert editable vector type to a mesh then wrap each glyph onto the curved surface.
    def lettering(n,t,z,size,width,vertical,m,off=.017):
        o=label(n,t,(0,0,0),size,width,m,'roof')
        bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        vs=[fpos(v.co.x*o.scale.x,z+v.co.y*o.scale.y*vertical,off) for v in me.vertices]
        fs=[tuple(p.vertices) for p in me.polygons];obj(n+' gewoelbt',vs,fs,m)
        bpy.data.meshes.remove(me);bpy.data.objects.remove(o,do_unlink=True)
    lettering('Dachblende Rettungsdienst','Rettungsdienst',2.30,.175,1.41,.63,reflect)
    # Shape follows front profile, not a floating hood plate.
    lettering('Motorhaube FEUERWEHR','FEUERWEHR',1.272,.128,1.03,.22,reflect)
    lettering('Motorhaube HANNOVER','HANNOVER',1.249,.128,1.00,.22,reflect)
    for s in (-1,1):
        frontpatch('Motorhaube gelb Streifen',[(s*.37,1.214),(s*.47,1.214),(s*.58,1.30),(s*.48,1.30)],reflect,.008,10,14)
        # Curving white fascia at grille and front fender.
        frontpatch('Frontmaske weiss',[(s*.49,.79),(s*.86,.79),(s*.90,1.19),(s*.55,1.15)],ivory,.012,16,16)
        # Swept headlamp pods, three nested curved surfaces.
        frontpatch('Scheinwerfer Gehaeuse',[(s*.56,.94),(s*.87,.965),(s*.902,1.19),(s*.56,1.12)] if nc3 else [(s*.57,.99),(s*.87,1.055),(s*.904,1.184),(s*.56,1.128)],black,.019,18,9)
        frontpatch('Klarglas Scheinwerfer',[(s*.58,.97),(s*.85,.99),(s*.877,1.167),(s*.58,1.10)] if nc3 else [(s*.588,1.013),(s*.855,1.07),(s*.877,1.164),(s*.583,1.116)],glasslight,.024,18,9)
        for x,z,rad in [(s*.67,1.078,.041),(s*.79,1.102,.031)]:
            p=fpos(x,z,.034);q=(p[0],p[1]-.020,p[2]);rod('LED Projektorlinsen',p,q,rad,silver,24);rod('LED weiss',q,(q[0],q[1]-.008,q[2]),rad*.68,white,20)
        frontline('LED Tagfahrlicht',[(s*(.595+i*.24/12),1.033+i*.057/12) for i in range(13)],.008,white,.041)
        # White lower sill and real wheel arch ring; no painted panel floating across tire.
        ycut=front+.447
        sidepatch('Kabine Unterkante weiss',s,[(ycut,.46),(boxa-.01,.46),(boxa-.01,.815),(ycut,.815)],ivory,.010,20,10)
        for j in range(48):
            t0=math.pi*j/48;t1=math.pi*(j+1)/48
            pts=[(front+.445*math.cos(t0),r+.445*math.sin(t0)),(front+.445*math.cos(t1),r+.445*math.sin(t1)),(front+.505*math.cos(t1),r+.505*math.sin(t1)),(front+.505*math.cos(t0),r+.505*math.sin(t0))]
            if min(y for y,z in pts)>a+.34 and min(z for y,z in pts)>.46:
                sidepatch('Fender weisse Kontur',s,pts,ivory,.011,2,2)
        # Window and door lines follow curved side, including lower mirror triangular panel.
        sidepatch('Sprinter Tuerfenster Dichtung',s,[(a+1.30,1.46),(boxa-.12,1.46),(boxa-.11,2.16),(a+1.785,2.16)],black,.013)
        sidepatch('Sprinter Tuerfenster',s,[(a+1.365,1.505),(boxa-.17,1.505),(boxa-.165,2.12),(a+1.815,2.12)],glass,.018,20,12)
        sideline('Tuerfalz vorn',s,[(a+1.285,1.45),(a+1.31,1.23),(a+1.35,.97)],.004,dark)
        sideline('Tuerfalz hinten',s,[(boxa-.095,.46),(boxa-.095,.80),(boxa-.095,1.18),(boxa-.095,1.46),(boxa-.095,2.18)],.004,dark)
        x=s*(sx(boxa-.23,1.37)+.016)
        cube('Tuergriff Griffmulde',(x,boxa-.23,1.37),(.026,.177,.065),dark,.020)
        cube('Tuergriff',(x+s*.015,boxa-.23,1.37),(.043,.144,.035),black,.014)
        # Reflective cab stripes follow panel curvature, not planar overlays.
        sidepatch('Hannover Kabinenfolie',s,[(a+1.40,.815),(a+1.64,.815),(a+2.01,1.45),(a+1.75,1.45)],reflect,.009)
        sidepatch('Hannover Kabinenfolie fein',s,[(a+1.71,.815),(a+1.75,.815),(a+2.12,1.45),(a+2.08,1.45)],reflect,.010)
        # Mirror pods with rounded housing and divided mirrors.
        rod('Spiegelhalter',spos(s,a+1.40,1.54,.005),(s*1.155,a+1.30,1.62),.040,black,20)
        cube('Sprinter Aussenspiegel',(s*1.185,a+1.30,1.735),(.16,.23,.35),black,.075)
        cube('Spiegelglas oben',(s*1.188,a+1.429,1.795),(.115,.015,.19),glasslight,.025)
        cube('Spiegelglas unten',(s*1.188,a+1.429,1.625),(.10,.015,.093),glasslight,.018)
        crest(s,2*sx(a+1.565,1.39),a+1.565,1.39)
        # Fog light and LED emergency flasher.
        x=s*.70;z=.655;p=fpos(x,z,.018)
        rod('Nebelscheinwerfer Einfassung',p,(p[0],p[1]-.027,p[2]),.060,dark,28)
        rod('Nebelscheinwerfer',(p[0],p[1]-.029,p[2]),(p[0],p[1]-.039,p[2]),.038,white,24)
        p=fpos(s*.405,.89,.05);cube('Hänsch Sputnik Frontblitzer',p,(.10,.026,.043),bluehi,.008)
    # Curved, tapered grille. The 3-point emblem, chrome ribs and air slots are separate meshes.
    frontpatch('Sprinter Grill Chromrahmen',[(-.43,.78),(.43,.78),(.565,1.145),(-.565,1.145)],chrome,.022,30,18)
    frontpatch('Sprinter Grill Einsatz',[(-.407,.81),(.407,.81),(.536,1.117),(-.536,1.117)],blackgloss,.027,30,18)
    for z,ww in ([(.85,.40),(.93,.43),(1.01,.46),(1.09,.49)] if nc3 else [(.865,.42),(.947,.46),(1.031,.50)]):
        frontline('Grill Doppel Lamelle',[(-ww+2*ww*i/28,z) for i in range(29)],.023,black,.038)
        frontline('Grill Zierkante',[(-ww+2*ww*i/28,z+.009) for i in range(29)],.007,chrome,.064)
    ring_logo('Mercedes Stern',fy(0,.965)-.095,.965,.13,'Mercedes-Benz')
    frontpatch('Lufteinlass unten',[(-.33,.525),(.33,.525),(.48,.69),(-.48,.69)],blackgloss,.017,20,10)
    for i in range(-5,6):
        x=i*.061;frontline('Lufteinlass Streben',[(x,.54),(x,.59),(x,.66)],.008,black,.028)
    frontline('Orange Frontschuerze',[(-.73+1.46*i/24,.485) for i in range(25)],.022,orange,.018)
    plate(d,fy(0,.49)-.048,.48,'front')
    # Wiper arms and blades follow curved glass.
    for s in (-1,1):
        frontline('Scheibenwischer Arm',[(s*.51,1.427),(s*.39,1.49),(s*.14,1.55)],.009,black,.025)
        frontline('Scheibenwischer Blatt',[(s*.46,1.525),(s*.25,1.565),(s*.04,1.60)],.006,black,.027)
    return body
