from pathlib import Path
import math, json, csv
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent
# BOS station directories, 28.12.2026. Units, not detachable containers.
rows=[
('05/11-01','ELW','C-Dienst','ELW',0),('05/48-01','HLF 20','5A','HLF20|HLF|TLF',0),('05/48-02','HLF 20','5B','HLF20|HLF|TLF',0),('05/30-01','DLK 23/12','Drehleiter','DLK',0),
('05/27-01','GTLF 10000','Gross-Tankloeschfahrzeug','GTLF10000|GTLF|TLF',0),('05/38-01','TMB 54','Teleskopmast','TMB54|TMB|TFMB',0),('05/53-01','FwK 60','Feuerwehrkran','FWK60|FWK|KF',0),('05/67-01','WLF-K','Wechsellader','WLF-K|WLF',0),
('05/10-01','MZF','Mehrzweckfahrzeug','MZF',0),('05/10-02','KdoW','Hoehenrettung','KdoW|KDOW',0),('05/10-03','KdoW','Fuehrung','KdoW|KDOW',0),('05/10-04','KdoW','B-Dienst Ost','KdoW|KDOW',0),('05/59-01','GW-H','Hoehenrettung','GW-H|GW-Hoehenrettung',0),('05/59-02','GW-KFZ','KFZ-Service','GW-KFZ',0),
('06/11-01','ELW','Hintergrund-Loeschzug','ELW',0),('06/30-01','DLK','Hintergrund-Loeschzug','DLK',0),('06/48-01','HLF 20','6A / Hintergrund','HLF20|HLF|TLF',0),('06/48-02','HLF 20','6B / Hintergrund','HLF20|HLF|TLF',0),
('05/83-01','RTW','Rettungsdienst','RTW',1),('05/83-09','RTW','Reserve','RTW',1),('05/87-01','ITW','Intensivtransport','ITW',1),('05/87-02','ITW','Reserve','ITW',1)]
# Row locations are apron positions, not claimed real-life parking positions.
# Three separated rows. No point lies inside building shells.
coords=[((i-3.5)*5.05,-13.6,'Front '+str(i+1)) for i in range(8)]
coords += [((i-3.5)*5.05,13.3,'Hof Nord '+str(i+1)) for i in range(6)]
coords += [(-22.625+4.75*i,43.2,'Hof Sued '+str(i+1)) for i in range(8)]
A=(.4149979275,.9098223564);B=(.9098223564,-.4149979275)
units=[]
for i,((call,typ,detail,keys,dep),(x,z,place)) in enumerate(zip(rows,coords)):
    wx=-1209+A[0]*x+B[0]*z; wz=-504+A[1]*x+B[1]*z
    yaw=1.9987368518643847+(math.pi if z<0 or z>40 else 0)
    units.append(dict(id=call.replace('/','-'),call='FL Hannover '+call,type=typ,detail=detail,keys=keys.split('|'),department=dep,place=place,local=[x,z],position=[wx,.257,wz],yaw=yaw))
    img=Image.new('RGBA',(2048,1024)); d=ImageDraw.Draw(img)
    bold='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    f=lambda n:ImageFont.truetype(bold,n)
    # Original independent decal panels, white and signal-red with fluorescent accent.
    for y in (28,360):
        d.rounded_rectangle((24,y,2024,y+280),radius=10,fill='#be2028')
        d.rectangle((24,y+196,2024,y+270),fill='#f2f0e9')
        d.polygon([(1430,y),(1610,y),(1335,y+280),(1155,y+280)],fill='#edebdc')
        d.polygon([(1630,y),(1685,y),(1410,y+280),(1355,y+280)],fill='#f7d34e')
        d.text((58,y+30),'FEUERWEHR HANNOVER',font=f(78),fill='#ffffff')
        d.text((62,y+204),('RETTUNGSDIENST' if dep else 'BERUFSFEUERWEHR')+'   /   '+typ,font=f(38),fill='#a72127')
        d.text((1720,y+40),'112',font=f(84),fill='#ffffff')
        d.text((1700,y+205),call,font=f(34),fill='#a72127')
    d.rectangle((24,696,1005,997),fill='#be2028')
    d.text((50,725),'FEUERWEHR',font=f(76),fill='#f7f5eb')
    d.text((50,824),'HANNOVER  /  '+typ,font=f(48),fill='#f7f5eb')
    d.text((50,915),call,font=f(38),fill='#f7f5eb')
    d.rectangle((1040,696,2024,997),fill='#be2028')
    # Rear chevrons, drawn from simple original geometric paths, clipped to panel.
    p=Image.new('RGBA',(984,301),'#be2028'); pd=ImageDraw.Draw(p)
    for k in range(-600,1100,110):
        pd.polygon([(k,0),(k+52,0),(k+352,301),(k+300,301)],fill='#efde58')
    img.alpha_composite(p,(1040,696));d=ImageDraw.Draw(img)
    d.rectangle((1190,785,1874,916),fill='#be2028');d.text((1260,790),'112  |  '+call,font=f(54),fill='white')
    img.quantize(colors=96,method=Image.Quantize.FASTOCTREE).save(R/'Skins'/f'{units[-1]["id"]}.png',optimize=True)
(R/'fleet.json').write_text(json.dumps(units,ensure_ascii=False,indent=2)+'\n')
def lit(s):return json.dumps(s,ensure_ascii=True)
header=['#pragma once','struct HannoverSlot { const char* call; const char* type; const char* detail; const char* keys; int dept; const char* place; float x,y,z,yaw; };','static const HannoverSlot FLEET[] = {']
for u in units:
    header.append('  {'+', '.join([lit(u['call']),lit(u['type']),lit(u['detail']),lit('|'.join(u['keys'])),str(u['department']),lit(u['place'])]+[f'{v:.7f}f' for v in u['position']+[u['yaw']]])+'},')
header.append('};\nstatic const unsigned SLOT_COUNT=sizeof(FLEET)/sizeof(FLEET[0]);\n')
(R/'FleetData.h').write_text('\n'.join(header))
assert len(units)==22
assert all((-23.9<=u['local'][0]<=23.9 and -19.5<=u['local'][1]<=-7.75) or (-24.4<=u['local'][0]<=24.5 and 7.8<=u['local'][1]<=50.2) for u in units)
assert all(math.dist(a['position'],b['position'])>4.7 for i,a in enumerate(units) for b in units[i+1:])
print('22 slots, 22 original RGBA decal atlases.')
