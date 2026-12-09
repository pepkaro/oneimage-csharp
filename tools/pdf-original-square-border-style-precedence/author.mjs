// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||path.join(root,"clean-replay"));
const build=function build(template,sha,b64){
 const id="square-border-style-precedence",W=456,H=128,y=40,panels=[["both",16,12,true],["bs-only",104,12,true],["legacy-only",192,4,true],["flat-wide",280,12,false],["flat-thin",368,4,false]],regions=[];let content="";
 const add=(name,rect,rgb,panel,role)=>regions.push({name,rect,rgb,panel,role});
 for(const [name,x,width,annotated] of panels){
  content+=`0 1 0 rg ${x-4} ${y-4} 72 56 re f 1 g ${x} ${y} 64 48 re f\n`;
  if(!annotated)content+=`0 g ${x} ${y} 64 ${width} re ${x} ${y+48-width} 64 ${width} re ${x} ${y+width} ${width} ${48-2*width} re ${x+64-width} ${y+width} ${width} ${48-2*width} re f\n`;
  for(const [edge,rect] of [["bottom",[x+16,y+1,32,2]],["top",[x+16,y+45,32,2]],["left",[x+1,y+16,2,16]],["right",[x+61,y+16,2,16]]])add(name+"/ink-"+edge,rect,[0,0,0],name,"common-border-ink");
  for(const [edge,rect] of [["bottom",[x+16,y+6,32,4]],["top",[x+16,y+38,32,4]],["left",[x+6,y+16,4,16]],["right",[x+54,y+16,4,16]]])add(name+"/width-"+edge,rect,width===12?[0,0,0]:[255,255,255],name,"width-discriminator");
  add(name+"/interior",[x+20,y+18,24,12],[255,255,255],name,"interior");
  for(const [n,rgb,rect] of [["frame-left",[0,255,0],[x-3,y+4,2,40]],["frame-right",[0,255,0],[x+65,y+4,2,40]],["frame-top",[0,255,0],[x+4,y+49,56,2]],["frame-bottom",[0,255,0],[x+4,y-3,56,2]],["exterior-left",[255,255,255],[x-8,y+4,2,40]],["exterior-right",[255,255,255],[x+71,y+4,2,40]]])add(name+"/"+n,rect,rgb,name,"guard");
 }
 content+="0 g 440 108 8 8 re f\n";
 add("following-page-marker",[441,109,6,6],[0,0,0],"page","following-marker");add("paper-bottom",[4,4,432,12],[255,255,255],"page","guard");add("paper-top",[4,104,416,12],[255,255,255],"page","guard");
 const stream=s=>`<< /Length ${s.length} >>\nstream\n${s}\nendstream`;
 const annotation=(x,entries)=>`<< /Type /Annot /Subtype /Square /Rect [${x} 40 ${x+64} 88] /P 3 0 R /F 4 /C [0] /RD [0 0 0 0] ${entries} >>`;
 const objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /CropBox [0 0 ${W} ${H}] /Resources << >> /Contents 4 0 R /Annots [5 0 R 6 0 R 7 0 R] >>`,stream(content),annotation(16,"/BS << /Type /Border /W 12 /S /S >> /Border [0 0 4]"),annotation(104,"/BS << /Type /Border /W 12 /S /S >>"),annotation(192,"/Border [0 0 4]")];
 let pdf="%PDF-1.7\n% Original MIT finite Square border-style precedence\n",offsets=[];
 objects.forEach((v,i)=>{offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${v}\nendobj\n`;});const start=pdf.length;pdf+=`xref\n0 ${objects.length+1}\n0000000000 65535 f \n`;for(const n of offsets)pdf+=`${String(n).padStart(10,"0")} 00000 n \n`;pdf+=`trailer\n<< /Size ${objects.length+1} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;
 const visits=regions.reduce((n,r)=>n+r.rect[2]*r.rect[3],0);
 const oracle=JSON.stringify({schema:1,id:"ISO-ANNOTATION-BORDER-STYLE-PRECEDENCE-01",pdf_version:"1.7",width:W,height:H,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"exact opaque black/white/green interiors; no antialiased-edge scoring",annotations:"view, generated static normal appearance, no AP supplied",bs_width:12,legacy_border_width:4,panels:panels.map(([name,x,width,annotated])=>({name,x,y,width,annotated,rect:[x,y,x+64,y+48]})),regions,visits72:visits,visits144:visits*4,models:{legacy_border_wins:{wrong72:384,wrong144:1536},ignore_annotations:{wrong72:1344,wrong144:5376},force_all_annotations_wide:{wrong72:384,wrong144:1536}},scope:"BS-over-Border generated Square appearance integration only. Basic annotation flags, AP precedence, fitting and border parsing retain prior credit. No exact upstream visual correspondence established; family metadata only. No new unit or parity credit."},null,2)+"\n";
 const cs=template.replaceAll("@@PDF@@",b64(pdf)).replaceAll("@@ORACLE@@",b64(oracle)).replaceAll("@@PDF_HASH@@",sha(pdf)).replaceAll("@@ORACLE_HASH@@",sha(oracle)).replaceAll("@@VISITS@@",String(visits));
 return {"original.pdf":pdf,"oracle.json":oracle,"SquareBorderStylePrecedenceTests.cs":cs,"manifest.json":JSON.stringify({cases:[{id,file:"original.pdf",sha256:sha(pdf),page:0,dpis:[72,144],width:W,height:H,user_unit:1}]},null,2)+"\n","model-proof.json":JSON.stringify({id:"ISO-ANNOTATION-BORDER-STYLE-PRECEDENCE-01",status:"prepared analytic predictions; no renderer execution",rect:[0,0,64,48],bs_width:12,legacy_border_width:4,wide_width_guard_inset:[6,10],thin_common_ink_guard_inset:[1,3],independent_flat_controls:true,models:{legacy_border_wins:[384,1536],ignore_annotations:[1344,5376],force_all_annotations_wide:[384,1536]},upstream_visual_credit:0},null,2)+"\n"};
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const golden={
  "original.pdf": {
    "bytes": 1424,
    "sha256": "27a9c33d0bfb4bbf85c9f0fe6e0a9d7b777da4e9771d9ab6e877a17bb921ceac"
  },
  "oracle.json": {
    "bytes": 20394,
    "sha256": "be66d071ed3572158e0543a7ac23ae893526bcac0544ebfe7719f6ed215b2302"
  },
  "SquareBorderStylePrecedenceTests.cs": {
    "bytes": 33021,
    "sha256": "26d4cd0194eb1ada71f030028af221f412299ac4d3f84d8a7b4494b8a80670fc"
  },
  "manifest.json": {
    "bytes": 321,
    "sha256": "6e6909c94aa7a8de6062d85872e4e71def740a1a04bbe30b3bd51b716ee8044c"
  },
  "model-proof.json": {
    "bytes": 584,
    "sha256": "076a0160929e9a33f575d2bbed30b5416facb762f3536ac1a6b02f70cea82dcc"
  }
};
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,s] of Object.entries(files)){if(Buffer.byteLength(s)!==golden[name].bytes||sha(s)!==golden[name].sha256)throw Error(name+" golden mismatch");fs.writeFileSync(path.join(output,name),s);}
console.log(JSON.stringify({replayed:Object.keys(files).length,sha256:Object.fromEntries(Object.entries(files).map(([n,s])=>[n,sha(s)]))}));
