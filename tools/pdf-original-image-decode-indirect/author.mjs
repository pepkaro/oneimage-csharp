// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||path.join(root,"clean-replay"));
const build=function build(template,sha,b64){
 const id="image-decode-indirect",W=336,H=128,panels=[["direct",16,"D"],["whole-array",96,"W"],["element-array",176,"E"],["flat",256,null]],regions=[];let c="";
 const rgb={white:[255,255,255],black:[0,0,0],red:[255,0,0]};
 const add=(name,rect,color,panel,role)=>regions.push({name,rect,rgb:rgb[color],panel,role});
 for(const [name,x,res] of panels){
  c+=`1 0 0 rg ${x-4} 36 72 56 re f\n`;
  if(res)c+=`q 64 0 0 48 ${x} 40 cm /${res} Do Q\n`;
  else c+=`1 g ${x} 40 32 48 re f 0 g ${x+32} 40 32 48 re f\n`;
  add(name+"/left",[x+4,48,24,32],"white",name,"decode-left");
  add(name+"/right",[x+36,48,24,32],"black",name,"decode-right");
  for(const [n,rect,color] of [["red-left",[x-3,44,2,40],"red"],["red-right",[x+65,44,2,40],"red"],["red-top",[x+4,89,56,2],"red"],["red-bottom",[x+4,37,56,2],"red"],["white-left",[x-8,44,2,40],"white"],["white-right",[x+71,44,2,40],"white"]])add(name+"/"+n,rect,color,name,"guard");
 }
 c+="0 g 316 112 8 8 re f\n";add("marker",[318,114,4,4],"black","page","guard");add("paper",[4,4,8,8],"white","page","guard");
 const stream=(s,entries="")=>`<< ${entries} /Length ${s.length} >>\nstream\n${s}\nendstream`;
 const im="/Type /XObject /Subtype /Image /Width 2 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 1 /Interpolate false";
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /CropBox [0 0 ${W} ${H}] /Resources << /XObject << /D 5 0 R /W 6 0 R /E 7 0 R >> >> /Contents 4 0 R >>`,stream(c),stream("@",im+" /Decode [1 0]"),stream("@",im+" /Decode 8 0 R"),stream("@",im+" /Decode [9 0 R 10 0 R]"),"[1 0]","1","0"];
 let pdf="%PDF-1.7\n% Original MIT finite image Decode indirection\n",offs=[];for(let i=0;i<objs.length;i++){offs.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}let start=pdf.length;pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`;for(const n of offs)pdf+=`${String(n).padStart(10,"0")} 00000 n \n`;pdf+=`trailer\n<< /Size ${objs.length+1} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;
 const visits=regions.reduce((n,r)=>n+r.rect[2]*r.rect[3],0);
 const oracle=JSON.stringify({schema:1,id:"ISO-IMAGE-DECODE-INDIRECT-01",width:W,height:H,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"exact opaque endpoint Gray RGB; no antialiasing boundary scoring",decoded_sample_bits:[0,1],decode:[1,0],expected_rgb:[[255,255,255],[0,0,0]],regions,visits72:visits,visits144:visits*4,models:{ignore_all_decode:{wrong72:4608,wrong144:18432},ignore_whole_array:{wrong72:1536,wrong144:6144},ignore_element_references:{wrong72:1536,wrong144:6144}},scope:"Image Decode indirection only; direct inversion, bit unpacking and generic reference resolution already have tests and earn no duplicate credit"},null,2)+"\n";
 const cs=template.replaceAll("@@PDF@@",b64(pdf)).replaceAll("@@ORACLE@@",b64(oracle)).replaceAll("@@PDF_HASH@@",sha(pdf)).replaceAll("@@ORACLE_HASH@@",sha(oracle)).replaceAll("@@VISITS@@",String(visits));
 return {"original.pdf":pdf,"oracle.json":oracle,"IndirectImageDecodeTests.cs":cs,"manifest.json":JSON.stringify({cases:[{id,file:"original.pdf",sha256:sha(pdf),page:0,dpis:[72,144],width:W,height:H,user_unit:1}]},null,2)+"\n","model-proof.json":JSON.stringify({id:"ISO-IMAGE-DECODE-INDIRECT-01",status:"prepared analytic predictions; no renderer execution",source_byte_hex:"40",source_bits:[0,1],padding_bits:6,decoded_values:[1,0],model_expectations:{ignore_all_decode:[4608,18432],ignore_whole_array:[1536,6144],ignore_element_references:[1536,6144]},flat_control_independent:true,upstream_visual_credit:0},null,2)+"\n"};
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const golden={
  "original.pdf": {
    "bytes": 1524,
    "sha256": "837ccc57c1612dd1e5e516f745cc6f34d3b8a4cfce918075a462946166027b66"
  },
  "oracle.json": {
    "bytes": 8743,
    "sha256": "ab1358694a3f587f0665a0c55311b0472eecfd93ea75172700eb0fe15790c1ea"
  },
  "IndirectImageDecodeTests.cs": {
    "bytes": 17514,
    "sha256": "8828095f475a00b2630b01097bc1e9b0d3b14aa6aa9b046c7aab140fa84cd84b"
  },
  "manifest.json": {
    "bytes": 312,
    "sha256": "693a762a2375db57f577a20fca2ad1c289b085c555a13d409d5f3afa3dcc5dd1"
  },
  "model-proof.json": {
    "bytes": 514,
    "sha256": "2912085c3ea74d7a1b48dc573dcd96542e0b7382d6595967e83ccd5613bf3641"
  }
};
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,s] of Object.entries(files)){
 const b=Buffer.from(s,"utf8");if(b.length!==golden[name].bytes||sha(s)!==golden[name].sha256)throw Error("Original byte identity changed "+name);
 fs.writeFileSync(path.join(output,name),b);
}
console.log(JSON.stringify({outputs:Object.entries(files).map(([name,s])=>({name,bytes:Buffer.byteLength(s),sha256:sha(s)}))},null,2));
