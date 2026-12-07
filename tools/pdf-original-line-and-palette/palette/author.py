# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
from pathlib import Path
import hashlib,json,zlib
P=Path(__file__).resolve().parent
ID="ISO-INDEXED-LOOKUP-STREAMS-01"
palette=bytes([0,0,255,255]);compressed=zlib.compress(palette,9)
assert zlib.decompress(compressed)==palette
indices=[[0,1,2,3],[3,0,1,2]]
def stream(data,extra=""):
    if isinstance(data,str):data=data.encode("ascii")
    return ("<< "+extra+" /Length "+str(len(data))+" >>\nstream\n").encode()+data+b"\nendstream"
content="".join(f"q 64 0 0 32 {x} 32 cm /I{i} Do Q\n" for i,x in enumerate([16,112,208]))
for r,row in enumerate(indices):
    for c,v in enumerate(row):
        if palette[v]==0:content+=f"304 {48-r*16} m "+f"{304+c*16} {48-r*16} m {320+c*16} {48-r*16} l {320+c*16} {64-r*16} l {304+c*16} {64-r*16} l h f\n"
content+="0 g 388 8 4 4 re f\n"
objects=[
b"<< /Type /Catalog /Pages 2 0 R >>",
b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 96] /CropBox [0 0 400 96] /Rotate 0 /Resources << /XObject << /I0 5 0 R /I1 6 0 R /I2 7 0 R >> >> /Contents 4 0 R >>",
stream("0 g\n"+content)]
for cs in ("[/Indexed /DeviceGray 3 <0000FFFF>]","[/Indexed /DeviceGray 3 8 0 R]","[/Indexed /DeviceGray 3 9 0 R]"):
    objects.append(stream("1BC6>\n",f"/Type /XObject /Subtype /Image /Width 4 /Height 2 /BitsPerComponent 2 /ColorSpace {cs} /Decode [0 3] /Interpolate false /Filter /ASCIIHexDecode"))
objects.extend([stream(palette),stream(compressed,"/Filter /FlateDecode")])
data=bytearray(("%PDF-1.7\n% Original MIT "+ID+"\n").encode());offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(data));data.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
start=len(data);data.extend(b"xref\n0 10\n0000000000 65535 f \n")
for off in offsets:data.extend(f"{off:010d} 00000 n \n".encode())
data.extend(f"trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
for i,off in enumerate(offsets,1):assert data[off:].startswith(f"{i} 0 obj\n".encode())
regions=[]
for name,x in [("string",16),("raw-stream",112),("flate-stream",208),("flat",304)]:
    for r,row in enumerate(indices):
        for c,v in enumerate(row):regions.append({"id":f"{name}/r{r}c{c}","rect":[x+c*16+4,48-r*16+4,8,8],"rgb":[palette[v]]*3,"index":v,"cell":name})
    for label,rect in [("left",[x-8,40,4,8]),("right",[x+68,40,4,8]),("below",[x+16,24,32,4]),("above",[x+16,68,32,4])]:regions.append({"id":name+"/"+label,"rect":rect,"rgb":[255]*3,"cell":"paper"})
regions.extend([{"id":"marker","rect":[388,8,4,4],"rgb":[0]*3,"cell":"marker"},{"id":"paper","rect":[376,80,12,8],"rgb":[255]*3,"cell":"paper"}])
models={}
for dpi in (72,144):
    s=dpi//72;models[str(dpi)]={}
    for name in ("literal","omit-raw-stream","omit-flate-stream","reverse-stream-palettes","use-encoded-Flate-bytes"):
        visits=wrong=0
        for r in regions:
            value=r["rgb"][0]
            if r["cell"]=="raw-stream" and name=="omit-raw-stream":value=255
            if r["cell"]=="flate-stream" and name=="omit-flate-stream":value=255
            if r["cell"] in ("raw-stream","flate-stream") and name=="reverse-stream-palettes":value=palette[3-r["index"]]
            if r["cell"]=="flate-stream" and name=="use-encoded-Flate-bytes":value=compressed[r["index"]]
            area=r["rect"][2]*r["rect"][3]*s*s;visits+=area
            if value!=r["rgb"][0]:wrong+=area
        assert wrong==0 if name=="literal" else wrong>0
        models[str(dpi)][name]={"visits":visits,"wrong":wrong}
o={"id":ID,"license":"MIT","pageWidth":400,"pageHeight":96,"clauses":["ISO 32000-1:2008 8.6.6.3 Indexed lookup stream or string","7.4.4 FlateDecode"],"regions":regions,"modelChecks":models,"indices":indices,"paletteHex":palette.hex(),"decodedPaletteBytes":4}
ob=(json.dumps(o,indent=2)+"\n").encode()
(P/"original.pdf").write_bytes(data);(P/"oracle.json").write_bytes(ob)
a={"id":ID,"pdfBytes":len(data),"pdfSha256":hashlib.sha256(data).hexdigest(),"oracleSha256":hashlib.sha256(ob).hexdigest(),"objects":9,"streams":6,"xrefOffsets":offsets,"startxref":start,"sampleHex":"1bc6","paletteHex":palette.hex(),"compressedPaletteHex":compressed.hex(),"compressedPaletteSha256":hashlib.sha256(compressed).hexdigest(),"regions":len(regions),"models":models,"stage":"Frozen before first reference capture"}
(P/"author-freeze.json").write_text(json.dumps(a,indent=2)+"\n");print(json.dumps(a))
