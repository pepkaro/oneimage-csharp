# SPDX-License-Identifier: MIT
# Original endpoint samples and geometry; no external font or image assets.
from pathlib import Path
import hashlib,json,zlib
ROOT=Path(__file__).resolve().parent
ID="SUPP-PNG-SUB-PREDICTOR-BPC-GROUPING-20261207-02"
SAMPLES=bytes([0,255,0,0,255,255,255,0,0,255,255,0,0,0,255,255,0,255])
ORIGINS=[8,64,120,176]
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(bpp):
 out=bytearray()
 for r in range(3):
  row=SAMPLES[r*6:(r+1)*6];out.append(1)
  out.extend((b-(row[i-bpp] if i>=bpp else 0))%256 for i,b in enumerate(row))
 return bytes(out)
def decode(data,bpp):
 out=bytearray()
 for r in range(3):
  assert data[r*7]==1
  row=bytearray()
  for i,b in enumerate(data[r*7+1:(r+1)*7]):row.append((b+(row[i-bpp] if i>=bpp else 0))%256)
  out.extend(row)
 return bytes(out)
def main():
 (ROOT/"inputs").mkdir(exist_ok=True)
 tagged16=encode(2);tagged8=encode(1)
 assert decode(tagged16,2)==SAMPLES==decode(tagged8,1)
 wrong=decode(tagged16,1)
 assert sum(a!=b for a,b in zip(wrong,SAMPLES))*36==252
 assert SAMPLES.count(0)*36==324
 encoded16=zlib.compress(tagged16,9);encoded8=zlib.compress(tagged8,9)
 def stream(attrs,data):return b"<< "+attrs+b" /Length "+str(len(data)).encode()+b" >>\nstream\n"+data+b"\nendstream"
 content=[f"q 48 0 0 24 {x} 40 cm /{name} Do Q" for name,x in [("P16",8),("P8",64),("Raw",120)]]
 content.append("0 g")
 for row in range(3):
  for col in range(6):
   if SAMPLES[row*6+col]==0:content.append(f"{176+col*8} {40+(2-row)*8} 8 8 re f")
 content.append("232 8 4 4 re f")
 content=("\n".join(content)+"\n").encode()
 image=b"/Type /XObject /Subtype /Image /Width 6 /Height 3 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false /Decode [0 1]"
 objects=[
 b"<< /Type /Catalog /Pages 2 0 R >>",
 b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
 b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 96] /CropBox [0 0 240 96] /Rotate 0 /Resources << /XObject << /P16 5 0 R /P8 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>",
 stream(b"",content),
 stream(image+b" /Filter /FlateDecode /DecodeParms << /Predictor 11 /Colors 1 /BitsPerComponent 16 /Columns 3 >>",encoded16),
 stream(image+b" /Filter /FlateDecode /DecodeParms << /Predictor 11 /Colors 1 /BitsPerComponent 8 /Columns 6 >>",encoded8),
 stream(image,SAMPLES)]
 pdf=bytearray(b"%PDF-1.7\n% Original MIT supplemental predictor BPC grouping\n");offsets=[]
 for n,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf.extend(f"{n} 0 obj\n".encode()+obj+b"\nendobj\n")
 xref=len(pdf);pdf.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
 for off in offsets:pdf.extend(f"{off:010d} 00000 n \n".encode())
 pdf.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
 for n,off in enumerate(offsets,1):assert pdf[off:].startswith(f"{n} 0 obj\n".encode())
 regions=[]
 for panel,x in zip(["predictor16","predictor8","raw","flat"],ORIGINS):
  for row in range(3):
   for col in range(6):regions.append([f"{panel}/r{row}c{col}",x+col*8+1,40+(2-row)*8+1,6,6,SAMPLES[row*6+col]])
  regions.extend([[panel+"/above",x,68,48,4,255],[panel+"/below",x,32,48,4,255],[panel+"/left",x-4,40,2,24,255],[panel+"/right",x+50,40,2,24,255]])
 regions.extend([["paper-top",4,84,232,4,255],["paper-bottom",4,4,216,4,255],["marker",233,9,2,2,0]])
 assert len(regions)==91 and sum(r[3]*r[4] for r in regions)==6308
 oracle={"id":ID,"license":"MIT","page":[240,96],"dpis":[72,144],"regions":regions,"visits":[6308,25232],"rawSamples":list(SAMPLES),"origins":ORIGINS,"wrongBpp1Samples":list(wrong),"wrongCounts72":{"image-BPC-substituted-for-predictor-BPC":252,"omit-predictor16-image":324},"scope":"Supplemental original; filter parameter grouping independent of image BPC. No historical or upstream case credit.","clauses":["7.4.4.3/Table8","7.4.4.4/Tables9-10","8.9.3"],"filterRows":{"Predictor":11,"Colors":1,"BitsPerComponent":16,"Columns":3,"bytesPerPixel":2,"bytesPerRow":6},"image":{"Width":6,"Height":3,"BitsPerComponent":8,"ColorSpace":"DeviceGray"}}
 ob=(json.dumps(oracle,sort_keys=True,separators=(",",":"))+"\n").encode()
 assets={"original.pdf":bytes(pdf),"oracle.json":ob,"raw-samples.bin":SAMPLES,"png-sub16-before-flate.bin":tagged16,"png-sub8-before-flate.bin":tagged8,"flate16-image.bin":encoded16,"flate8-image.bin":encoded8}
 for name,data in assets.items():(ROOT/"inputs"/name).write_bytes(data)
 freeze={"id":ID,"stage":"Frozen before any reference capture","license":"MIT","authorship":"Independent original numeric samples and flat geometry; no private or upstream assets","assets":{n:{"bytes":len(b),"sha256":sha(b)} for n,b in assets.items()},"generatorSha256":sha(Path(__file__).read_bytes()),"negativeCounts72":oracle["wrongCounts72"],"historicalCanonicalUpstreamCredit":0}
 (ROOT/"freeze.json").write_text(json.dumps(freeze,indent=2)+"\n")
 print(json.dumps(freeze))
if __name__=="__main__":main()
