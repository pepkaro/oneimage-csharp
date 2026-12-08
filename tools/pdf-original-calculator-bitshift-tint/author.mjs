// SPDX-License-Identifier: MIT
// Original deterministic bitshift tint PDF and literal oracle.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
function generate(template,H,B64) {
 const ID="ISO-CALCULATOR-BITSHIFT-TINT-01",W=384,Ht=256;
 const white=[255,255,255],black=[0,0,0],blue=[0,0,255];
 const cells=[{name:"left-shift-black",space:"Left",t:.25,rgb:black},{name:"left-shift-white",space:"Left",t:.5,rgb:white},{name:"right-shift-black",space:"Right",t:.25,rgb:black},{name:"right-shift-white",space:"Right",t:.5,rgb:white}];
 const upper="{ 8 mul cvi 3 bitshift 32 ge { 1 } { 0 } ifelse }";
 const lower="{ 32 mul cvi -2 bitshift 4 ge { 1 } { 0 } ifelse }";
 const ops=["1 g 0 0 384 256 re f"],regions=[],ys=[176,96,16],shapes=[];
 for(let row=0;row<3;row++){
  const y=ys[row];ops.push(`0 0 1 rg 16 ${y-8} 352 64 re f`);shapes.push({rgb:blue,rect:[16,y-8,352,64]});
  for(let col=0;col<4;col++){
   const x=24+col*88,c=cells[col],label=["bitshift-subject","Type2-control","flat-control"][row]+"/"+c.name;
   if(row===0)ops.push(`q /${c.space} cs ${c.t} scn ${x} ${y} 48 48 re f Q`);
   else if(row===1)ops.push(`q /Linear cs ${c.rgb[0]/255} scn ${x} ${y} 48 48 re f Q`);
   else ops.push(`${c.rgb[0]/255} g ${x} ${y} 48 48 re f`);
   shapes.push({rgb:c.rgb,rect:[x,y,48,48]});
   for(const [n,r] of [["core",[12,12,24,24]],["left",[4,8,4,32]],["right",[40,8,4,32]],["bottom",[12,4,24,4]],["top",[12,40,24,4]]])regions.push({id:label+"/"+n,rect:[x+r[0],y+r[1],r[2],r[3]],rgb:c.rgb});
  }
  for(const [n,x,w]of [["left",18,4],["gap1",80,24],["gap2",168,24],["gap3",256,24],["right",344,20]])regions.push({id:["subject","Type2","flat"][row]+"/blue-"+n,rect:[x,y,w,48],rgb:blue});
 }
 ops.push("0 g 368 240 8 8 re f");shapes.push({rgb:black,rect:[368,240,8,8]});
 for(const[n,r]of [["bottom-left",[4,4,8,4]],["bottom-right",[372,4,8,4]],["top-left",[4,248,8,4]],["top-right",[372,252,8,2]]])regions.push({id:"page/"+n,rect:r,rgb:white});
 regions.push({id:"page/orientation",rect:[370,242,4,4],rgb:black});
 const content=ops.join("\n")+"\n";
 const stream=(attrs,data)=>`<< ${attrs} /Length ${data.length} >>\nstream\n${data}\nendstream`;
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>","<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 256] /CropBox [0 0 384 256]\n/Resources << /ColorSpace <<\n/Left [/Separation /OriginalLeftShiftInk /DeviceGray 5 0 R]\n/Right [/Separation /OriginalRightShiftInk /DeviceGray 6 0 R]\n/Linear [/Separation /OriginalLinearInk /DeviceGray 7 0 R]\n>> >> /Contents 4 0 R >>",stream("",content),stream("/FunctionType 4 /Domain [0 1] /Range [0 1]",upper),stream("/FunctionType 4 /Domain [0 1] /Range [0 1]",lower),"<< /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [1] /N 1 >>"];
 let pdf="%PDF-1.7\n% Original MIT calculator bitshift tint integration\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}
 const xref=pdf.length;pdf+="xref\n0 8\n0000000000 65535 f \n"+offsets.map(x=>String(x).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
 if([...pdf].some(x=>x.charCodeAt(0)>127)||Math.max(...pdf.split("\n").map(x=>x.length))>255)throw Error("ASCII/line structure");
 offsets.forEach((x,i)=>{if(!pdf.slice(x).startsWith(`${i+1} 0 obj\n`))throw Error("xref offset");});
 if(!pdf.slice(xref).startsWith("xref\n"))throw Error("startxref");
 for(const obj of objs){const i=obj.indexOf("\nstream\n");if(i<0)continue;const data=obj.slice(i+8,-10);if(data.length!==Number(obj.match(/\/Length (\d+)/)[1]))throw Error("stream length");}
 const inside=(x,y,r)=>x>r[0]&&x<r[0]+r[2]&&y>r[1]&&y<r[1]+r[3];
 const pixel=(x,y)=>{let c=white;for(const z of shapes)if(inside(x,y,z.rect))c=z.rgb;return c;};
 const modelNames=["reverse-shift-direction","omit-shift","use-positive-right-shift","omit-subject-paint"];
 const predict=(c,name)=>{
  if(name==="omit-subject-paint")return blue;
  const left=c.space==="Left",a=Math.trunc((left?8:32)*c.t),amt=left?3:-2;
  let v=name==="reverse-shift-direction"?(amt>0?a>>>amt:a<<-amt):name==="omit-shift"?a:name==="use-positive-right-shift"?(a<<Math.abs(amt)):(amt>0?a<<amt:a>>>-amt);
  return v>=(left?32:4)?white:black;
 };
 const checks=[];let minimum=Infinity;
 for(const s of [1,2]){
  let visits=0,bad=0,wrong=Object.fromEntries(modelNames.map(x=>[x,0]));
  for(const r of regions)for(let yy=r.rect[1]*s;yy<(r.rect[1]+r.rect[3])*s;yy++)for(let xx=r.rect[0]*s;xx<(r.rect[0]+r.rect[2])*s;xx++){
   const x=(xx+.5)/s,y=(yy+.5)/s,eq=(a,b)=>a.every((v,i)=>v===b[i]);visits++;if(!eq(pixel(x,y),r.rgb))bad++;
   for(const name of modelNames){
    let c=pixel(x,y);
    const col=cells.findIndex((q,i)=>inside(x,y,[24+88*i,176,48,48]));
    if(col>=0)c=predict(cells[col],name);
    if(!eq(c,r.rgb))wrong[name]++;
   }
   for(const z of shapes){const[a,b,w,h]=z.rect,right=a+w,top=b+h,cl=(v,l,u)=>Math.max(l,Math.min(v,u));minimum=Math.min(minimum,Math.hypot(x-cl(x,a,right),y-b),Math.hypot(x-cl(x,a,right),y-top),Math.hypot(x-a,y-cl(y,b,top)),Math.hypot(x-right,y-cl(y,b,top)));}
  }
  if(bad||Object.values(wrong).some(v=>v===0))throw Error("oracle/wrong-model mismatch");
  checks.push({dpi:72*s,visits,oracle_model_mismatches:bad,wrong_models:wrong});
 }
 if(minimum<2.25)throw Error("probe boundary clearance");
 const oracle={id:ID,license:"MIT",width:W,height:Ht,coordinate_system:"PDF points, bottom-left",tolerance:0,regions,scope:"Only ordinary bounded integer left/right bitshift through Separation-to-DeviceGray paint. Existing scalar shifts, cvi, conditional arithmetic, basic Separation and reused layout controls receive no duplicate credit."};
 const ob=JSON.stringify(oracle,null,2)+"\n";
 let cs=template.replace(/private const string Pdf = "[^"]*";/,'private const string Pdf = "'+B64(pdf)+'";').replace(/private const string Oracle = "[^"]*";/,'private const string Oracle = "'+B64(ob)+'";').replace(/Decode\(Pdf, "[^"]*"\)/,'Decode(Pdf, "'+H(pdf)+'")').replace(/Decode\(Oracle, "[^"]*"\)/,'Decode(Oracle, "'+H(ob)+'")').replace(/int expectedVisits = \d+;/,"int expectedVisits = "+checks[0].visits+";");
 const proof={status:"Pure authoring and analytic checks only; no PDF decoder, reference render, compile or product execution",structure:{objects:7,offsets,startxref:xref,all_stream_lengths_verified:true,ascii:true,maximum_line_bytes:Math.max(...pdf.split("\n").map(x=>x.length))},literal_cells:cells,domain_proof:"For every t in[0,1], cvi(8t) is an integer0..8 and cvi(32t) an integer0..32. Shift amounts3 and-2 are fixed; all results0..64 and0..8 are bounded. ge/ifelse yield exactly0or1. Painted tints.25/.5 produce left16/32 and right2/4, literal black/white. No negative integer values, overflow, extreme shift, or error recovery.",left_program:upper,right_program:lower,checks,minimum_boundary_clearance_points:minimum};
 return {"original.pdf":pdf,"oracle.json":ob,"CalculatorBitshiftTintTests.cs":cs,"model-proof.json":JSON.stringify(proof,null,2)+"\n"};
}
const root=path.dirname(fileURLToPath(import.meta.url));
const H=s=>createHash('sha256').update(s,'utf8').digest('hex');
const B64=s=>Buffer.from(s,'utf8').toString('base64');
const out=generate(fs.readFileSync(path.join(root,'author-template.cs.txt'),'utf8'),H,B64);
for(const [name,text]of Object.entries(out))fs.writeFileSync(path.join(root,name),text,'utf8');
console.log(JSON.stringify(Object.entries(out).map(([name,text])=>({name,bytes:Buffer.byteLength(text,'utf8'),sha256:H(text)})),null,2));
