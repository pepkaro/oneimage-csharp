// SPDX-License-Identifier: MIT
export function check(model,oracle,pdf) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const bounds=(anchor,rise,advance=0)=>{
  const corners=[[0,0],[400,0],[400,200],[0,200]].map(([x,y])=>[anchor[0]-(.04*y+rise),anchor[1]+advance+.04*x]);
  const xs=corners.map(p=>p[0]),ys=corners.map(p=>p[1]);
  return [Math.min(...xs),Math.min(...ys),Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys)];
 };
 const derived=[bounds([88,24],12,0),bounds([88,24],12,24),bounds([88,24],0,48)];
 if(!same(derived,[[68,24,8,16],[68,48,8,16],[80,72,8,16]])||!same(derived,model.subject_page_ink_rectangles))throw Error("Independent transform");
 const anchors=[[204,24],[204,48],[216,72]],explicit=anchors.map(p=>bounds(p,0));
 if(!same(explicit,derived.map(([x,y,w,h])=>[x+128,y,w,h])))throw Error("Explicit zero-rise controls");
 if(model.font_size*model.font_matrix[0]*model.glyph_width!==24||model.rotation_determinant!==1||!same(model.glyph_bbox,[0,0,400,200])||!same(model.font_bbox,model.glyph_bbox))throw Error("Metrics");
 // Literal rectangles, independently enumerated rather than obtained from any PDF engine.
 const subject=[[68,24,8,16],[68,48,8,16],[80,72,8,16]];
 const controls=[[196,24,8,16],[196,48,8,16],[208,72,8,16],[336,24,8,16],[336,48,8,16],[336,72,8,16],[452,24,8,16],[452,48,8,16],[464,72,8,16],[8,112,16,8]];
 const models={literal:subject,ignored_rise:[[80,24,8,16],[80,48,8,16],[80,72,8,16]],page_y_rise:[[80,36,8,16],[80,60,8,16],[80,72,8,16]],cumulative_rise:[[68,24,8,16],[56,48,8,16],[56,72,8,16]],reset_ignored:[[68,24,8,16],[68,48,8,16],[68,72,8,16]]};
 const paint=(x,y,mode="literal")=>models[mode].concat(controls).some(([a,b,w,h])=>a<=x&&x<a+w&&b<=y&&y<b+h)?0:255;
 if(oracle.width!==512||oracle.height!==128||!same(oracle.dpis,[72,144])||oracle.regions.length!==66)throw Error("Oracle shape");
 const seen=new Set();
 for(const g of oracle.regions){const[x,y,w,h]=g.rect;if(!g.rect.every(Number.isInteger)||x<0||y<0||x+w>512||y+h>128||w<=0||h<=0||!g.rgb.every(v=>v===g.rgb[0])||![0,255].includes(g.rgb[0]))throw Error("Guard");
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const k=yy*512+xx;if(seen.has(k))throw Error("Guard overlap");seen.add(k);}
 }
 const rows=[];
 for(const s of [1,2]){
  const counts={wrong:0,ignored_rise:0,page_y_rise:0,cumulative_rise:0,reset_ignored:0,wrong_origin:0,wrong_scale:0,altered_interior:0};let visits=0;
  for(const g of oracle.regions){const[x,y,w,h]=g.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){
   const px=(xx+.5)/s,py=(yy+.5)/s,c=g.rgb[0];visits++;
   counts.wrong+=paint(px,py)!==c;
   for(const m of ["ignored_rise","page_y_rise","cumulative_rise","reset_ignored"])counts[m]+=paint(px,py,m)!==c;
   counts.wrong_origin+=paint(px,128-py)!==c;
   counts.wrong_scale+=paint(px/2,py/2)!==c;
   counts.altered_interior+=(xx===70*s&&yy===26*s?255:paint(px,py))!==c;
  }}
  if(visits!==12960*s*s||visits!==model.visits72*s*s||counts.wrong||counts.altered_interior!==1||Object.entries(counts).some(([k,v])=>k!=="wrong"&&v<1))throw Error("Analytic/negative checks");
  rows.push({dpi:72*s,width:512*s,height:128*s,visits,...counts});
 }
 if(!/^[\x00-\x7f]*$/.test(pdf)||!pdf.startsWith("%PDF-1.7\n")||!model.xref_offsets.every((n,i)=>pdf.slice(n).startsWith((i+1)+" 0 obj\n"))||!pdf.slice(model.startxref).startsWith("xref\n0 7\n"))throw Error("Object/xref binding");
 const xref=pdf.slice(model.startxref).split("\n");model.xref_offsets.forEach((offset,i)=>{if(xref[i+3]!==String(offset).padStart(10,"0")+" 00000 n ")throw Error("xref record");});
 if(!pdf.endsWith("startxref\n"+model.startxref+"\n%%EOF\n"))throw Error("startxref");
 const streams=[];let m,re=/<< \/Length (\d+) >>\nstream\n/g;
 while((m=re.exec(pdf))){const begin=re.lastIndex,length=Number(m[1]);if(pdf.slice(begin+length,begin+length+9)!=="endstream")throw Error("Stream length");streams.push(pdf.slice(begin,begin+length));}
 if(streams.length!==2||streams[0].length!==model.page_stream_bytes||streams[1].length!==model.glyph_stream_bytes||streams[1]!=="600 0 0 0 400 200 d1\n0 0 400 200 re f\n")throw Error("Font stream");
 if(!streams[0].startsWith("0 g BT /F 40 Tf 0 Tc 0 Tw 100 Tz 0 Tr 12 Ts 0 1 -1 0 88 24 Tm (AA) Tj 0 Ts (A) Tj ET\n"))throw Error("Subject operator binding");
 if(!pdf.includes("/FontMatrix [.001 0 0 .001 0 0]")||!pdf.includes("/FirstChar 65 /LastChar 65 /Widths [600] /Resources << >>"))throw Error("Self-contained font");
 const want=new Set(["pdfium72","pdfium144","pdfjs72","pdfjs144","mupdf72","mupdf144"]),complete=a=>a.length===6&&new Set(a).size===6&&a.every(x=>want.has(x));
 if(!complete([...want])||complete([...want].slice(1))||complete([...want].slice(0,5).concat("pdfium72")))throw Error("Capture-set gate");
 const dimensions=(w,h,dpi)=>[72,144].includes(dpi)&&w===512*dpi/72&&h===128*dpi/72;
 if(!dimensions(512,128,72)||!dimensions(1024,256,144)||dimensions(512,128,144)||dimensions(1024,255,144))throw Error("Capture dimensions");
 return {synthetic_only:true,not_native_PDF_evidence:true,independent_glyph_transform_and_literal_rectangles:true,disjoint_guards:66,rows,missing_engine_rejected:true,duplicate_engine_rejected:true,wrong_dimensions_rejected:true,ascii_structure:{objects:6,streams:2,all_offsets_and_lengths_match:true},native_captures:0,product_runs:0,analyzer_builds:0};
}

// Node analytic replay only; not a PDF parser or renderer.
import fs from "node:fs";
const P=new URL(".",import.meta.url);
const r=check(JSON.parse(fs.readFileSync(new URL("model-proof.json",P),"utf8")),JSON.parse(fs.readFileSync(new URL("oracle.json",P),"utf8")),fs.readFileSync(new URL("original.pdf",P),"utf8"));
fs.writeFileSync(new URL("analytic-node-check.json",P),JSON.stringify(r,null,2)+"\n");
console.log(JSON.stringify(r));
