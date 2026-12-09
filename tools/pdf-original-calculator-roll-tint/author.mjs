// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||root);
const build=function(template,H,B64){
 const id="ISO-CALCULATOR-ROLL-TINT-01",slug="calculator-roll-tint",width=384,height=256;
 const white=[255,255,255],red=[255,0,0],green=[0,255,0],blue=[0,0,255],black=[0,0,0];
 const cells=[{name:"positive-zero",space:"P",control:"CP",t:0,y:208,rgb:white},{name:"positive-full",space:"P",control:"CP",t:1,y:152,rgb:green},{name:"negative-zero",space:"N",control:"CN",t:0,y:96,rgb:white},{name:"negative-full",space:"N",control:"CN",t:1,y:40,rgb:blue}];
 const panels=[{name:"subject",x:24},{name:"type2-control",x:144},{name:"flat-control",x:264}];
 const rect=(x,y,w,h,c)=>c.map(v=>v/255).join(" ")+" rg "+[x,y,w,h].join(" ")+" re f";
 const content=[];
 for(const c of cells)for(const p of panels){
  content.push(rect(p.x-4,c.y-4,80,40,red));
  if(p.name==="flat-control")content.push(rect(p.x,c.y,72,32,c.rgb));
  else content.push("/"+(p.name==="subject"?c.space:c.control)+" cs "+c.t+" scn "+[p.x,c.y,72,32].join(" ")+" re f");
 }
 content.push(rect(360,244,8,8,black));
 const pos="{ 1 exch sub 1 exch dup 3 1 roll }",neg="{ 1 exch sub 1 exch dup 3 -1 roll }";
 const stream=(s,extra="")=>"<< "+extra+" /Length "+s.length+" >>\nstream\n"+s+"\nendstream";
 const control=c=>"<< /FunctionType 2 /Domain [0 1] /Range [0 1 0 1 0 1] /C0 [1 1 1] /C1 ["+c.map(v=>v/255).join(" ")+"] /N 1 >>";
 const objects=[
 "<< /Type /Catalog /Pages 2 0 R >>",
 "<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
 "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 256] /CropBox [0 0 384 256] /Resources << /ColorSpace << /P [/Separation /OriginalPositiveRoll /DeviceRGB 5 0 R] /N [/Separation /OriginalNegativeRoll /DeviceRGB 6 0 R] /CP [/Separation /OriginalPositiveLinear /DeviceRGB 7 0 R] /CN [/Separation /OriginalNegativeLinear /DeviceRGB 8 0 R] >> >> /Contents 4 0 R >>",
 stream(content.join("\n")),
 stream(pos,"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]"),
 stream(neg,"/FunctionType 4 /Domain [0 1] /Range [0 1 0 1 0 1]"),
 control(green),control(blue)
 ];
 let pdf="%PDF-1.7\n% Original MIT signed calculator roll tint integration\n",offsets=[0];
 objects.forEach((s,i)=>{offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+s+"\nendobj\n";});
 const xref=pdf.length;pdf+="xref\n0 "+(objects.length+1)+"\n0000000000 65535 f \n"+offsets.slice(1).map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size "+(objects.length+1)+" /Root 1 0 R >>\nstartxref\n"+xref+"\n%%EOF\n";
 const regions=[];
 for(const c of cells)for(const p of panels){
  const data=[["core",[p.x+8,c.y+8,56,16],c.rgb],["lower-corner",[p.x+2,c.y+2,8,4],c.rgb],["upper-corner",[p.x+62,c.y+26,8,4],c.rgb],["red-left",[p.x-3,c.y+4,2,24],red],["red-top",[p.x+4,c.y+33,64,2],red],["white-left",[p.x-8,c.y+4,2,24],white],["white-below",[p.x+4,c.y-8,64,2],white]];
  for(const [name,r,rgb]of data)regions.push({name:c.name+"/"+p.name+"/"+name,rect:r,rgb});
 }
 regions.push({name:"black-page-marker",rect:[362,246,4,4],rgb:black},{name:"white-page-exterior",rect:[4,4,8,8],rgb:white});
 const oracle=JSON.stringify({schema:1,id,width,height,coordinate_system:"integer half-open rectangles, PDF bottom-left; convert to top-row-first capture indexing",color:"exact opaque endpoint RGB/alpha255; no antialiased edge scoring",programs:{positive:pos,negative:neg},mathematical_outputs:{positive:"[1-t,1,1-t]",negative:"[1-t,1-t,1]"},regions},null,2)+"\n";
 let cs=template;const values={"@@PDF@@":B64(pdf),"@@ORACLE@@":B64(oracle),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":String(regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0))};for(const [k,v]of Object.entries(values))cs=cs.replaceAll(k,v);
 return {"original.pdf":pdf,"oracle.json":oracle,"CalculatorRollTintTests.cs":cs,"manifest.json":JSON.stringify({schema:1,cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,dpis:[72,144],annotations:false,user_unit:1}],status:"prepared original; no runtime qualification"},null,2)+"\n","model-proof.json":JSON.stringify({schema:1,id,status:"analytic authoring proof only; not a product failure",input_domain:[0,1],programs:{positive:pos,negative:neg},pre_roll_tuple:"[1,1-t,1-t]",expected:{positive:"[1-t,1,1-t]",negative:"[1-t,1-t,1]"},max_stack_depth:5,output_arity:3,roll_count:3,roll_shifts:[1,-1],models:[{name:"ignore-final-roll",positive_full:red,negative_full:red,wrong_subject_visits72:1920,wrong_subject_visits144:7680},{name:"reverse-roll-sign",positive_full:blue,negative_full:green,wrong_subject_visits72:1920,wrong_subject_visits144:7680}],zero_tint_white_in_all_models:true,scalar_roll_credit:false,visual_manifest_mapping:false},null,2)+"\n"};
};
const golden={
  "original.pdf": "41f58030fba1caa8a817ed6bd348fecfecdd3b4bc2432bb20819cbe435a0d69d",
  "oracle.json": "1e5ac1ecdf9331e08f14cdbc0c0049bfdf78b6a5abafa636d1c67888fa9672e0",
  "CalculatorRollTintTests.cs": "aa407e96d2580b882f2ee1f4d1d7b17cd2d86e495a0c60300938bc03c4e80dcc",
  "manifest.json": "f279ec869453a191b18138440bee0f80588106bd3e792ae7d35522581b027857",
  "model-proof.json": "e30edae5ab870ddab687c3eefd8622521f3a918c5c45e816e81b87ce45dc5c38"
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,s]of Object.entries(files)){
 if(sha(s)!==golden[name])throw Error("Golden authored byte mismatch "+name);
 fs.writeFileSync(path.join(output,name),s,"utf8");
}
console.log(JSON.stringify({outputs:Object.entries(files).map(([name,s])=>({name,bytes:Buffer.byteLength(s),sha256:sha(s)}))},null,2));
