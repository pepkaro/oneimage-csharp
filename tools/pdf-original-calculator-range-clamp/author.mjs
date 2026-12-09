// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||path.join(root,"clean-replay"));
const build=function build(template,sha,b64){
 const W=368,H=176,id="calculator-range-clamp",regions=[];let content="";
 const rows=[["upper",112,[0,255,0,0]],["lower",40,[255,0,255,255]]],panels=[["subject",16],["broad-control",104],["type2-control",192],["flat-control",280]];
 function reg(name,rect,v,row,panel,role){regions.push({name,rect,rgb:[v,v,v],row,panel,role});}
 for(const [row,y,colors] of rows)for(let i=0;i<panels.length;i++){
  const[panel,x]=panels[i],v=colors[i],suffix=row==="upper"?"U":"L";
  content+=`1 0 0 rg ${x-4} ${y-4} 72 40 re f\n`;
  if(i<3)content+=`q 1 0 0 1 ${x} ${y} cm 0 0 64 32 re W n /${["S","B","C"][i]+suffix} sh Q\n`;
  else content+=`${v===0?"0":"1"} g ${x} ${y} 64 32 re f\n`;
  reg(`${row}/${panel}/core`,[x+4,y+8,56,16],v,row,panel,"paint");
  reg(`${row}/${panel}/lower-corner`,[x+2,y+2,8,4],v,row,panel,"paint");
  reg(`${row}/${panel}/upper-corner`,[x+54,y+26,8,4],v,row,panel,"paint");
  for(const[n,rect,color] of [["red-left",[x-3,y+4,2,24],[255,0,0]],["red-top",[x+4,y+33,56,2],[255,0,0]],["white-left",[x-8,y+4,2,24],[255,255,255]],["white-below",[x+4,y-7,56,2],[255,255,255]]])regions.push({name:`${row}/${panel}/${n}`,rect,rgb:color,row,panel,role:"guard"});
 }
 content+="0 g 348 160 8 8 re f\n";regions.push({name:"marker",rect:[350,162,4,4],rgb:[0,0,0],row:"page",panel:"page",role:"guard"},{name:"paper",rect:[4,4,8,8],rgb:[255,255,255],row:"page",panel:"page",role:"guard"});
 const stream=(s,entries="")=>`<< ${entries} /Length ${s.length} >>\nstream\n${s}\nendstream`;
 const shading=n=>`<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [0 0 64 0] /Domain [0 1] /Extend [false false] /Function ${n} 0 R >>`;
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /CropBox [0 0 ${W} ${H}] /Resources << /Shading << /SU 11 0 R /BU 12 0 R /CU 13 0 R /SL 14 0 R /BL 15 0 R /CL 16 0 R >> >> /Contents 4 0 R >>`,stream(content),stream("{ pop 1 }","/FunctionType 4 /Domain [0 1] /Range [0 0]"),stream("{ pop 1 }","/FunctionType 4 /Domain [0 1] /Range [0 1]"),"<< /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [0] /N 1 >>",stream("{ pop 0 }","/FunctionType 4 /Domain [0 1] /Range [1 1]"),stream("{ pop 0 }","/FunctionType 4 /Domain [0 1] /Range [0 1]"),"<< /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [1] /N 1 >>",shading(5),shading(6),shading(7),shading(8),shading(9),shading(10)];
 let pdf="%PDF-1.7\n% Original MIT bounded Type4 output Range clipping\n",offsets=[];for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}const start=pdf.length;pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`;for(const o of offsets)pdf+=`${String(o).padStart(10,"0")} 00000 n \n`;pdf+=`trailer\n<< /Size ${objs.length+1} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;
 const visits=regions.reduce((n,r)=>n+r.rect[2]*r.rect[3],0),oracle=JSON.stringify({schema:1,id:"ISO-CALCULATOR-RANGE-CLAMP-01",width:W,height:H,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",regions,visits72:visits,visits144:4*visits,programs:{upper:"{ pop 1 }",lower:"{ pop 0 }"},subject_ranges:{upper:[0,0],lower:[1,1]},broad_range:[0,1],expected_subject_gray:{upper:0,lower:1},expected_broad_gray:{upper:1,lower:0},models:{ignore_output_range:{wrong72:1920,wrong144:7680},force_all_type4_black:{wrong72:1920,wrong144:7680},force_all_type4_white:{wrong72:1920,wrong144:7680}},scope:"Type4 output-Range clipping in axial paint only; no new generic Range/equal-endpoint, sampled-function, arithmetic/pop, unit or upstream visual credit"},null,2)+"\n";
 const cs=template.replaceAll("@@PDF@@",b64(pdf)).replaceAll("@@ORACLE@@",b64(oracle)).replaceAll("@@PDF_HASH@@",sha(pdf)).replaceAll("@@ORACLE_HASH@@",sha(oracle)).replaceAll("@@VISITS@@",String(visits));
 return {"original.pdf":pdf,"oracle.json":oracle,"CalculatorRangeClampTests.cs":cs,"manifest.json":JSON.stringify({cases:[{id,file:"original.pdf",sha256:sha(pdf),page:0,dpis:[72,144],width:W,height:H,user_unit:1}]},null,2)+"\n","model-proof.json":JSON.stringify({id:"ISO-CALCULATOR-RANGE-CLAMP-01",status:"prepared analytic predictions; no reference or product execution",upper:{program:"{ pop 1 }",raw:1,range:[0,0],clipped:0,broad:1},lower:{program:"{ pop 0 }",raw:0,range:[1,1],clipped:1,broad:0},input_domain:[0,1],outputs:1,peak_stack:1,models:{ignore_output_range:[1920,7680],force_all_type4_black:[1920,7680],force_all_type4_white:[1920,7680]},numeric_unit_credit:0,upstream_visual_credit:0},null,2)+"\n"};
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const golden={
  "original.pdf": {
    "bytes": 2735,
    "sha256": "c6538923a7f0c5aac48c6d5e3abdf1866b71901b06a3307f4ce8bd8a2d4a6f0a"
  },
  "oracle.json": {
    "bytes": 16284,
    "sha256": "58c94b9fde8960cdb18a5c3d5b5807e5f72373a214b4c703598983126f5eab1c"
  },
  "CalculatorRangeClampTests.cs": {
    "bytes": 29184,
    "sha256": "6672cc44be8d5fbdde6090008924b3bb7b12677c9a869bb9d98446c52d0516e5"
  },
  "manifest.json": {
    "bytes": 313,
    "sha256": "def97d7429db7278f1803e544ca84b5b83e80762c040d8c6d8c9baf06def534f"
  },
  "model-proof.json": {
    "bytes": 719,
    "sha256": "f995b19da48bfd666edd7c0373b2d171d210592172453b86c79ff51c534fd618"
  }
};
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,s] of Object.entries(files)){const b=Buffer.from(s,"utf8");if(b.length!==golden[name].bytes||sha(s)!==golden[name].sha256)throw Error("Original bytes changed "+name);fs.writeFileSync(path.join(output,name),b);}
console.log(JSON.stringify({outputs:Object.entries(files).map(([name,s])=>({name,bytes:Buffer.byteLength(s),sha256:sha(s)}))},null,2));
