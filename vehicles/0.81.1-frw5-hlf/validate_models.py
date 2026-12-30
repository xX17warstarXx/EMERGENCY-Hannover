"""Verify GLB integrity, model IDs and independent wheel pivots; not an EM20 integration test."""
import json, struct, math
from pathlib import Path
R=Path(__file__).resolve().parent
fleet={x["id"]:x for x in json.loads((R/"fleet_models.json").read_text())}
for file in sorted((R/"models").glob("*.glb")):
 raw=file.read_bytes();magic,version,n=struct.unpack_from("<4sII",raw)
 assert magic==b"glTF" and version==2 and n==len(raw),file
 pos=12;chunks={}
 while pos<n:
  size,tag=struct.unpack_from("<I4s",raw,pos);pos+=8
  assert pos+size<=n
  chunks[tag]=raw[pos:pos+size];pos+=size
 assert pos==n and b"JSON" in chunks and b"BIN\0" in chunks
 doc=json.loads(chunks[b"JSON"].decode());bin_len=len(chunks[b"BIN\0"])
 for view in doc.get("bufferViews",[]):
  assert view.get("byteOffset",0)+view["byteLength"]<=bin_len
 root=next(x for x in doc["nodes"] if x.get("extras",{}).get("Funkrufname"))
 ident=file.stem;assert ident.replace("-", "/",1) in root["extras"]["Funkrufname"]
 names=[n.get("name","") for n in doc["nodes"]]
 assert sum("PIVOT" in x for x in names)==4
 for marker in ["Econic","Haspel","Heckwarnmarkierung","Windschutzscheiben Funkkennung"]:
  assert any(marker in x for x in names),marker
 assert len(doc["meshes"])>100
 assert all("Kennzeichen" not in name for name in names) if not fleet[ident]["plate"] else any("Kennzeichen" in name for name in names)
 print(ident,"valid GLB, four wheel pivots, confirmed source metadata and separate geometry")
