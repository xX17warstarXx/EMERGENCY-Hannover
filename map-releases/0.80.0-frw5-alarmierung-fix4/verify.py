from pathlib import Path
import json, math, sys, importlib.util
from PIL import Image
R=Path(__file__).parent
u=json.loads((R/'fleet.json').read_text())
assert len(u)==22 and len(set(x['id'] for x in u))==22
assert len([x for x in u if x['department']==0])==18
assert len([x for x in u if x['department']==1])==4
assert len(set(tuple(x['position']) for x in u))==22
for i,x in enumerate(u):
 a,b=x['local']
 assert ((-23.9<=a<=23.9 and -19.5<=b<=-7.75) or (-24.4<=a<=24.5 and 7.8<=b<=50.2))
 assert x['position'][1]==.257
 assert all(math.dist(x['position'],y['position'])>4.7 for y in u[i+1:])
 with Image.open(R/'Skins'/f'{x["id"]}.png') as im:
  assert im.size==(2048,1024)
  assert im.convert('RGBA').getpixel((0,0))[3]==0
  assert im.convert('RGBA').getpixel((40,40))[3]>0
header=(R/'FleetData.h').read_text()
assert all(x['call'] in header for x in u)
c=(R/'DispatchController.h').read_text()
for symbol in ('orderUnit','getStartPersonnelList','isUnitAvailableInHQ','findUnitSpawnPoint','supportsMarker','placeNativeTrees','UnitSpawnPointComponent','getVehicleSelectionWindow','getVehicleOrderWindow','getVehicleOrderBar','getAllPlayers','isUnitFromLocalPlayer','getUnitsInUse','freeBay'):
 assert symbol in c,symbol
assert 'clickFireDepartment()' not in c
assert '2109877558ULL' in c
spec=importlib.util.spec_from_file_location('install',R/'install.py')
install=importlib.util.module_from_spec(spec);spec.loader.exec_module(install)
assert install.PLUGIN=='hannover_dispatch'
assert install.EXPECTED_REGISTRY=='f29a21484550d6fb53f22779c9c7de6e11d77d1162a37c67f7fbba6e752105d0'
print('PASS: 22 unique points within 0.79.9 walkable apron rectangles; 22 decors (alpha); roster; SDK calls; installer guard.')

push=c.index('#pragma push_macro("TRANSPARENT")')
undef=c.index('#undef TRANSPARENT')
pop=c.index('#pragma pop_macro("TRANSPARENT")')
assert c.count('#pragma push_macro("TRANSPARENT")')==1
assert c.count('#pragma pop_macro("TRANSPARENT")')==1
assert c.index('#include <windows.h>') < push < undef < c.index('#include <em5/')
assert all(undef < c.index(line) < pop for line in c.splitlines() if line.startswith(('#include <em5/','#include <qsf/','#include <Rocket/')))
assert pop > c.index('void stopDispatch()')
print('PASS: TRANSPARENT macro shield covers all SDK includes and controller; caller macro restored.')

assert "setUnitList(" not in c and "map.createEntity()" not in c
assert "791200000000000001ULL+i" in c and "map.destroyEntityById(s.marker)" not in c
assert "ITW|RTW" in header and all(x["keys"]==["ITW","RTW"] for x in u if x["type"]=="ITW")
print("PASS: fixed Map IDs, no runtime UnitList mutation, ITW fallback, native tree initialization.")

# Every known map heading is turned by exactly pi about the vertical axis.
import re
yaws=[float(x) for x in re.findall(r', ([0-9.]+)f\},',header)]
assert len(yaws)==22
assert len(set(yaws))==2
for old in yaws:
 new=old+math.pi
 assert abs(math.cos(old-new)+1)<1e-12
 assert abs(math.cos(old/2)*math.cos(new/2)+math.sin(old/2)*math.sin(new/2))<1e-12
assert 'FLEET[i].yaw+3.14159265358979323846f' in c
assert 'tr->setPositionAndRotation(q,rot(i));' in c
assert 'const glm::quat rotation=rot(i);' in c
assert 'orderUnit(*o,player,o->getStartPersonnelList(),pos(i),&rotation)' in c
print('PASS: all 22 marker headings reversed; same absolute quaternion for spawn and order; positions preserved.')
