# SPDX-License-Identifier: MIT
# Original numeric samples, geometry and PDF construction; no external assets.
from pathlib import Path
import json,zlib,hashlib,tempfile,re
ROOT=Path(__file__).resolve().parent
ID="SUPP-FLATE-UP-INDIRECT-DECODEPARMS-20261207-01"
SAMPLES=bytes([0,255,255,0,255,255,0,255,255,0,0,0,255,0,255])
ORIGINS=[8,64,120,176]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 (ROOT/"inputs").mkdir(exist_ok=True)
 tagged=bytearray()
 for row in range(3):
  tagged.append(2)
  for col in range(5):tagged.append((SAMPLES[row*5+col]-(SAMPLES[(row-1)*5+col] if row else 0))%256)
 encoded=zlib.compress(bytes(tagged),9)
 params=b"<< /Predictor 12 /Colors 1 /BitsPerComponent 8 /Columns 5 >>"
 def stream(attrs,data):return b"<< "+attrs+b" /Length "+str(len(data)).encode()+b" >>\nstream\n"+data+b"\nendstream"
 content=[]
 for name,x in [("D",8),("I",64),("R",120)]:content.append(f"q 40 0 0 24 {x} 40 cm /{name} Do Q")
 content.append("0 g")
 for row in range(3):
  for col in range(5):
   if SAMPLES[row*5+col]==0:content.append(f"{176+col*8} {40+(2-row)*8} 8 8 re f")
 content.append("232 8 4 4 re f")
 content=("\n".join(content)+"\n").encode()
 image=b"/Type /XObject /Subtype /Image /Width 5 /Height 3 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false /Decode [0 1]"
 objects=[
 b"<< /Type /Catalog /Pages 2 0 R >>",
 b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
 b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 96] /CropBox [0 0 240 96] /Rotate 0 /Resources << /XObject << /D 5 0 R /I 6 0 R /R 7 0 R >> >> /Contents 4 0 R >>",
 stream(b"",content),
 stream(image+b" /Filter /FlateDecode /DecodeParms "+params,encoded),
 stream(image+b" /Filter /FlateDecode /DecodeParms 8 0 R",encoded),
 stream(image,SAMPLES),
 params]
 pdf=bytearray(b"%PDF-1.7\n% Original MIT supplemental indirect PNG-Up parameters\n");offsets=[0]
 for n,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf.extend(f"{n} 0 obj\n".encode()+obj+b"\nendobj\n")
 xref=len(pdf);pdf.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
 for off in offsets[1:]:pdf.extend(f"{off:010d} 00000 n \n".encode())
 pdf.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
 regions=[]
 for panel,x in zip(["direct","indirect","raw","flat"],ORIGINS):
  for row in range(3):
   for col in range(5):regions.append([f"{panel}/r{row}c{col}",x+col*8+1,40+(2-row)*8+1,6,6,SAMPLES[row*5+col]])
  regions.extend([[panel+"/above",x,68,40,4,255],[panel+"/below",x,32,40,4,255],[panel+"/left",x-4,40,2,24,255],[panel+"/right",x+42,40,2,24,255]])
 regions.extend([["paper-top",4,84,232,4,255],["paper-bottom",4,4,216,4,255],["marker",233,9,2,2,0]])
 assert sum(r[3]*r[4] for r in regions)==5620
 ignored=bytes(tagged)[:15]
 assert sum(a!=b for a,b in zip(ignored,SAMPLES))*36==396
 assert SAMPLES.count(0)*36==252
 oracle={"id":ID,"license":"MIT","page":[240,96],"dpis":[72,144],"regions":regions,"visits":[5620,22480],"rawSamples":list(SAMPLES),"origins":ORIGINS,"ignoredParameterSamples":list(ignored),"wrongCounts72":{"ignore-indirect-parameters":396,"omit-indirect-image":252},"scope":"New supplemental original, not historical case47 or a novelty/upstream credit","clauses":["7.3.8.2/Table5","7.3.10","7.4.4.3/Table8","7.4.4.4/Tables9-10","8.9"]}
 ob=(json.dumps(oracle,sort_keys=True,separators=(",",":"))+"\n").encode()
 (ROOT/"inputs/original.pdf").write_bytes(pdf);(ROOT/"inputs/oracle.json").write_bytes(ob)
 (ROOT/"inputs/raw-samples.bin").write_bytes(SAMPLES);(ROOT/"inputs/png-up-before-flate.bin").write_bytes(tagged);(ROOT/"inputs/flate-image.bin").write_bytes(encoded)
 for n,off in enumerate(offsets[1:],1):assert pdf[off:].startswith(f"{n} 0 obj\n".encode())
 freeze={"id":ID,"stage":"Frozen before any reference capture","license":"MIT","authorship":"New independent numeric samples and flat geometry; no font, private or upstream assets","pdf":{"bytes":len(pdf),"sha256":sha(pdf)},"oracle":{"bytes":len(ob),"sha256":sha(ob)},"samples":{"bytes":len(SAMPLES),"sha256":sha(SAMPLES)},"tagged":{"bytes":len(tagged),"sha256":sha(tagged)},"flate":{"bytes":len(encoded),"sha256":sha(encoded)},"generatorSha256":sha(Path(__file__).read_bytes()),"negativeCounts72":oracle["wrongCounts72"],"newHistoricalCaseCredit":0}
 (ROOT/"freeze.json").write_text(json.dumps(freeze,indent=2)+"\n")
 print(json.dumps(freeze))
if __name__=="__main__":main()
