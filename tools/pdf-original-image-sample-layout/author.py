# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Authoring recipe only; the two independent literal oracles are supplied separately.
from pathlib import Path
import json,hashlib,sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
ROOT.mkdir(parents=True,exist_ok=True)
CASES=json.loads(r'''[{"id":"ISO-RGB16-UNEQUAL-BYTE-ORDER-01","width":4,"bpc":16,"origins":[8,88,168,248],"grid":[[[255,0,0],[0,255,0],[0,0,255],[255,255,0]],[[0,255,255],[255,0,255],[0,0,0],[255,255,255]]],"sourceHex":"FF0000FF00FF00FFFF0000FF00FF00FFFF00FF00FF0000FF00FFFF00FF00FF0000FFFF0000FF00FF00FFFF00FF00FF00","secondHex":"FFFF000000000000FFFF000000000000FFFFFFFFFFFF00000000FFFFFFFFFFFF0000FFFF000000000000FFFFFFFFFFFF","rgb8Hex":"FF000000FF000000FFFFFF0000FFFFFF00FF000000FFFFFF","pdfSha256":"91f715c00f84102c5341ac63a76f9f8734d5004c2f67ad77f144d43aac293ade"},{"id":"ISO-RGB1-INTERLEAVED-SAMPLES-01","width":3,"bpc":1,"origins":[12,92,172,252],"grid":[[[255,0,0],[0,255,255],[0,0,255]],[[255,255,0],[255,0,255],[0,255,0]]],"sourceHex":"8C80D500","secondHex":"8CFFD57F","rgb8Hex":"FF000000FFFF0000FFFFFF00FF00FF00FF00","pdfSha256":"064388faa4549ef4522f1bdba065dd622d325a7b6715f2573fbbfaf28932f5df"}]''')
def stream(data,entries=""):
    return f"<< {entries} /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream"
def image(case,raw,depth,decode=""):
    entries=f"/Type /XObject /Subtype /Image /Width {case['width']} /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent {depth} /Interpolate false /Filter /ASCIIHexDecode"+decode
    return stream(raw.encode()+b">\n",entries)
for c in CASES:
    content=""
    for panel in range(3):
        content+=f"q {c['width']*16} 0 0 32 {c['origins'][panel]} 64 cm /Im{panel} Do Q\n"
    for r,row in enumerate(c["grid"]):
        for col,rgb in enumerate(row):
            content+=" ".join(str(v//255) for v in rgb)+f" rg {c['origins'][3]+col*16} {80-r*16} 16 16 re f\n"
    content+="0 0 0 rg 312 8 4 4 re f\n"
    objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 320 128] /CropBox [0 0 320 128] /Rotate 0 /Resources << /XObject << /Im0 5 0 R /Im1 6 0 R /Im2 7 0 R >> >> /Contents 4 0 R >>",stream(content.encode()),image(c,c["sourceHex"],c["bpc"]," /Decode [-1 2 -1 2 -1 2]" if c["bpc"]==16 else ""),image(c,c["secondHex"],c["bpc"]),image(c,c["rgb8Hex"],8)]
    pdf=bytearray(("%PDF-1.7\n% Original MIT "+c["id"]+"\n").encode());offsets=[]
    for i,obj in enumerate(objects,1):
        offsets.append(len(pdf));pdf.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    start=len(pdf);pdf.extend(b"xref\n0 8\n0000000000 65535 f \n")
    for offset in offsets:pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    assert hashlib.sha256(pdf).hexdigest()==c["pdfSha256"],"Recipe must reproduce frozen bytes"
    dest=ROOT/c["id"];dest.mkdir(exist_ok=True);target=dest/"original.pdf"
    if target.exists():assert target.read_bytes()==pdf,"Do not overwrite different input"
    else:target.write_bytes(pdf)
    print(c["id"],len(pdf),hashlib.sha256(pdf).hexdigest())
