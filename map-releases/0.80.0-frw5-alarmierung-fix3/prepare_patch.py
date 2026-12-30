"""Generate an installable 0.79.12 delta ZIP solely from the hash-checked local mod.
Read-only for game directory. No original game asset is copied or modified."""
from pathlib import Path
import array, copy, hashlib, io, json, math, os, re, struct, sys, tempfile, zipfile, zlib
from registry_codec import Reader, parse

R=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('EMERGENCY_HANNOVER_PROJECT',r'E:\Steam\steamapps\common\EMERGENCY 20\data\emergency_hannover'))
MESH='content/mesh/default/h56_building.mesh'
REG='content/asset_package.bin'
MAP='content/map/default/hannover.bin'
OLD_MESH='aae812fe6446dcee8d1313a1da1b4d24ec05c379b90a0e507ba54f123f9c701c'
OLD_REG='875948161cd66ca641ff3917b25c634cd537ad92370175ac7cfffd0af2d58c17'
NEW_REG='f29a21484550d6fb53f22779c9c7de6e11d77d1162a37c67f7fbba6e752105d0'
OUT='Hannover-0.79.12-FRW5-Spawn-Baeume-Test.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
def check(ok,msg):
 if not ok: raise RuntimeError(msg)
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
def prop(n,v):
 b=S(n.encode())+v;return U(len(b))+b
def comp(*p):
 b=bytes([len(p)])+b''.join(p);return U(len(b))+b
def vec(p):return U(0xcac349a2)+struct.pack('<ddd',*p)
def quat(yaw):return U(0x7c80a2f6)+struct.pack('<dddd',math.cos(yaw/2),0,math.sin(yaw/2),0)
def byte_delta(old,keep=5895648,newn=5959188,removed=38664):
 # OGRE mesh structure verified against the exact 0.79.11 mesh SHA.
 oldn=struct.unpack_from('<I',old,49)[0]
 check(oldn-newn==removed*3,'Unerwartete Baumgeometrie')
 p=123+oldn*32
 firstEnd=p+struct.unpack_from('<I',old,p+2)[0]
 secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0]
 check(old[firstEnd+6:firstEnd+17]==b'2138711202\n','Materialabschnitt fehlt')
 check(p<firstEnd<secondEnd<len(old),'Mesh Chunk-Grenzen ungueltig')
 inds=array.array('I',range(keep,newn))
 check(inds.itemsize==4,'32-Bit-Indices fehlen')
 if sys.byteorder!='little':inds.byteswap()
 count=newn-keep
 newsub=CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,count,True)+inds.tobytes()+CH(0x4010,struct.pack('<H',4)))
 vertexchange=(newn-oldn)*32
 change=vertexchange+len(newsub)-(secondEnd-firstEnd);head=bytearray(old[:123])
 for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:
  struct.pack_into('<I',head,off,struct.unpack_from('<I',head,off)[0]+inc)
 struct.pack_into('<I',head,49,newn)
 recipe=bytearray(b'HND1');h=hashlib.sha256()
 def literal(v):
  v=bytes(v);h.update(v);recipe.extend(b'L'+struct.pack('<Q',len(v))+v)
 def reuse(o,l):
  if l:h.update(memoryview(old)[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
 literal(head);reuse(123,newn*32);reuse(p,firstEnd-p);literal(newsub)
 reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
 return bytes(recipe),h.hexdigest()
def entries(reg,b,new_mesh_hash,old_mesh_hash=OLD_MESH):
 # Complete unit lists in immutable prefabs, no dynamic lists or binary array overrides.
 fleet=json.loads((R/'fleet.json').read_text())
 header=(R/'FleetData.h').read_text()
 rows=re.findall(r'\{"([^"]+)", "([^"]+)", "([^"]+)", "([^"]+)", (\d+), "([^"]+)", ([-\d.]+)f, ([-\d.]+)f, ([-\d.]+)f, ([-\d.]+)f\}',header)
 check(len(rows)==len(fleet)==22,'22 Spawnpunkte erwartet')
 _,_,_,_,sources,cache=parse(reg)
 def asset(newid,template,name,data,deps):
  t,rev,fs,ds,extra,last=copy.deepcopy(sources[template]);fs[2]=name.encode();fs[3]=b'Hannover FRW5 fixed unit entry';fs[5]=b'0nlyMo';fs[8]=sha(data).encode();ds=[deps,[]];sources[newid]=(t,rev,fs,ds,extra,last)
  rev,ext,digest,dep,meta=cache[template];cache[newid]=(rev,ext,sha(data).encode(),b'',[])
 t,rev,fs,ds,extra,last=sources[2109877574];fs[8]=new_mesh_hash.encode();sources[2109877574]=(t,rev,fs,ds,extra,last)
 rev,ext,digest,dep,meta=cache[2109877574];check(digest.decode()==old_mesh_hash,'Registry-Meshhash stimmt nicht');cache[2109877574]=(rev,ext,new_mesh_hash.encode(),dep,meta)
 n=struct.unpack_from('>I',b,38)[0];end=42+n*8;u=zlib.decompress(b[end+12:]);reserves=dict(struct.iter_unpack('>II',b[42:end]));p=0x36;count=struct.unpack_from('>I',u,0x32)[0];check(count==172,'Unerwartete Kartenobjektzahl')
 descs=[];recs=[];existing_ids=set()
 for _ in range(count):
  start=p;eid,q,cn=struct.unpack_from('>QBH',u,p);p+=11+4*cn;check(u[p:p+4]==U(0),'Unerwartete Map-Hierarchie');p+=4
  descs.append(u[start:p]);existing_ids.add(eid)
 for _ in range(count):
  sz=struct.unpack_from('>I',u,p)[0];recs.append(u[p:p+4+sz]);p+=4+sz
 check(p==len(u),'Map-Ende ungueltig')
 old_desc=b''.join(descs);old_rec=b''.join(recs)
 ids=[fnv(c) for c in ('qsf::MetadataComponent','qsf::TransformComponent','em5::UnitSpawnPointComponent')]
 payload={};markers=[]
 for i,row in enumerate(rows):
  call,typ,detail,keys,dept,place,*coordinates=row;x,y,z,yaw=map(float,coordinates)
  check(call==fleet[i]['call'] and math.dist((x,y,z),fleet[i]['position'])<.001,'Fahrzeugdaten inkonsistent')
  keylist=keys.split('|');gid=2138711300+i;pid=3500811000+i;eid=791200000000000001+i;name='H07912_spawn_%02d'%i
  check(gid not in sources and eid not in existing_ids,'ID-Kollision')
  data=(json.dumps({'Format':{'Type':'prefab','Version':'2','DifferenceToDefault':'true'},'Prototypes':{str(pid):{'qsf::MetadataComponent':{'Name':name},'qsf::TransformComponent':'','em5::UnitSpawnPointComponent':{'UnitList':keylist}}}},indent=4)+'\n').encode()
  asset(gid,2138711207,name,data,[])
  payload['content/prefab/default/'+name+'.json']=data
  descs.append(Q(eid)+b'\0'+struct.pack('>H',len(ids))+b''.join(U(c) for c in ids)+U(0))
  meta=comp(prop('Prefab',U(0xaa802c0b)+S(str(gid).encode())),prop('Prototype',S(str(pid).encode())),prop('Name',S(name.encode())),prop('LayerId',U(0)))
  tr=comp(prop('Position',vec((x,y,z))),prop('Rotation',quat(yaw)))
  rec=Q(pid)+Q(gid)+meta+tr+comp();recs.append(U(len(rec))+rec)
  for c in ids:reserves[c]=reserves.get(c,0)+1
  markers.append({'slot':i,'call':call,'keys':keylist,'entity_id':eid,'prefab_id':gid,'position':[x,y,z]})
 check(b''.join(descs[:count])==old_desc and b''.join(recs[:count])==old_rec,'Bestehende Kartenobjekte veraendert')
 raw=u[:0x32]+U(len(descs))+b''.join(descs)+b''.join(recs);packed=zlib.compress(raw,9)
 newmap=b[:34]+U(struct.unpack_from('>I',b,34)[0]+len(rows))+U(len(reserves))+b''.join(U(k)+U(v) for k,v in sorted(reserves.items()))+b[end:end+4]+U(len(raw))+U(len(packed))+packed
 check(zlib.decompress(newmap[42+len(reserves)*8+12:])==raw,'Map-Rekompression')
 r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
 def sr(g,x):
  t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
 def cr(g,x):
  rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
 newreg=head+U(len(sources))+b''.join(sr(k,v) for k,v in sources.items())+U(len(cache))+b''.join(cr(k,v) for k,v in cache.items());check(parse(newreg)[4:]==(sources,cache),'Registry-Rekompression')
 payload[REG]=newreg;payload[MAP]=newmap
 return payload,markers
def hash_path(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 guards=json.loads((R/'base_guards.json').read_text())
 base={**guards,MESH:OLD_MESH,REG:OLD_REG}
 print('Pruefe unveraenderten Kartenstand 0.79.11:',PROJECT,flush=True)
 for path,want in base.items():
  p=PROJECT/path
  check(p.is_file() and hash_path(p)==want,'Falscher Kartenstand oder Datei fehlt: '+path)
 old=(PROJECT/MESH).read_bytes();check(sha(old)==OLD_MESH,'Mesh waehrend Pruefung geaendert')
 reg=(PROJECT/REG).read_bytes();b=(PROJECT/MAP).read_bytes()
 check(sha(reg)==OLD_REG and sha(b)==base[MAP],'Karte waehrend Pruefung geaendert')
 recipe,newhash=byte_delta(old);del old
 payload,markers=entries(reg,b,newhash)
 check(sha(payload[REG])==NEW_REG,'Neuer Registry-Hash weicht von vorigem geprüften Build ab. Nichts installiert.')
 payload[MESH]=recipe
 manifest=[{'path':MESH,'old':OLD_MESH,'new':newhash,'delta':True},{'path':REG,'old':OLD_REG,'new':sha(payload[REG])},{'path':MAP,'old':base[MAP],'new':sha(payload[MAP])}]
 for path,data in payload.items():
  if path not in (MESH,REG,MAP):
   check(not (PROJECT/path).exists(),'Neue Prefab-Datei existiert bereits: '+path)
   manifest.append({'path':path,'old':'absent','new':sha(data)})
 guards={k:v for k,v in base.items() if k not in payload}
 out=R/OUT
 fd,tmp=tempfile.mkstemp(suffix='.zip',dir=R);os.close(fd);tmp=Path(tmp)
 try:
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('manifest.json',json.dumps(manifest,indent=2));z.writestr('guards.json',json.dumps(guards,indent=2))
   for p,v in payload.items():z.writestr('payload/'+p,v)
   z.writestr('Changelog.txt','0.79.12: 22 statische Spawns; alte Modellbaeume entfernt. Native Baeume werden durch zugehoerigen SDK-Fix3 geladen.')
  with zipfile.ZipFile(tmp) as z:check(z.testzip() is None,'ZIP fehlerhaft')
  os.replace(tmp,out)
 finally:tmp.unlink(missing_ok=True)
 print('FERTIG: '+str(out))
 print('Der Spielordner wurde nicht veraendert. ZIP im Launcher als lokales Update installieren.')
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit('FEHLER: '+str(e))
