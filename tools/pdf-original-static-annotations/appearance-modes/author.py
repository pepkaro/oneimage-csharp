# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Exact replay of independently authored page and appearance geometry.
from pathlib import Path
import json,hashlib,re,sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
ID="ISO-ANNOT-NORMAL-AP-MODE-01"
OBJECTS=json.loads(r'''["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Kids [3 0 R] /Count 1 >>","<< /Type /Page /Parent 2 0 R /MediaBox [0 0 320 128] /CropBox [0 0 320 128] /Rotate 0 /Resources << /XObject << /XR 6 0 R /XD 7 0 R >> >> /Contents 4 0 R /Annots [8 0 R 9 0 R 10 0 R] >>","<<  /Length 168 >>\nstream\n0 g\n252 80 m 276 80 l 276 86 l 258 86 l 258 96 l 252 96 l h f\nq 1 0 0 1 12 32 cm /XR Do Q\nq 1 0 0 1 92 32 cm /XD Do Q\n172 32 24 16 re f\n252 40 24 8 re f\n312 8 4 4 re f\n\nendstream","<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 24 16] /Matrix [1 0 0 1 0 0] /Resources << >> /Length 34 >>\nstream\nq 0 g 0 0 24 6 re 0 6 6 10 re f Q\n\nendstream","<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 24 16] /Matrix [1 0 0 1 0 0] /Resources << >> /Length 23 >>\nstream\nq 0 g 0 0 24 16 re f Q\n\nendstream","<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 24 16] /Matrix [1 0 0 1 0 0] /Resources << >> /Length 22 >>\nstream\nq 0 g 0 8 24 8 re f Q\n\nendstream","<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [12 80 36 96] /Border [0 0 0] /F 0 /AP << /R 6 0 R /D 7 0 R /N 5 0 R >> >>","<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [92 80 116 96] /Border [0 0 0] /F 0 /AP << /D 7 0 R /N 5 0 R /R 6 0 R >> >>","<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [172 80 196 96] /Border [0 0 0] /F 0 /AP << /N 5 0 R >> >>"]''')
data=bytearray(("%PDF-1.7\n% Original MIT "+ID+"\n").encode());offsets=[]
for i,obj in enumerate(OBJECTS,1):
    offsets.append(len(data));data.extend(f"{i} 0 obj\n".encode()+obj.encode()+b"\nendobj\n")
start=len(data);data.extend(b"xref\n0 11\n0000000000 65535 f \n")
for off in offsets:data.extend(f"{off:010d} 00000 n \n".encode())
data.extend(f"trailer\n<< /Size 11 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
for m in re.finditer(rb"/Length (\d+) >>\nstream\n",data):assert data[m.end()+int(m[1]):].startswith(b"\nendstream")
assert hashlib.sha256(data).hexdigest()=="5971f253e9344a4935ea9924cf341554470bee1fc3669d2e6219c8c42d52d7f8"
target=ROOT/ID/"original.pdf";target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():assert target.read_bytes()==data
else:target.write_bytes(data)
print(ID,len(data),hashlib.sha256(data).hexdigest())
