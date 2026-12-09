// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import crypto from "node:crypto";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const H=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex"),B=s=>Buffer.from(s,"utf8").toString("base64"),HB=a=>crypto.createHash("sha256").update(Buffer.from(a)).digest("hex");
const build=function build(template,H,B,HB){
 const id="ISO-CCITT-BLACKIS1-DECODE-RASTER-01",slug="ccitt-blackis1-decode-raster",W=384,Ht=208;
 const white=[255,255,255],black=[0,0,0],blue=[0,0,255];
 const literal=["111111110000000011110000","111100001111111100000000","111111110000000011110000","111100001111111100000000"];
 const rows=literal.map(s=>Array.from(s,Number)),pairs=[[[8,8],[4,4]],[[4,4],[8,8]],[[8,8],[4,4]],[[4,4],[8,8]]];
 const wc={4:"1011",8:"10011"},bc={4:"011",8:"000101"},modeProof=[];let bits="",ref=Array(24).fill(1);
 for(let y=0;y<4;y++){
  let a0=0;const transitions=[];for(let x=1;x<24;x++)if(ref[x]!==ref[x-1])transitions.push({x,toBlack:ref[x]===0});
  const authored=[];
  for(const[w,b]of pairs[y]){
   const a1=a0+w,a2=a1+b,b1=transitions.find(t=>t.x>a0&&t.toBlack)?.x??24,b2=transitions.find(t=>t.x>b1)?.x??24;
   const mode=b2<a1?"pass":Math.abs(a1-b1)<=3?"vertical":"horizontal";
   if(mode!=="horizontal")throw Error("T6 noncanonical H");
   modeProof.push({row:y,a0,a1,a2,b1,b2,mode});bits+="001"+wc[w]+bc[b];a0=a2;
   authored.push(...Array(w).fill(1),...Array(b).fill(0));
  }
  if(a0!==24||JSON.stringify(authored)!==JSON.stringify(rows[y]))throw Error("literal row disagreement");
  ref=rows[y];
 }
 if(bits.length!==96||bits.length%8)throw Error("bounded bit packing");
 const encodedBits=bits+"000000000001000000000001",ccitt=encodedBits.match(/.{8}/g).map(s=>parseInt(s,2));
 const raw=[];for(const s of literal)for(let i=0;i<24;i+=8)raw.push(parseInt(s.slice(i,i+8),2));
 let pos=0;const decoded=[];
 function term(isBlack){let s="";const map=isBlack?{"011":4,"000101":8}:{"1011":4,"10011":8};for(let i=0;i<6;i++){s+=encodedBits[pos++];if(map[s]!==undefined)return map[s];}throw Error("code");}
 for(let y=0;y<4;y++){const row=[];while(row.length<24){if(encodedBits.slice(pos,pos+3)!=="001")throw Error("H");pos+=3;const a=term(false),b=term(true);row.push(...Array(a).fill(1),...Array(b).fill(0));}
  if(row.length!==24)throw Error("row overrun");decoded.push(row);
 }
 if(pos!==96||encodedBits.slice(pos)!=="000000000001000000000001"||JSON.stringify(decoded)!==JSON.stringify(rows))throw Error("independent reconstruction");
 const panels=[
 {id:"false-normal",x:16,y:120,resource:"False",inverse:false},
 {id:"true-compensated",x:144,y:120,resource:"Comp",inverse:false},
 {id:"flat-normal",x:272,y:120,resource:null,inverse:false},
 {id:"true-uncompensated",x:16,y:24,resource:"Plain",inverse:true},
 {id:"raw-normal",x:144,y:24,resource:"Raw",inverse:false},
 {id:"flat-inverse",x:272,y:24,resource:null,inverse:true}
 ];
 const ops=["q",`1 g 0 0 ${W} ${Ht} re f`],regions=[];
 for(const p of panels){
  ops.push(`0 0 1 rg ${p.x-8} ${p.y-8} 112 80 re f`,`1 g ${p.x} ${p.y} 96 64 re f`);
  if(p.resource)ops.push(`q 96 0 0 64 ${p.x} ${p.y} cm /${p.resource} Do Q`);
  for(let r=0;r<4;r++)for(let c=0;c<24;){
   const start=c,v=rows[r][c];while(c<24&&rows[r][c]===v)c++;
   const isWhite=p.inverse?1-v:v,rgb=isWhite?white:black,x=p.x+start*4,y=p.y+(3-r)*16,w=(c-start)*4;
   if(!p.resource)ops.push(`${isWhite?1:0} g ${x} ${y} ${w} 16 re f`);
   regions.push({name:`${p.id}-r${r}-x${start}`,rect:[x+2,y+2,w-4,12],rgb});
  }
  regions.push({name:p.id+"-frame",rect:[p.x-6,p.y+2,2,60],rgb:blue});
 }
 regions.push({name:"gap-left",rect:[124,24,8,160],rgb:white},{name:"gap-right",rect:[252,24,8,160],rgb:white},{name:"middle-paper",rect:[16,100,352,8],rgb:white},{name:"upper-paper",rect:[8,196,352,4],rgb:white},{name:"lower-paper",rect:[8,8,352,4],rgb:white});
 ops.push("0 g 374 196 8 8 re f","Q");regions.push({name:"orientation-witness",rect:[376,198,4,4],rgb:black});
 const models={};
 for(const[id,prefixes]of Object.entries({ignore_blackis1:["true-compensated-","true-uncompensated-"],ignore_decode:["true-compensated-"],always_blackis1_true:["false-normal-"]})){
  const overrides={};let wrong=0,cells=0;
  for(const r of regions)if(!r.name.endsWith("-frame")&&prefixes.some(p=>r.name.startsWith(p))){overrides[r.name]=r.rgb.map(v=>255-v);wrong+=r.rect[2]*r.rect[3];cells++;}
  if(!wrong)throw Error("negative");
  models[id]={overrides,wrong72:wrong,wrong144:wrong*4,wrongRunGuards:cells};
 }
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema:1,id,width:W,height:Ht,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"Exact opaque black/white/blue interiors; no antialiased-edge scoring",annotations:false,literal_white1_rows:literal,panels,regions,models,visits72:visits,visits144:visits*4,scope:"CCITT BlackIs1 plus image Decode reaching OneImage raster painting, including double compensation. Existing raw decoder, image-sample polarity, final-row behavior, filter alignment and general1bit painting keep prior credit. No upstream visual mapping."};
 const hex=a=>a.map(v=>v.toString(16).padStart(2,"0")).join("").toUpperCase()+">\n",content=ops.join("\n")+"\n";
 const stream=(dict,data)=>`<< ${dict} /Length ${data.length} >>\nstream\n${data}endstream`;
 const common="/Type /XObject /Subtype /Image /Width 24 /Height 4 /ColorSpace /DeviceGray /BitsPerComponent 1 /Interpolate false";
 const parms=(flag,decode)=>common+` /Decode [${decode}] /Filter [/ASCIIHexDecode /CCITTFaxDecode] /DecodeParms [null << /K -1 /Columns 24 /Rows 4 /EndOfBlock true /BlackIs1 ${flag} >>]`;
 const objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${Ht}] /CropBox [0 0 ${W} ${Ht}] /Resources << /XObject << /False 5 0 R /Comp 6 0 R /Plain 7 0 R /Raw 8 0 R >> >> /Contents 4 0 R >>`,stream("",content),stream(parms("false","0 1"),hex(ccitt)),stream(parms("true","1 0"),hex(ccitt)),stream(parms("true","0 1"),hex(ccitt)),stream(common+" /Decode [0 1] /Filter /ASCIIHexDecode",hex(raw))];
 let pdf="%PDF-1.7\n% Original MIT CCITT BlackIs1 Decode raster controls\n",offsets=[];
 for(let i=0;i<objects.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objects[i]}\nendobj\n`;}
 const sx=pdf.length;pdf+=`xref\n0 9\n0000000000 65535 f \n`+offsets.map(o=>String(o).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n${sx}\n%%EOF\n`;
 if([...pdf].some(c=>c.charCodeAt(0)>127))throw Error("nonASCII");
 const J=x=>JSON.stringify(x,null,2)+"\n",ob=J(oracle);
 let source=template.replaceAll("CalculatorSignedIdivTintTests","CcittBlackIs1DecodeRasterTests").replaceAll("SignedIntegerQuotientsReachTintPaintingWithoutFlooring","BlackIs1AndDecodeComposeBeforeImagePainting").replaceAll('"7.10.5"','"7.4.6"').replaceAll("384 * scale",W+" * scale").replaceAll("240 * scale",Ht+" * scale").replaceAll("calculator-signed-idiv-tint",slug).replace("// ISO32000-1:2008 7.10.5/Table42 and8.6.6.4; PLRM3 idiv, printedp605.","// ISO32000-1:2008 7.4.6/Table11 and8.9.5.2: CCITT sample polarity then image Decode.").replace("// Valid signed integer division discards the fractional quotient before tint painting.","// Original complete T6 rows; compensated, inverse, raw and independent flat controls.");
 for(const[k,v]of Object.entries({PDF:B(pdf),ORACLE:B(ob),PDF_HASH:H(pdf),ORACLE_HASH:H(ob),VISITS:String(visits)}))source=source.replaceAll("@@"+k+"@@",v);
 if(source.includes("@@"))throw Error("template");
 const payload={id,raw_hex:hex(raw).trim().slice(0,-1),raw_bytes:12,raw_sha256:HB(raw),ccitt_hex:hex(ccitt).trim().slice(0,-1),ccitt_bytes:15,ccitt_sha256:HB(ccitt),coding:"T6 Group4 horizontal modes only, each selected by the standard pass/vertical/horizontal conditions",white_terminating_codes:wc,black_terminating_codes:bc,pairs,encoded_row_bits:96,eofb_bits:24,total_bits:120,has_byte_padding:false,literal_white1_rows:literal,mode_proof:modeProof};
 const proof={status:"Hosted authoring and analytic checks only; native PDF/T6/renderer/compiler/product execution pending",structure:{objects:8,xref_entries:9,offsets,startxref:sx,ascii:true,stream_lengths:[content.length,hex(ccitt).length,hex(ccitt).length,hex(ccitt).length,hex(raw).length]},validity:"Every run is4 or8 pixels, every row24 pixels. Eight complete H pairs consume96bits and the standard24-bit EOFB completes120bits. No repair, missing codeword, truncated row, unknown operator, extreme resource or copied asset.",independent_huffman_reconstruction_matches_literal:true,horizontal_mode_conditions_all_checked:true,guards:{regions:regions.length,run_guards:96,minimum_clearance_points:2,visits72:visits,visits144:visits*4,wrong_models:Object.fromEntries(Object.entries(models).map(([k,v])=>[k,{wrong72:v.wrong72,wrong144:v.wrong144,wrongRunGuards:v.wrongRunGuards}]))},credit:{qualified_fixtures:0,executed_product_rows:0,upstream_visual_rows:0,new_decoder_arithmetic:0}};
 const manifest={schema:1,license:"MIT",status:"prepared only",cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,dpis:[72,144],width:W,height:Ht,annotations:false,user_unit:1}]};
 return {"original.pdf":pdf,"oracle.json":ob,"CcittBlackIs1DecodeRasterTests.cs":source,"ccitt-payload.json":J(payload),"manifest.json":J(manifest),"model-proof.json":J(proof)};
};
const outputs=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),H,B,HB),freeze=JSON.parse(fs.readFileSync(path.join(root,"public-input-hashes.json"),"utf8"));
for(const[n,s]of Object.entries(outputs)){const b=Buffer.from(s,"utf8"),m=freeze.files[n];if(!m||b.length!==m.bytes||H(s)!==m.sha256)throw Error("replay mismatch "+n);}
for(const[n,s]of Object.entries(outputs))fs.writeFileSync(path.join(root,n),s,"utf8");
console.log(JSON.stringify({generated:Object.keys(outputs).length,all_frozen_hashes_match:true}));
