# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Original static Stamp annotation data only; no input file or font is read.
from pathlib import Path
import json,hashlib,sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
ROOT.mkdir(parents=True,exist_ok=True)
CASES=json.loads(r'''[{"id":"ISO-ANNOT-NOVIEW-DISPLAY-01","flags":[0,4,32,36],"origins":[12,60,108,156],"visible":[true,true,false,false],"pdfSha256":"e395a8e4145985b00ec106a126e77bdfa4d4b9cf1b475b136481be13b095c2ae"},{"id":"ISO-ANNOT-INTERACTION-FLAGS-PAINT-01","flags":[0,64,128,512,704],"origins":[8,52,96,140,184],"visible":[true,true,true,true,true],"pdfSha256":"122ef4b9945194c79ed3d3342e208ee2b3f8825fbe9459e38c53c952a7c2be5a"}]''')
def stream(data,entries=""):
    return f"<< {entries} /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream"
for c in CASES:
    content="0 g\n"
    for x,visible in zip(c["origins"],c["visible"]):
        if visible:content+=f"{x} 24 m {x+24} 24 l {x+24} 30 l {x+6} 30 l {x+6} 40 l {x} 40 l h f\n"
    content+="216 8 4 4 re f\n"
    annots=" ".join(f"{i+6} 0 R" for i in range(len(c["flags"])))
    objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 224 112] /CropBox [0 0 224 112] /Rotate 0 /Resources << >> /Contents 4 0 R /Annots [{annots}] >>".encode(),stream(content.encode()),stream(b"q 0 g 0 0 24 6 re 0 6 6 10 re f Q\n","/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 24 16] /Matrix [1 0 0 1 0 0] /Resources << >>")]
    for x,flags in zip(c["origins"],c["flags"]):objects.append(f"<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [{x} 64 {x+24} 80] /Border [0 0 0] /F {flags} /AP << /N 5 0 R >> >>".encode())
    data=bytearray(("%PDF-1.7\n% Original MIT "+c["id"]+"\n").encode());offsets=[]
    for i,obj in enumerate(objects,1):offsets.append(len(data));data.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    start=len(data);data.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for offset in offsets:data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    assert hashlib.sha256(data).hexdigest()==c["pdfSha256"],"Recipe must reproduce frozen bytes"
    dest=ROOT/c["id"];dest.mkdir(exist_ok=True);pdf=dest/"original.pdf"
    if pdf.exists():assert pdf.read_bytes()==data,"Do not overwrite different bytes"
    else:pdf.write_bytes(data)
    print(c["id"],len(data),hashlib.sha256(data).hexdigest())
