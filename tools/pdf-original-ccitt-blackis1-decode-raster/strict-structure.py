# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,re
from pypdf import PdfReader
p=Path(__file__).resolve().parent
freeze=json.loads((p/"public-input-hashes.json").read_text())
for n,m in freeze["files"].items():
 b=(p/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
b=(p/"original.pdf").read_bytes();proof=json.loads((p/"model-proof.json").read_text());payload=json.loads((p/"ccitt-payload.json").read_text());o=json.loads((p/"oracle.json").read_text())
assert b.isascii() and b.count(b"\nendobj\n")==8
sx=int(re.search(rb"startxref\n([0-9]+)\n%%EOF\n$",b).group(1));assert sx==proof["structure"]["startxref"] and b[sx:].startswith(b"xref\n0 9\n")
for i,off in enumerate(proof["structure"]["offsets"],1):
 assert b[off:].startswith((str(i)+" 0 obj\n").encode())
 assert (str(off).zfill(10)+" 00000 n \n").encode() in b[sx:]
streams=list(re.finditer(rb"/Length ([0-9]+) >>\nstream\n",b));assert len(streams)==5
data=[]
for m,n in zip(streams,proof["structure"]["stream_lengths"]):
 assert int(m.group(1))==n and b[m.end()+n:].startswith(b"endstream")
 body=b[m.end():m.end()+n]
 if len(data)>0:
  assert body.endswith(b">\n");data.append(bytes.fromhex(body[:-2].decode()))
 else:data.append(body)
encoded=data[1];raw=data[4]
assert data[1]==data[2]==data[3] and len(encoded)==15 and encoded.hex().upper()==payload["ccitt_hex"] and hashlib.sha256(encoded).hexdigest()==payload["ccitt_sha256"]
assert len(raw)==12 and raw.hex().upper()==payload["raw_hex"] and hashlib.sha256(raw).hexdigest()==payload["raw_sha256"]
bits="".join(format(v,"08b") for v in encoded);pos=0;rows=[]
def term(black):
 global pos
 table={"011":4,"000101":8} if black else {"1011":4,"10011":8}
 code=""
 for _ in range(6):
  code+=bits[pos];pos+=1
  if code in table:return table[code]
 raise AssertionError("incomplete or unexpected code")
for _ in range(4):
 row=[]
 while len(row)<24:
  assert bits[pos:pos+3]=="001";pos+=3
  w,k=term(False),term(True);row.extend([1]*w+[0]*k)
 assert len(row)==24;rows.append("".join(map(str,row)))
assert pos==96 and bits[pos:]=="000000000001000000000001" and rows==payload["literal_white1_rows"]==o["literal_white1_rows"]
assert raw==bytes(int(s[i:i+8],2) for s in rows for i in range(0,24,8))
doc=PdfReader(p/"original.pdf",strict=True);assert len(doc.pages)==1 and list(doc.pages[0].cropbox)==[0,0,384,208]
ims=doc.pages[0]["/Resources"]["/XObject"]
for name,flag,decode in [("/False",False,[0,1]),("/Comp",True,[1,0]),("/Plain",True,[0,1])]:
 im=ims[name].get_object();dp=im["/DecodeParms"]
 assert im["/Width"]==24 and im["/Height"]==4 and im["/BitsPerComponent"]==1 and im["/ColorSpace"]=="/DeviceGray" and not im["/Interpolate"].value
 assert list(im["/Filter"])==["/ASCIIHexDecode","/CCITTFaxDecode"] and dp[0].__class__.__name__=="NullObject" and list(im["/Decode"])==decode
 d=dp[1];assert int(d["/K"])==-1 and int(d["/Columns"])==24 and int(d["/Rows"])==4 and d["/BlackIs1"].value==flag and d["/EndOfBlock"].value
assert len(o["regions"])==108 and sum(r["rect"][2]*r["rect"][3] for r in o["regions"])==31968
for r in o["regions"]:
 x,y,w,h=r["rect"];assert all(isinstance(v,int) for v in [x,y,w,h]) and x>=0 and y>=0 and w>0 and h>0 and x+w<=384 and y+h<=208
 assert all(v in [0,255] for v in r["rgb"])
result=dict(status="Strict PDF structure and independent complete T6 H-row reconstruction passed; no render",objects=8,streams=5,ccitt_bytes=15,rows=4,columns=24,row_bits=96,eofb_bits=24,pdf_sha256=hashlib.sha256(b).hexdigest(),ccitt_sha256=hashlib.sha256(encoded).hexdigest(),raw_sha256=hashlib.sha256(raw).hexdigest(),oracle_regions=108,visits72=31968)
(p/"structure-replay.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result))
