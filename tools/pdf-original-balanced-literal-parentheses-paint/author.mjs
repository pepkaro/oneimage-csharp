// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const H=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex"),B=s=>Buffer.from(s,"utf8").toString("base64");
const build=function(template,H,B){
 const slug="balanced-literal-parentheses-paint",W=512,Ht=192,origins=[16,144,272,400],Y=112;
 const parts=["0 g\nBT /F1 32 Tf 1 0 0 1 16 112 Tm ((X)) Tj ET\n","BT /F1 32 Tf 1 0 0 1 144 112 Tm (LXR) Tj ET\n","BT /F1 32 Tf 1 0 0 1 272 112 Tm (L) Tj 1 0 0 1 304 112 Tm (X) Tj 1 0 0 1 336 112 Tm (R) Tj ET\n"];
 const rects=[[0,0,8,32],[8,0,8,8],[8,24,8,8],[32,0,24,32],[80,0,8,32],[72,0,8,8],[72,24,8,8]];
 parts.push(rects.map(([x,y,w,h])=>`${x+400} ${y+Y} ${w} ${h} re f`).join("\n")+"\n16 176 24 8 re f\n");
 const stream=(s,e="")=>`<< ${e} /Length ${s.length} >>\nstream\n${s}\nendstream`;
 const widths=Array(49).fill(1000).join(" ");
 const objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>","<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 192] /CropBox [0 0 512 192] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",stream(parts.join("")),`<< /Type /Font /Subtype /Type3 /FontBBox [0 0 750 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /leftMark 6 0 R /centerMark 7 0 R /rightMark 8 0 R >> /Encoding << /Type /Encoding /Differences [40 /leftMark /rightMark 76 /leftMark 82 /rightMark 88 /centerMark] >> /FirstChar 40 /LastChar 88 /Widths [${widths}] /Resources << >> >>`,stream("1000 0 0 0 500 1000 d1\n0 0 250 1000 re f\n250 0 250 250 re f\n250 750 250 250 re f\n"),stream("1000 0 0 0 750 1000 d1\n0 0 750 1000 re f\n"),stream("1000 0 250 0 750 1000 d1\n500 0 250 1000 re f\n250 0 250 250 re f\n250 750 250 250 re f\n")];
 let pdf="%PDF-2.0\n",offs=[];for(let i=0;i<objects.length;i++){offs.push(pdf.length);pdf+=`${i+1} 0 obj\n${objects[i]}\nendobj\n`;}const xref=pdf.length,id=H("original MIT "+slug+":"+parts[0]).slice(0,32);pdf+="xref\n0 9\n0000000000 65535 f \n"+offs.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size 9 /Root 1 0 R /ID [<${id}><${id}>] >>\nstartxref\n${xref}\n%%EOF\n`;
 const regions=[],add=(name,rect,rgb)=>regions.push({name,rect,rgb});
 const probes=[["left-stem",[2,2,4,28],0],["left-bottom",[10,2,4,4],0],["left-top",[10,26,4,4],0],["left-hollow",[10,10,4,12],255],["center",[34,2,20,28],0],["right-stem",[82,2,4,28],0],["right-bottom",[74,2,4,4],0],["right-top",[74,26,4,4],0],["right-hollow",[74,10,4,12],255],["first-gap",[20,2,8,28],255],["second-gap",[60,2,8,28],255],["below",[2,-10,84,6],255],["above",[2,36,84,6],255]];
 const labels=["raw","alias","positioned","flat"];
 origins.forEach((x,i)=>probes.forEach(([name,[a,b,w,h],c])=>add(`${labels[i]}-${name}`,[x+a,Y+b,w,h],[c,c,c])));
 add("paper-bottom",[8,8,496,80],[255,255,255]);add("paper-top",[48,176,456,12],[255,255,255]);add("paper-left",[0,104,12,48],[255,255,255]);add("paper-right",[500,104,12,48],[255,255,255]);add("orientation-black",[20,178,16,4],[0,0,0]);
 const m1={},m2={},m3={};
 for(const side of["left","right"])for(const part of["stem","bottom","top"]){const n=`raw-${side}-${part}`;m2[n]=[255,255,255];if(side==="right")m1[n]=[255,255,255];}
 for(const panel of["raw","alias","positioned"])for(const side of["left","right"])for(const part of["stem","bottom","top"])m3[`${panel}-${side}-${part}`]=[255,255,255];
 const models={raw_closing_mark_omitted:{overrides:m1,wrong72:144,wrong144:576},raw_parenthesis_marks_omitted:{overrides:m2,wrong72:288,wrong144:1152},all_text_parenthesis_marks_omitted:{overrides:m3,wrong72:864,wrong144:3456}};
 const visits=regions.reduce((n,r)=>n+r.rect[2]*r.rect[3],0);
 const oracle=JSON.stringify({id:slug,version:1,width:W,height:Ht,page:0,dpis:[72,144],coordinates:"PDF bottom-left integer guard rectangles; opaque interiors only; capture rows flipped once",regions,visits72:visits,models},null,2)+"\n";
 let cs=template.replaceAll("CalculatorSignedIdivTintTests","BalancedLiteralParenthesesPaintTests").replaceAll("SignedIntegerQuotientsReachTintPaintingWithoutFlooring","BalancedParenthesesRemainVisibleCharacterCodesInTextPainting").replaceAll("calculator-signed-idiv-tint",slug).replace("Assert.Equal(384 * scale","Assert.Equal(512 * scale").replace("Assert.Equal(240 * scale","Assert.Equal(192 * scale").replace('[Trait("Section", "7.10.5")]','[Trait("Section", "7.3.4.2")]').replace("// ISO32000-1:2008 7.10.5/Table42 and8.6.6.4; PLRM3 idiv, printedp605.\n// Valid signed integer division discards the fractional quotient before tint painting.","// ISO32000-2:2020 amended7.3.4.2 and9.4.3: balanced literal parentheses are character data.\n// Original Type3 glyph aliases, explicit-position and independent flat controls; no new lexer credit.");
 cs=cs.replace("@@PDF@@",B(pdf)).replace("@@ORACLE@@",B(oracle)).replace("@@PDF_HASH@@",H(pdf)).replace("@@ORACLE_HASH@@",H(oracle)).replace("@@VISITS@@",String(visits));
 return{"original.pdf":pdf,"oracle.json":oracle,"BalancedLiteralParenthesesPaintTests.cs":cs,"manifest.json":JSON.stringify({schema_version:1,batch:"ISO-BALANCED-LITERAL-PARENTHESES-RASTER-01",status:"preflight only",fixture_version:"2.0",cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,page_count:1,dpis:[72,144],width:W,height:Ht,user_unit:1,license:"MIT",contract:"The inner balanced parentheses in literal ((X)) are codes28/29 and paint authored marks; ordinary L/R glyph aliases, explicit positioning and flat controls match.",scope:"Raster integration only; existing lexer unit coverage retained",upstream_association:{status:"not established",full_row_credit:false}}]},null,2)+"\n","model-proof.json":JSON.stringify({status:"analytic only, not captures",source_literal:"((X))",expected_string_bytes_hex:"285829",expected_codes:[40,88,41],alias_literal:"(LXR)",alias_codes:[76,88,82],alias_charprocs_identical:true,font:{type:"original Type3",font_matrix:[.001,0,0,.001,0,0],size:32,widths_count:49,all_widths:1000,advance:32,external_assets:0,tight_glyph_bboxes:{leftMark:[0,0,500,1000],centerMark:[0,0,750,1000],rightMark:[250,0,750,1000]}},flat_rectangles_relative:rects,panel_origins:origins,baseline:Y,regions:regions.length,visits72:visits,visits144:visits*4,models,legal_sequences:"All BT/ET pairs independent and balanced; Tf/Tm/Tj only inside text; d1 then complete re/f glyph graphics; flat re/f after ET; no q/Q, transfer or synthetic annotation route."},null,2)+"\n"};
};
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),H,B);
const expected={"schema_version":1,"files":{"original.pdf":{"bytes":1906,"sha256":"de52da5f05a389dec964e9c07f15465ab4b2c6c6e13ac1e2bfc3d1f0bcfc42ec"},"oracle.json":{"bytes":13033,"sha256":"e2861635a7aeecd8e96dfc441738f551b44519fd03e55435b364852f2e2a4df9"},"BalancedLiteralParenthesesPaintTests.cs":{"bytes":23882,"sha256":"6c93fa30e63812ad59b1447fe7d3a0b70af410aec040619c9dea7556c911a9c8"},"manifest.json":{"bytes":886,"sha256":"4f5aa9321fa773dc72d6177616c57a2d23bce636a23fdf5f4f08fc76f7a304b1"},"model-proof.json":{"bytes":4182,"sha256":"ef2338279e5aa800d904edff02b206621e745c6463c52e89aff4b44449947d79"}}};
for(const [n,s] of Object.entries(files)){
 if(Buffer.byteLength(s)!==expected.files[n].bytes||H(s)!==expected.files[n].sha256)throw Error("Frozen output mismatch: "+n);
 const p=path.join(root,n);
 if(fs.existsSync(p)&&!fs.readFileSync(p).equals(Buffer.from(s)))throw Error("Refusing to overwrite different bytes: "+n);
}
for(const [n,s]of Object.entries(files))if(!fs.existsSync(path.join(root,n)))fs.writeFileSync(path.join(root,n),s);
console.log(JSON.stringify({replayed:Object.keys(files).length,all_frozen_hashes_match:true}));
