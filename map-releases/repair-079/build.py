"""Reconstruct the public 0.79.0 full map from verified public 0.71 and FRW5 delta.
The public plugin and project metadata remain at the previously released 0.71 state.
No developer-only pool package or test DLL is distributed.
"""
import argparse, hashlib, io, json, pathlib, struct, zipfile

ROOT = pathlib.Path(__file__).resolve().parent
STABLE_SHA = "e8c30d0b40d1bd56a18e6ae049497786784968bc7ccdd5bb5b17b731b701ff19"
PATCH_SHA = "0c5845b1de71e51768ea9e5e2c04254496fe2cbd946a96846038e8266615a341"
OVERLAY_SHA = "02283b03533648774d23e987ac38a385b47fabdd4c75d355f503321f375085be"
PREFIX = "emergency_hannover/"
OVERLAY_NAMES = {
    "content/asset_package.bin", "content/map/default/hannover.bin",
    "content/mesh/default/h56_railway.mesh", "content/mesh/default/h56_waterway.mesh",
    "content/ai_traffic_lane_world/hannover/hannover0.bin",
    "content/ai_traffic_lane_world/hannover/hannover1.bin",
}
def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok, message):
    if not ok: raise ValueError(message)
def verify_file(path, digest):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""): h.update(chunk)
    require(h.hexdigest() == digest, f"Unexpected SHA256: {path}")
def delta(old, recipe):
    r = io.BytesIO(recipe)
    require(r.read(4) == b"HND1", "Bad delta magic")
    out = io.BytesIO()
    def number():
        raw = r.read(8)
        require(len(raw)==8,"Truncated delta")
        return struct.unpack("<Q", raw)[0]
    for _ in range(100000):
        op = r.read(1)
        if op == b"E":
            require(not r.read(1),"Trailing delta data")
            return out.getvalue()
        if op == b"C":
            offset, length = number(), number()
            require(length > 0 and offset+length <= len(old),"Invalid reference")
            out.write(old[offset:offset+length])
        elif op == b"L":
            length = number()
            require(0 < length <= len(recipe),"Invalid literal length")
            b = r.read(length)
            require(len(b)==length,"Truncated literal")
            out.write(b)
        else: raise ValueError("Unknown delta operation")
        require(out.tell() <= 2**31,"Excessive output")
    raise ValueError("Too many operations")

def build(stable, patch, overlay, output):
    verify_file(stable, STABLE_SHA)
    verify_file(patch, PATCH_SHA)
    verify_file(overlay, OVERLAY_SHA)
    with zipfile.ZipFile(stable) as src, zipfile.ZipFile(patch) as pa, zipfile.ZipFile(overlay) as ov:
        require(set(ov.namelist()) == OVERLAY_NAMES,"Unexpected overlay files")
        names = {x[len(PREFIX):] for x in src.namelist() if x.startswith(PREFIX)}
        replaced = {k: ov.read(k) for k in OVERLAY_NAMES}
        names |= replaced.keys()
        def get(k):
            return replaced[k] if k in replaced else src.read(PREFIX+k)
        for k, expected in json.loads(pa.read("guards.json")).items():
            require(sha(get(k)) == expected, f"Guard mismatch: {k}")
        for item in json.loads(pa.read("manifest.json")):
            k = item["path"]
            old = get(k) if k in names else None
            require(("absent" if old is None else sha(old)) == item["old"], f"Base mismatch: {k}")
            data = pa.read("payload/"+k)
            if item.get("delta"): data = delta(old, data)
            require(sha(data) == item["new"], f"Output mismatch: {k}")
            replaced[k] = data
            names.add(k)
        project = json.loads(get("project.json"))
        require(project["Properties"]["Name"] == "emergency_hannover","Incorrect project")
        require(project["AssetPackages"] == ["content"],"Unexpected test asset packages")
        require(all(k.startswith("content/") or k in ("project.json","x64/hannover_bridge.dll") for k in names),"Unsupported archive path")
        output.parent.mkdir(parents=True,exist_ok=True)
        hashes = {}
        with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=8) as dst:
            for k in sorted(names):
                b = get(k)
                hashes[PREFIX+k] = sha(b)
                info = zipfile.ZipInfo(PREFIX+k,(2026,12,28,0,0,0))
                info.compress_type=zipfile.ZIP_DEFLATED
                dst.writestr(info,b,compresslevel=8)
            dst.writestr("SHA256.json",json.dumps(hashes,indent=2,sort_keys=True))
            dst.writestr("Changelog.txt","0.79.0 - Full map distribution repair\n(+) Full package for Launcher 0.40.2; existing project backed up.\n(/) All content files from the verified 0.79.0 reference plus FRW5.\n(/) Public 0.71 plugin and project metadata retained; developer-only pool tests excluded.\n")
    with zipfile.ZipFile(output) as dst:
        require(dst.testzip() is None,"CRC check failed")
        for k, h in hashes.items(): require(sha(dst.read(k))==h,f"Output verification failed: {k}")
    print(f"{output}: {output.stat().st_size} bytes, {len(hashes)} project files")

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--stable",type=pathlib.Path,required=True)
    p.add_argument("--patch",type=pathlib.Path,default=ROOT.parent/"Hannover-0.79.0-FRW5.zip")
    p.add_argument("--overlay",type=pathlib.Path,default=ROOT/"export-overlay.zip")
    p.add_argument("--output",type=pathlib.Path,required=True)
    a=p.parse_args()
    build(a.stable,a.patch,a.overlay,a.output)
