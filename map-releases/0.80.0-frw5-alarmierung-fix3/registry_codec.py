import struct
class Reader:
 def __init__(self,b):self.b=b;self.p=0
 def take(self,n):assert 0<=n<=len(self.b)-self.p;x=self.b[self.p:self.p+n];self.p+=n;return x
 def u(self):return struct.unpack('>I',self.take(4))[0]
 def q(self):return struct.unpack('>Q',self.take(8))[0]
 def s(self):x=self.take(self.u());assert self.take(1)==b'\0';return x
def parse(b):
 r=Reader(b);header=r.take(18);name,desc,mount=r.s(),r.s(),r.s();flag=r.take(1);src={};cache={}
 for _ in range(r.u()):
  g=r.q();t=r.u();assert g==r.q();rev=r.u();fs=[r.s() for _ in range(9)];deps=[[r.q() for _ in range(r.u())] for _ in range(2)];extra=r.take(8);last=r.s();src[g]=(t,rev,fs,deps,extra,last)
 for _ in range(r.u()):
  g=r.q();assert g==r.q();rev=r.u();ext,h=r.s(),r.s();deps=r.take(12*r.u());meta=[(r.s(),r.s()) for _ in range(r.u())];cache[g]=(rev,ext,h,deps,meta)
 assert r.p==len(b);return header,name,mount,flag,src,cache
