"""Create a standalone pool package from verified v5 registry structure.
Usage: python Rebuild.py original-gamedata.bin hannover-content.bin output_dir
No base game asset data is emitted. All pool content is newly authored.
"""
import collections, hashlib, json, pathlib, struct, sys
U=lambda n:struct.pack('>I',n)
Q=lambda n:struct.pack('>Q',n)
S=lambda s:U(len(s))+s+b'\0'
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(c,msg):
    if not c:raise ValueError(msg)
class Reader:
    def __init__(self,b):self.b=b;self.p=0
    def take(self,n):
        check(0<=n<=len(self.b)-self.p,'truncated registry');x=self.b[self.p:self.p+n];self.p+=n;return x
    def u(self):return struct.unpack('>I',self.take(4))[0]
    def q(self):return struct.unpack('>Q',self.take(8))[0]
    def s(self):
        x=self.take(self.u());check(self.take(1)==b'\0','string terminator');return x

def parse(b):
    r=Reader(b)
    # Header uses a 16-bit string length; 18-byte prefix includes no string terminator.
    check(r.take(18)==b'\xc0\x01\x00\x05\x00\x0bAssetPackage\x00'[:18],'unsupported header')
    name,desc,mount=r.s(),r.s(),r.s(); flag=r.take(1);src={};cached={}
    for _ in range(r.u()):
        g=r.q();t=r.u();check(g==r.q(),'source ID mismatch');rev=r.u();fs=[r.s() for _ in range(9)]
        for _ in range(2):r.take(8*r.u())
        r.take(8);r.s();check(g not in src,'duplicate source');src[g]=(t,rev,fs)
    for _ in range(r.u()):
        g=r.q();check(g==r.q(),'cache ID mismatch');rev=r.u();ext,h=r.s(),r.s();r.take(12*r.u())
        for _ in range(r.u()):r.s();r.s()
        check(g not in cached,'duplicate cache');cached[g]=(rev,ext,h)
    check(r.p==len(b),'unexpected registry trailer');return name,mount,flag,src,cached

def main():
    base,han,out=sys.argv[1:]; out=pathlib.Path(out);raw=pathlib.Path(base).read_bytes(); hraw=pathlib.Path(han).read_bytes();b=parse(raw);h=parse(hraw)
    check(b[0]==b'gamedata' and h[0]==b'content' and b[1]==h[1]==b'em5','unexpected packages')
    check(sum(v[2][0]==b'ai_traffic_lane_world' for v in h[3].values())==2,'current navigation missing')
    package=b'hannover_pooltest'; units={k:'0' for k in ('RW','TLF','DeKon-P','DLK','FLB','TFMB','KF','TFD','TFT','RW_Historic','NEF','RTW','RHC','RHF','IMT','STW','MTW','PHF','PHC','SEKHC','TFSEKD','TSEKR','ASF','EKW','BFZ','BHC')};units['TLF']='1'
    specs=[(2138711081,b'em5_unitpool',b'default',b'hannover_test_units',{'Format':{'Type':'em5_unitpool','Version':'1'},'UnitPool':{'hannover_freeplay_unitpool':units}}),(2138711082,b'em5_eventpool',b'freeplay',b'hannover_test_events',{'Format':{'Type':'em5_eventpool','Version':'1'},'hannover_freeplay_eventpool':{}})]
    sources=[];caches=[];files=[]
    for gid,typ,cat,name,content in specs:
        check(gid not in b[3] and gid not in h[3] and gid not in b[4] and gid not in h[4],'ID collision')
        types={v[0] for v in b[3].values() if v[2][0]==typ};check(len(types)==1,'ambiguous type id');tid=types.pop()
        path=pathlib.Path(typ.decode(),cat.decode(),name.decode()+'.json');data=(json.dumps(content,indent=2,ensure_ascii=True)+'\n').encode(); digest=sha(data).encode();dst=out/'Payload'/path;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
        fields=[typ,cat,name,b'Hannover 0.71.1 test pool',b'',b'0nlyMo',b'',b'',digest]
        # New local source revision 0; no dependencies, derivations or imported source path.
        sources.append(Q(gid)+U(tid)+Q(gid)+U(0)+b''.join(S(x) for x in fields)+U(0)+U(0)+U(0xffffffff)+struct.pack('<f',.5)+S(b''))
        caches.append(Q(gid)+Q(gid)+U(0xffffffff)+S(b'json')+S(digest)+U(0)+U(0));files.append(dict(path=path.as_posix(),sha256=digest.decode().upper(),assetId=str(gid),assetIdHex=Q(gid).hex().upper()))
    # Header is reconstructed from the common version-5 signature; independent package, not a rewrite of content.
    reg=raw[:18]+S(package)+S(b'Hannover isolated pool test')+S(b'em5')+b[2]+U(len(sources))+b''.join(sources)+U(len(caches))+b''.join(caches)
    parsed=parse(reg);check(parsed[0]==package and len(parsed[3])==len(parsed[4])==2,'roundtrip failed')
    for f in files:
        gid=int(f['assetId']);check(parsed[3][gid][2][-1]==parsed[4][gid][2]==f['sha256'].lower().encode(),'hash roundtrip mismatch')
    (out/'Payload'/'asset_package.bin').write_bytes(reg);files.append(dict(path='asset_package.bin',sha256=sha(reg).upper()))
    (out/'Manifest.json').write_text(json.dumps(dict(package=package.decode(),contentHash=sha(hraw).upper(),files=files),indent=2)+'\n');print('original registries parsed:',len(b[3]),len(b[4]),len(h[3]),len(h[4]));print('new package',len(reg),'bytes, two sources and two caches')
if __name__=='__main__':main()
