// SPDX-License-Identifier: MIT
// Original counted CCITT final-row fixture; only ordinary complete codewords.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
function generate(template,H,B64,Hraw) {
 const ID="ISO-CCITT-COUNTED-FINAL-ROW-01",W=336,Ht=208;
 const white=[255,255,255],black=[0,0,0],blue=[0,0,255];
 const rawHex="FF00FF00F0F0F0F0FF00FF00F0F0F0F0";
 const raw=rawHex.match(/../g).map(x=>String.fromCharCode(parseInt(x,16))).join("");
 const rows=Array.from({length:4},(_,y)=>Array.from({length:32},(_,x)=>(raw.charCodeAt(y*4+(x>>3))>>(7-(x&7)))&1));
 const pairs=[[[8,8],[8,8]],[[4,4],[4,4],[4,4],[4,4]],[[8,8],[8,8]],[[4,4],[4,4],[4,4],[4,4]]];
 const wc={4:"1011",8:"10011"},bc={4:"011",8:"000101"};
 let bits="",reference=Array(32).fill(1);const modeProof=[];
 for(let y=0;y<4;y++){
  let a0=0;const transitions=[];for(let x=1;x<32;x++)if(reference[x]!==reference[x-1])transitions.push({x,toBlack:reference[x]===0});
  for(const[w,b]of pairs[y]){
   const a1=a0+w,a2=a1+b,b1=transitions.find(c=>c.x>a0&&c.toBlack)?.x??32,b2=transitions.find(c=>c.x>b1)?.x??32;
   const selected=b2<a1?"pass":Math.abs(a1-b1)<=3?"vertical":"horizontal";if(selected!=="horizontal")throw Error("noncanonical mode");
   modeProof.push({row:y,a0,a1,a2,b1,b2,selected});bits+="001"+wc[w]+bc[b];a0=a2;
  }
  if(a0!==32)throw Error("row width");reference=rows[y];
 }
 if(bits.length!==136||bits.length%8)throw Error("exact codeword packing");
 const pack=b=>{if(b.length%8)throw Error("padding");return b.match(/.{8}/g).map(x=>String.fromCharCode(parseInt(x,2))).join("");};
 const counted=pack(bits),terminated=pack(bits+"000000000001000000000001");
 const hex=s=>Array.from(s,c=>c.charCodeAt(0).toString(16).padStart(2,"0")).join("").toUpperCase();
 let pos=0,decoded=[];
 const readCode=blackRun=>{let v="";const choices=blackRun?{"011":4,"000101":8}:{"1011":4,"10011":8};for(let n=1;n<=6;n++){v+=bits[pos++];if(choices[v])return choices[v];}throw Error("ordinary terminating code");};
 for(let y=0;y<4;y++){let r=[];while(r.length<32){if(bits.slice(pos,pos+3)!=="001")throw Error("H mode");pos+=3;const w=readCode(false),b=readCode(true);r.push(...Array(w).fill(1),...Array(b).fill(0));}if(r.length!==32)throw Error("decoded width");decoded.push(r);}
 if(pos!==136||JSON.stringify(decoded)!==JSON.stringify(rows))throw Error("independent decode");
 const panels=[{name:"counted",x:16,y:120,resource:"Counted"},{name:"terminated-control",x:192,y:120,resource:"Terminated"},{name:"raw-control",x:16,y:24,resource:"Raw"},{name:"flat-control",x:192,y:24,resource:null}];
 const ops=["1 g 0 0 336 208 re f"],regions=[],shapes=[];
 for(const p of panels){
  ops.push(`0 0 1 rg ${p.x-8} ${p.y-8} 144 80 re f`);shapes.push({rgb:blue,rect:[p.x-8,p.y-8,144,80]});
  if(p.resource)ops.push(`q 128 0 0 64 ${p.x} ${p.y} cm /${p.resource} Do Q`);else ops.push(`1 g ${p.x} ${p.y} 128 64 re f`);
  shapes.push({rgb:white,rect:[p.x,p.y,128,64]});
  for(let y=0;y<4;y++){
   for(let x=0;x<32;){if(rows[y][x]===1){x++;continue;}const start=x;while(x<32&&rows[y][x]===0)x++;const rect=[p.x+start*4,p.y+(3-y)*16,(x-start)*4,16];shapes.push({rgb:black,rect});if(!p.resource)ops.push(`0 g ${rect.join(" ")} re f`);}
   for(let block=0;block<8;block++){const sample=rows[y][block*4];if(!rows[y].slice(block*4,block*4+4).every(v=>v===sample))throw Error("uniform guarded block");
    regions.push({id:`${p.name}/row-${y}/block-${block}`,rect:[p.x+block*16+4,p.y+(3-y)*16+4,8,8],rgb:sample?white:black});}
  }
  for(const[n,r]of[["blue-left",[p.x-6,p.y+4,2,56]],["blue-right",[p.x+132,p.y+4,2,56]],["blue-bottom",[p.x+4,p.y-6,120,2]],["blue-top",[p.x+4,p.y+68,120,2]]])regions.push({id:p.name+"/"+n,rect:r,rgb:blue});
 }
 ops.push("0 g 324 196 8 8 re f");shapes.push({rgb:black,rect:[324,196,8,8]});
 for(const[n,r]of[["bottom-left",[4,4,4,4]],["bottom-right",[328,4,4,4]],["top-left",[4,200,4,4]],["top-paper",[160,200,4,4]]])regions.push({id:"page/"+n,rect:r,rgb:white});
 regions.push({id:"page/orientation",rect:[328,198,2,4],rgb:black});
 const stream=(attrs,data)=>`<< ${attrs} /Length ${data.length} >>\nstream\n${data}\nendstream`;
 const img="/Type /XObject /Subtype /Image /Width 32 /Height 4 /ColorSpace /DeviceGray /BitsPerComponent 1 /Interpolate false";
 const parms=e=>`/Filter [/ASCIIHexDecode /CCITTFaxDecode] /DecodeParms [null << /K -1 /Columns 32 /Rows 4 /EndOfBlock ${e} >>]`;
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>","<< /Type /Page /Parent 2 0 R /MediaBox [0 0 336 208] /CropBox [0 0 336 208]\n/Resources << /XObject << /Counted 5 0 R /Terminated 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>",stream("",ops.join("\n")+"\n"),stream(img+" "+parms("false"),hex(counted)+">"),stream(img+" "+parms("true"),hex(terminated)+">"),stream(img+" /Filter /ASCIIHexDecode",rawHex+">")];
 let pdf="%PDF-1.7\n% Original MIT counted CCITT final-row rendering\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}
 const sx=pdf.length;pdf+="xref\n0 8\n0000000000 65535 f \n"+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n${sx}\n%%EOF\n`;
 const maxLine=Math.max(...pdf.split("\n").map(s=>s.length));if(maxLine>255||[...pdf].some(c=>c.charCodeAt(0)>127))throw Error("ASCII/line limits");
 offsets.forEach((n,i)=>{if(!pdf.slice(n).startsWith(`${i+1} 0 obj\n`))throw Error("xref");});for(const obj of objs){if(!obj.includes("\nstream\n"))continue;const d=obj.split("\nstream\n")[1].slice(0,-10);if(d.length!==Number(obj.match(/\/Length (\d+)/)[1]))throw Error("stream length");}
 const inside=(x,y,r)=>x>r[0]&&x<r[0]+r[2]&&y>r[1]&&y<r[1]+r[3];
 const pixel=(x,y)=>{let c=white;for(const sh of shapes)if(inside(x,y,sh.rect))c=sh.rgb;return c;};
 const models=["last-row-first-byte-only","reversed-byte-bit-order","inverted-decoded-polarity","omit-counted-image"];
 const checks=[];let minimum=Infinity;
 for(const s of[1,2]){let visits=0,bad=0,wrong=Object.fromEntries(models.map(n=>[n,0]));
  for(const r of regions)for(let yy=r.rect[1]*s;yy<(r.rect[1]+r.rect[3])*s;yy++)for(let xx=r.rect[0]*s;xx<(r.rect[0]+r.rect[2])*s;xx++){
   const x=(xx+.5)/s,y=(yy+.5)/s,base=pixel(x,y),eq=(a,b)=>a.every((v,i)=>v===b[i]);visits++;if(!eq(base,r.rgb))bad++;
   for(const n of models){let c=base;if(inside(x,y,[16,120,128,64])){const row=3-Math.floor((y-120)/16),col=Math.floor((x-16)/4);let v=rows[row][col];if(n==="last-row-first-byte-only"&&row===3&&col>=8)v=1;if(n==="reversed-byte-bit-order")v=rows[row][(col&~7)+(7-(col&7))];if(n==="inverted-decoded-polarity")v=1-v;c=n==="omit-counted-image"?blue:v?white:black;}if(!eq(c,r.rgb))wrong[n]++;}
   for(const z of shapes){const[a,b,w,h]=z.rect,right=a+w,top=b+h,cl=(v,l,u)=>Math.max(l,Math.min(v,u));minimum=Math.min(minimum,Math.hypot(x-cl(x,a,right),y-b),Math.hypot(x-cl(x,a,right),y-top),Math.hypot(x-a,y-cl(y,b,top)),Math.hypot(x-right,y-cl(y,b,top)));}
  }
  if(bad||Object.values(wrong).some(v=>v===0))throw Error("analytic oracle/model");
  checks.push({dpi:72*s,visits,oracle_model_mismatches:bad,wrong_models:wrong});
 }
 if(minimum<2.25)throw Error("edge guard");
 const oracle={id:ID,license:"MIT",width:W,height:Ht,coordinate_system:"PDF points, bottom-left",tolerance:0,regions,scope:"Counted CCITT Group4 complete final-row image integration only. Existing raw decoder, packed sample order, polarity, filter-array alignment, nearest enlargement and layout controls receive no duplicate credit."},ob=JSON.stringify(oracle,null,2)+"\n";
 let cs=template.replace(/private const string Pdf = "[^"]*";/,'private const string Pdf = "'+B64(pdf)+'";').replace(/private const string Oracle = "[^"]*";/,'private const string Oracle = "'+B64(ob)+'";').replace(/Decode\(Pdf, "[^"]*"\)/,'Decode(Pdf, "'+H(pdf)+'")').replace(/Decode\(Oracle, "[^"]*"\)/,'Decode(Oracle, "'+H(ob)+'")').replace(/int expectedVisits = \d+;/,"int expectedVisits = "+checks[0].visits+";");
 const payload={id:ID,width:32,height:4,rows_top_down:rows.map(r=>r.join("")),decoded_hex:rawHex,decoded_bytes:raw.length,decoded_sha256:Hraw(raw),counted_bits:bits,counted_hex:hex(counted),counted_bytes:counted.length,counted_sha256:Hraw(counted),terminated_hex:hex(terminated),terminated_bytes:terminated.length,terminated_sha256:Hraw(terminated),eofb_bits:"000000000001000000000001",coding_words:{horizontal:"001",white4:wc[4],white8:wc[8],black4:bc[4],black8:bc[8]},mode_proof:modeProof};
 const proof={status:"Hosted authoring/analytic checks only; no runtime compile, reference or product execution",structure:{objects:7,offsets,startxref:sx,streams:4,all_stream_lengths_verified:true,ascii:true,maximum_line_bytes:maxLine},validity:"All128original samples are fully specified. Twelve ordinary horizontal coding pairs are the T6-selected mode: no pass condition and vertical displacement greater than3. Four complete rows consume136bits exactly, with no missing codeword or byte padding. Counted stream ends at the declared4rows without EOFB, per EndOfBlock false; terminated control appends the standard two-EOL EOFB. No damaged-row recovery or borrowed bits.",checks,minimum_boundary_clearance_points:minimum,independent_ccitt_decode_bits:pos,independent_decoded_rows:4,ignored_EndOfBlock_model:"Visually equivalent for this complete counted image and deliberately not a discriminator; no parameter-forwarding or internal branch credit."};
 return{"original.pdf":pdf,"oracle.json":ob,"CcittCountedFinalRowTests.cs":cs,"ccitt-payload.json":JSON.stringify(payload,null,2)+"\n","model-proof.json":JSON.stringify(proof,null,2)+"\n"};
}
const root=path.dirname(fileURLToPath(import.meta.url));
const H=s=>createHash('sha256').update(s,'utf8').digest('hex');
const Hraw=s=>createHash('sha256').update(Buffer.from(s,'latin1')).digest('hex');
const B64=s=>Buffer.from(s,'utf8').toString('base64');
const out=generate(fs.readFileSync(path.join(root,'author-template.cs.txt'),'utf8'),H,B64,Hraw);
for(const[name,text]of Object.entries(out))fs.writeFileSync(path.join(root,name),text,'utf8');
console.log(JSON.stringify(Object.entries(out).map(([name,text])=>({name,bytes:Buffer.byteLength(text,'utf8'),sha256:H(text)})),null,2));
