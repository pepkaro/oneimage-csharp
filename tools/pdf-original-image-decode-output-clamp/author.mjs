// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||path.join(root,"clean-replay"));
const build=function build(template,sha,b64){
 const id="image-decode-output-clamp",W=280,H=176,regions=[];let content="";
 const add=(name,rect,rgb,panel,role)=>regions.push({name,rect,rgb,panel,role});
 for(const [row,y,colors] of [["ascending",112,[[0,0,0],[255,255,255]]],["descending",40,[[255,255,255],[0,0,0]]]]){
  for(const [panel,x,res] of [["subject",16,row==="ascending"?"A":"B"],["predecoded",104,row==="ascending"?"C":"D"],["flat",192,null]]){
   const name=row+"/"+panel;
   content+=`1 0 0 rg ${x-4} ${y-4} 72 40 re f\n`;
   if(res)content+=`q 64 0 0 32 ${x} ${y} cm /${res} Do Q\n`;
   else content+=`${colors[0][0]===0?0:1} g ${x} ${y} 32 32 re f ${colors[1][0]===0?0:1} g ${x+32} ${y} 32 32 re f\n`;
   add(name+"/left",[x+4,y+6,24,20],colors[0],name,panel==="subject"?"subject-sample":"control-sample");
   add(name+"/right",[x+36,y+6,24,20],colors[1],name,panel==="subject"?"subject-sample":"control-sample");
   for(const [n,rgb,rect] of [["frame-left",[255,0,0],[x-3,y+4,2,24]],["frame-right",[255,0,0],[x+65,y+4,2,24]],["frame-top",[255,0,0],[x+4,y+33,56,2]],["frame-bottom",[255,0,0],[x+4,y-3,56,2]],["exterior-left",[255,255,255],[x-8,y+4,2,24]],["exterior-right",[255,255,255],[x+71,y+4,2,24]]])add(name+"/"+n,rect,rgb,name,"guard");
  }
 }
 content+="0 g 264 160 8 8 re f\n";
 add("following-page-marker",[265,161,6,6],[0,0,0],"page","following-marker");
 add("paper-bottom",[4,4,264,12],[255,255,255],"page","guard");
 add("paper-top",[4,156,240,12],[255,255,255],"page","guard");
 const stream=(s,entries="")=>`<< ${entries} /Length ${s.length} >>\nstream\n${s}\nendstream`;
 const im="/Type /XObject /Subtype /Image /Width 2 /Height 1 /ColorSpace /DeviceGray /Interpolate false";
 const objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /CropBox [0 0 ${W} ${H}] /Resources << /XObject << /A 5 0 R /B 6 0 R /C 7 0 R /D 8 0 R >> >> /Contents 4 0 R >>`,stream(content),stream("!c",im+" /BitsPerComponent 8 /Decode [-1 5]"),stream("!c",im+" /BitsPerComponent 8 /Decode [2 -4]"),stream("@",im+" /BitsPerComponent 1"),stream("@",im+" /BitsPerComponent 1 /Decode [1 0]")];
 let pdf="%PDF-1.7\n% Original MIT finite DeviceGray Decode output clipping\n",offsets=[];
 objects.forEach((v,i)=>{offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${v}\nendobj\n`;});
 const startxref=pdf.length;pdf+=`xref\n0 ${objects.length+1}\n0000000000 65535 f \n`;for(const n of offsets)pdf+=`${String(n).padStart(10,"0")} 00000 n \n`;pdf+=`trailer\n<< /Size ${objects.length+1} /Root 1 0 R >>\nstartxref\n${startxref}\n%%EOF\n`;
 const visits=regions.reduce((n,r)=>n+r.rect[2]*r.rect[3],0);
 const oracle=JSON.stringify({schema:1,id:"ISO-IMAGE-DECODE-OUTPUT-CLAMP-01",width:W,height:H,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"exact opaque DeviceGray endpoint interiors; no edge or color-management-tolerance scoring",source_samples:[33,99],ascending_decode:[-1,5],ascending_unclipped_exact:["-19/85","113/85"],descending_decode:[2,-4],descending_unclipped_exact:["104/85","-28/85"],expected_ascending:[[0,0,0],[255,255,255]],expected_descending:[[255,255,255],[0,0,0]],regions,visits72:visits,visits144:4*visits,models:{ignore_decode:{wrong72:1920,wrong144:7680},clamp_decode_endpoints_before_mapping:{wrong72:1920,wrong144:7680},force_subject_black:{wrong72:960,wrong144:3840},force_subject_white:{wrong72:960,wrong144:3840}},scope:"DeviceGray image Decode output clipping only. Inversion, generic Decode, bit packing, pixel placement and indirect Decode remain existing coverage. No exact eligible upstream visual mapping established; no new unit or parity credit."},null,2)+"\n";
 const cs=template.replaceAll("@@PDF@@",b64(pdf)).replaceAll("@@ORACLE@@",b64(oracle)).replaceAll("@@PDF_HASH@@",sha(pdf)).replaceAll("@@ORACLE_HASH@@",sha(oracle)).replaceAll("@@VISITS@@",String(visits));
 return {"original.pdf":pdf,"oracle.json":oracle,"ImageDecodeOutputClampTests.cs":cs,"manifest.json":JSON.stringify({cases:[{id,file:"original.pdf",sha256:sha(pdf),page:0,dpis:[72,144],width:W,height:H,user_unit:1}]},null,2)+"\n","model-proof.json":JSON.stringify({id:"ISO-IMAGE-DECODE-OUTPUT-CLAMP-01",status:"prepared analytic predictions; no renderer execution",input_hex:"2163",ascending_exact:["-19/85","113/85"],descending_exact:["104/85","-28/85"],predecoded_one_bit_hex:"40",predecoded_bits:[0,1],padding_bits:6,models:{ignore_decode:[1920,7680],clamp_decode_endpoints_before_mapping:[1920,7680],force_subject_black:[960,3840],force_subject_white:[960,3840]},independent_flat_controls:true,upstream_visual_credit:0},null,2)+"\n"};
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const golden={
  "original.pdf": {
    "bytes": 1737,
    "sha256": "37baf2fafc408e61b6a03738488a10e3c4b4a8b70d49a15385c3481075d56c8b"
  },
  "oracle.json": {
    "bytes": 14201,
    "sha256": "44580a5e313046220e04cda46ec638b3c5dc0f3c20135accedc6e6e0d295e054"
  },
  "ImageDecodeOutputClampTests.cs": {
    "bytes": 25096,
    "sha256": "5f7112838501530ba0d49f361ceb2a18a8f1eeca0a34612080cb988d355d90b2"
  },
  "manifest.json": {
    "bytes": 316,
    "sha256": "eb99c98c39a1b718cdea328cfd7e515b81c41e6d22ccd0d45bddd0a978a0d281"
  },
  "model-proof.json": {
    "bytes": 677,
    "sha256": "599a203183a97628b2a10551d7b9e0260d34b39f670b16c76d813295335c0a36"
  }
};
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,s] of Object.entries(files)){if(Buffer.byteLength(s)!==golden[name].bytes||sha(s)!==golden[name].sha256)throw Error(name+" golden mismatch");fs.writeFileSync(path.join(output,name),s);}
console.log(JSON.stringify({replayed:Object.keys(files).length,sha256:Object.fromEntries(Object.entries(files).map(([n,s])=>[n,sha(s)]))}));
