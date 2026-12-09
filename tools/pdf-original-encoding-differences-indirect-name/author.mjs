// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||root);
const build=function(template,H,B64){
 const slug="encoding-differences-indirect-name",id="ISO-ENCODING-DIFFERENCES-INDIRECT-NAME-01",width=384,height=104;
 const blue=[0,0,255],black=[0,0,0],white=[255,255,255],y=40;
 const panels=[{label:"subject",x:20,glyph:"L"},{label:"direct",x:96,glyph:"L"},{label:"flat-L",x:172,glyph:"L"},{label:"wrong-glyph-control",x:248,glyph:"I"},{label:"flat-I",x:324,glyph:"I"}];
 const L=[[0,0,6,30],[6,0,24,6]],I=[[0,24,30,6],[12,6,6,18],[0,0,30,6]];
 const flat=(x,y,w,h,c)=>c.map(v=>v/255).join(" ")+" rg "+[x,y,w,h].join(" ")+" re f";
 const content=[];
 for(const p of panels){
  content.push(flat(p.x,y,30,30,blue));
  if(p.label==="subject"||p.label==="direct"||p.label==="wrong-glyph-control"){
   content.push("0 g BT /"+(p.label==="subject"?"Indirect":"Direct")+" 50 Tf 1 0 0 1 "+p.x+" "+y+" Tm ("+(p.glyph==="L"?"A":"B")+") Tj ET");
  }else for(const [x0,y0,w,h]of p.glyph==="L"?L:I)content.push(flat(p.x+x0,y+y0,w,h,black));
 }
 content.push(flat(364,88,8,8,black));
 const stream=s=>"<< /Length "+s.length+" >>\nstream\n"+s+"\nendstream";
 const font=diff=>"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 600 600] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /L 7 0 R /I 8 0 R >> /Encoding << /Type /Encoding /Differences ["+diff+"] >> /FirstChar 65 /LastChar 66 /Widths 10 0 R /Resources << >> >>";
 const objects=[
 "<< /Type /Catalog /Pages 2 0 R >>",
 "<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
 "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 104] /CropBox [0 0 384 104] /Resources << /Font << /Indirect 5 0 R /Direct 6 0 R >> >> /Contents 4 0 R >>",
 stream(content.join("\n")),font("65 9 0 R /I"),font("65 /L /I"),
 stream("700 0 0 0 600 600 d1\n0 0 120 600 re 120 0 480 120 re f"),
 stream("700 0 0 0 600 600 d1\n0 480 600 120 re 240 120 120 360 re 0 0 600 120 re f"),
 "/L","[700 700]"
 ];
 let pdf="%PDF-1.7\n% Original MIT indirect Differences name\n",off=[0];
 objects.forEach((s,i)=>{off.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+s+"\nendobj\n";});
 const xref=pdf.length;pdf+="xref\n0 "+(objects.length+1)+"\n0000000000 65535 f \n"+off.slice(1).map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size "+(objects.length+1)+" /Root 1 0 R >>\nstartxref\n"+xref+"\n%%EOF\n";
 const regions=[];
 for(const p of panels){
  const probes=p.glyph==="L"?[
   ["stem",[1,8,4,20],black],["base",[8,1,20,4],black],["middle-gap",[13,10,4,10],blue],["upper-right-gap",[22,25,6,4],blue]
  ]:[
   ["top",[2,25,26,4],black],["stem",[13,8,4,14],black],["base",[2,1,26,4],black],["left-gap",[2,10,6,10],blue],["right-gap",[22,10,6,10],blue]
  ];
  probes.push(["white-left",[-4,4,2,20],white],["white-bottom",[4,-4,20,2],white]);
  for(const [name,r,c]of probes)regions.push({name:p.label+"-"+name,rect:[p.x+r[0],y+r[1],r[2],r[3]],rgb:c});
 }
 regions.push({name:"black-page-marker",rect:[366,90,4,4],rgb:black},{name:"white-page-exterior",rect:[4,4,8,8],rgb:white});
 const visits=regions.reduce((a,r)=>a+r.rect[2]*r.rect[3],0);
 const oracle=JSON.stringify({schema:1,id,width,height,coordinate_system:"bottom-left PDF point units; half-open integer rectangles; convert to top-row-first capture indexing",color:"exact opaque RGB and alpha255; no edge scoring",regions},null,2)+"\n";
 let cs=template;for(const [k,v]of Object.entries({"@@PDF@@":B64(pdf),"@@ORACLE@@":B64(oracle),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":String(visits)}))cs=cs.replaceAll(k,v);
 return {"original.pdf":pdf,"oracle.json":oracle,"EncodingDifferencesIndirectNameTests.cs":cs,
 "manifest.json":JSON.stringify({schema:1,cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,dpis:[72,144],annotations:false,user_unit:1}],status:"prepared original; no runtime qualification"},null,2)+"\n",
 "model-proof.json":JSON.stringify({schema:1,id,models:[{name:"indirect-name-skipped-then-I-assigned-to-code65",description:"With the name reference left unresolved and skipped, the following direct name I can be assigned to65. The explicitly shown B/I panel and flatI expose this ordinary wrong result.",subject_wrong_visits72:128,subject_wrong_visits144:512},{name:"indirect-name-not-painted",description:"The subject remains blue where its black L stems must paint.",subject_wrong_visits72:160,subject_wrong_visits144:640}],status:"analytic model expectations before capture; not a measured product failure",glyph_geometry_credit:false},null,2)+"\n"};
};
const expected={
  "original.pdf": "6b3d0a491e818772b8a574cf2fe6a192f6a7d17f05ab68d3080915ca414dbaa5",
  "oracle.json": "818744f5a190e666f2ebdf2058d6dee2907672b419acaacc0f4d65de5bbde435",
  "EncodingDifferencesIndirectNameTests.cs": "dfb3814613eb27029ca0ecf5ff4a66d111797b38cc75a52ace502e5bc8bbcf3a",
  "manifest.json": "3441d54adbd4dd52c15e504e94cbe3e25750fb60691fe9721c79f9dec03a68cb",
  "model-proof.json": "ecb0e20edd33d2dd589a9eadd13b2383e279d7944e3ab798fb1e2852bbd247e2"
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const generated=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,content]of Object.entries(generated)){
 if(sha(content)!==expected[name])throw Error("Golden authored byte mismatch: "+name);
 fs.writeFileSync(path.join(output,name),content,"utf8");
}
console.log(JSON.stringify({outputs:Object.entries(generated).map(([name,s])=>({name,bytes:Buffer.byteLength(s),sha256:sha(s)}))},null,2));
