"""Generate 0.79.2 -> 0.79.3 patch from cumulative package and earlier manifest."""
import zipfile,json,pathlib,sys
r=pathlib.Path(__file__).parent
src=zipfile.ZipFile(r/'Hannover-0.79.3-FRW5-Wappen-Test.zip')
prior=zipfile.ZipFile(sys.argv[1])
prev={m['path']:m['new'] for m in json.loads(prior.read('manifest.json'))}
entries=[];guards=json.loads(src.read('guards.json'))
with zipfile.ZipFile(r/'Hannover-0.79.3-FRW5-Wappen-ab-0.79.2-Test.zip','w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for m in json.loads(src.read('manifest.json')):
  p=m['path']
  if m['new']==prev[p]:guards[p]=prev[p];continue
  assert not m.get('delta')
  m['old']=prev[p];entries.append(m);z.writestr('payload/'+p,src.read('payload/'+p))
 z.writestr('manifest.json',json.dumps(entries,indent=2));z.writestr('guards.json',json.dumps(guards,indent=2));z.writestr('Changelog.txt','0.79.3 from 0.79.2: Hannover city shield, geometry/maps unchanged.\n')
