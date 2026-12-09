# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,re,zlib,struct
from pypdf import PdfReader
p=Path(__file__).resolve().parent
b=(p/"original.pdf").read_bytes()
freeze=json.loads((p/"public-input-hashes.json").read_text())
for n,m in freeze["files"].items():
 data=(p/n).read_bytes()
 assert len(data)==m["bytes"] and hashlib.sha256(data).hexdigest()==m["sha256"],n
o=json.loads((p/"oracle.json").read_text());proof=json.loads((p/"model-proof.json").read_text())
assert b.isascii() and b.count(b"\nendobj\n")==6
xref=int(re.search(rb"startxref\n([0-9]+)\n%%EOF\n$",b).group(1))
assert b[xref:xref+5]==b"xref\n" and xref==proof["structure"]["startxref"]
for i,off in enumerate(proof["structure"]["offsets"],1):
 assert b[off:].startswith((str(i)+" 0 obj\n").encode())
 assert (str(off).zfill(10)+" 00000 n \n").encode() in b[xref:]
streams=list(re.finditer(rb"/Length ([0-9]+) >>\nstream\n",b))
assert len(streams)==3
for m,length in zip(streams,proof["structure"]["stream_lengths"]):
 assert int(m.group(1))==length and b[m.end()+length:].startswith(b"endstream")
doc=PdfReader(p/"original.pdf",strict=True)
assert len(doc.pages)==1 and list(doc.pages[0].cropbox)==[0,0,400,144]
im=doc.pages[0]["/Resources"]["/XObject"]
pred=im["/Pred"].get_object();rawim=im["/Raw"].get_object()
assert list(pred["/Filter"])==["/ASCIIHexDecode","/FlateDecode"]
dp=pred["/DecodeParms"]
assert str(dp[0])=="NullObject" or dp[0].__class__.__name__=="NullObject"
params=dp[1]
assert {k:int(params[k]) for k in ["/Predictor","/Colors","/BitsPerComponent","/Columns"]}=={"/Predictor":14,"/Colors":3,"/BitsPerComponent":8,"/Columns":5}
for imdict in [pred,rawim]:
 assert imdict["/Width"]==5 and imdict["/Height"]==4 and imdict["/BitsPerComponent"]==8 and imdict["/ColorSpace"]=="/DeviceRGB"
 assert not imdict["/Interpolate"].value
def hexdata(m):
 body=b[m.end():m.end()+int(m.group(1))]
 assert body.endswith(b">\n")
 return bytes.fromhex(body[:-2].decode())
packed=hexdata(streams[1]);raw=hexdata(streams[2])
assert len(packed)==75 and len(raw)==60
filtered=zlib.decompress(packed)
assert len(filtered)==64 and all(filtered[y*16]==4 for y in range(4))
assert packed==zlib.compress(filtered,0)
raw_oracle=bytes(v for row in o["raw_top_down_rgb_grid"] for rgb in row for v in rgb)
assert raw==raw_oracle
decoded=[]
for y in range(4):
 for x in range(15):
  a=decoded[y*15+x-3] if x>=3 else 0
  up=decoded[(y-1)*15+x] if y else 0
  ul=decoded[(y-1)*15+x-3] if y and x>=3 else 0
  v=a+up-ul;da,db,dc=abs(v-a),abs(v-up),abs(v-ul)
  prediction=a if da<=db and da<=dc else up if db<=dc else ul
  decoded.append((filtered[y*16+x+1]+prediction)%256)
assert bytes(decoded)==raw
for key,data in [("raw",raw),("filtered",filtered),("zlib",packed)]:
 assert hashlib.sha256(data).hexdigest()==proof["prediction"][key+"_sha256"]
assert struct.unpack(">I",packed[-4:])[0]==zlib.adler32(filtered)
assert len(o["regions"])==62
assert sum(r["rect"][2]*r["rect"][3] for r in o["regions"])==15888
for r in o["regions"]:
 x,y,w,h=r["rect"]
 assert all(isinstance(v,int) for v in [x,y,w,h]) and x>=0 and y>=0 and w>0 and h>0 and x+w<=400 and y+h<=144
 assert all(v in (0,255) for v in r["rgb"])
result=dict(status="strict structure and native zlib verification passed; not rendering",objects=6,streams=3,pdf_sha256=hashlib.sha256(b).hexdigest(),raw_sha256=hashlib.sha256(raw).hexdigest(),filtered_sha256=hashlib.sha256(filtered).hexdigest(),zlib_sha256=hashlib.sha256(packed).hexdigest(),oracle_regions=62,visits72=15888)
(p/"structure-replay.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
