import zipfile,json,hashlib,struct,io,sys
sha=lambda v:hashlib.sha256(v).hexdigest()
full,*patches=sys.argv[1:]
with zipfile.ZipFile(full) as z:
 state={n.removeprefix('emergency_hannover/'):z.read(n) for n in z.namelist() if n.startswith('emergency_hannover/') and not n.endswith('/')}
def delta(old,b):
 r=io.BytesIO(b);assert r.read(4)==b'HND1';o=io.BytesIO()
 for count in range(100000):
  op=r.read(1)
  if op==b'E':assert not r.read();return o.getvalue()
  if op==b'C':
   p,n=struct.unpack('<QQ',r.read(16));assert p+n<=len(old) and n>0;o.write(old[p:p+n])
  elif op==b'L':
   n=struct.unpack('<Q',r.read(8))[0];v=r.read(n);assert len(v)==n and n>0;o.write(v)
  else:raise ValueError(op)
 raise ValueError('too many operations')
for p in patches:
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  manifest=json.loads(z.read('manifest.json'));guards=json.loads(z.read('guards.json')) if 'guards.json' in z.namelist() else {}
  for k,v in guards.items():assert sha(state[k])==v,(k,v)
  before=state.copy();expected={e['path'] for e in manifest}
  for e in manifest:
   k=e['path'];v=state.get(k)
   assert ('absent' if v is None else sha(v))==e['old'],k
   blob=z.read('payload/'+k)
   state[k]=delta(v,blob) if e.get('delta') else blob
   assert sha(state[k])==e['new'],k
  assert {k for k in before.keys()|state.keys() if before.get(k)!=state.get(k)}==expected
  assert all(sha(state[k])==v for k,v in guards.items())
  restored=state.copy()
  for k in expected:
   if k in before:restored[k]=before[k]
   else:restored.pop(k)
  assert restored==before
  print(p,'OK',len(manifest),'assets,',len(guards),'guards, simulated rollback OK')
