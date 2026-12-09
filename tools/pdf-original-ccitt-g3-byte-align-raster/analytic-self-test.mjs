// SPDX-License-Identifier: MIT
export function check(model,oracle,pdf) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),bits=hex=>[...hex].map(h=>parseInt(h,16).toString(2).padStart(4,"0")).join("");
 // Small independent prefix decoder for only the five ordinary codewords in this original.
 const table=[{"1011":4,"10011":8,"001000":12},{"011":4,"000101":8}];
 const decode=(hex,align)=>{
  const s=bits(hex),rows=[],starts=[],ends=[],padding=[];let pos=0;
  for(let r=0;r<4;r++){
   const pad=align?(8-pos%8)%8:0;if(s.slice(pos,pos+pad)!=="0".repeat(pad))throw Error("Nonzero alignment bits");padding.push(pad);pos+=pad;starts.push(pos);
   let x=0,black=0;const out=[];
   while(x<16){let found=false;for(let n=1;n<=6;n++){const code=s.slice(pos,pos+n),run=table[black][code];if(run!==undefined){pos+=n;x+=run;if(x>16)throw Error("Row overflow");out.push(...Array(run).fill(black?0:1));black^=1;found=true;break;}}if(!found)throw Error("Unexpected code in authored input");}
   rows.push(out.join(""));ends.push(pos);
  }
  if(s.slice(pos)!=="0".repeat(s.length-pos))throw Error("Unexpected suffix");
  return {rows,starts,ends,padding,consumed_bits:pos,final_zero_fill:s.length-pos};
 };
 const expected=["1111000011110000","1111111100000000","1111111111110000","1111000000001111"];
 const a=decode(model.aligned_hex,true),c=decode(model.continuous_hex,false);
 if(!same(a.rows,expected)||!same(c.rows,expected)||!same(a.starts,[0,16,32,48])||!same(a.ends,[14,27,41,62])||a.final_zero_fill!==2||c.consumed_bits!==48||c.final_zero_fill!==0)throw Error("Encoded row binding");
 if(model.aligned_hex!=="b76c98a02180b16c"||model.continuous_hex!=="b76e6290ec5b"||model.raw_white1_hex!=="f0f0ff00fff0f00f"||bits(model.raw_white1_hex)!==expected.join(""))throw Error("Literal sample bytes");
 if(!same(model.row_bit_lengths,[14,11,9,14])||!same(model.zero_padding_per_row,[2,5,7,2]))throw Error("Complete row lengths");
 if(bits(model.aligned_hex).includes("000000000001")||bits(model.continuous_hex).includes("000000000001"))throw Error("Unexpected EOL");
 const literal=[[255,0,255,0],[255,255,0,0],[255,255,255,0],[255,0,0,255]],bases=[24,184,344,504];
 const paint=(x,y,mode="literal")=>{
  if(4<=x&&x<20&&144<=y&&y<152)return 0;
  for(let p=0;p<4;p++)if(bases[p]<=x&&x<bases[p]+96&&32<=y&&y<128){
   const r=3-Math.floor((y-32)/24),c=Math.floor((x-bases[p])/24);let v=literal[r][c];
   if(p===0){if(mode==="missing-later-rows"&&r>0)v=255;if(mode==="repeat-first-row")v=literal[0][c];if(mode==="reverse-rows")v=literal[3-r][c];if(mode==="inverse-polarity")v=255-v;}return v;
  }
  return 255;
 };
 if(oracle.width!==640||oracle.height!==160||oracle.regions.length!==82||!same(oracle.dpis,[72,144]))throw Error("Oracle dimensions");
 const seen=new Set();for(const g of oracle.regions){const[x,y,w,h]=g.rect;if(!g.rect.every(Number.isInteger)||x<0||y<0||w<=0||h<=0||x+w>640||y+h>160||![0,255].includes(g.rgb[0])||!g.rgb.every(v=>v===g.rgb[0]))throw Error("Guard bounds/color");
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const k=yy*640+xx;if(seen.has(k))throw Error("Guard overlap");seen.add(k);}
 }
 const rows=[];
 for(const s of [1,2]){
  let visits=0;const counts={wrong:0,missing_later_rows:0,repeat_first_row:0,reverse_rows:0,inverse_polarity:0,wrong_origin:0,wrong_scale:0,altered_interior:0};
  for(const g of oracle.regions){const[x,y,w,h]=g.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){
   const px=(xx+.5)/s,py=(yy+.5)/s,c=g.rgb[0];visits++;counts.wrong+=paint(px,py)!==c;
   for(const mode of ["missing-later-rows","repeat-first-row","reverse-rows","inverse-polarity"])counts[mode.replaceAll("-","_")]+=paint(px,py,mode)!==c;
   counts.wrong_origin+=paint(px,160-py)!==c;counts.wrong_scale+=paint(px/2,py/2)!==c;
   counts.altered_interior+=(xx===50*s&&yy===106*s?255:paint(px,py))!==c;
  }}
  if(visits!==39968*s*s||counts.wrong||counts.altered_interior!==1||Object.entries(counts).some(([k,v])=>k!=="wrong"&&v<1))throw Error("Flat or negative controls");
  rows.push({dpi:72*s,width:640*s,height:160*s,visits,...counts});
 }
 if(!/^[\x00-\x7f]*$/.test(pdf)||!pdf.startsWith("%PDF-1.7\n")||!model.xref_offsets.every((n,i)=>pdf.slice(n).startsWith((i+1)+" 0 obj\n"))||!pdf.slice(model.startxref).startsWith("xref\n0 8\n"))throw Error("ASCII structure");
 if(Math.max(...pdf.split("\n").map(s=>s.length))>255||!pdf.endsWith("startxref\n"+model.startxref+"\n%%EOF\n"))throw Error("Line or xref");
 const streams=[];let m,re=/<< ([\s\S]*?) \/Length (\d+) >>\nstream\n/g;
 while((m=re.exec(pdf))){const begin=re.lastIndex,length=Number(m[2]);if(pdf.slice(begin+length,begin+length+9)!=="endstream")throw Error("Stream length");streams.push(pdf.slice(begin,begin+length));}
 if(streams.length!==4||streams[0].length!==model.page_stream_bytes||!same(streams.slice(1),[model.aligned_hex+">\n",model.continuous_hex+">\n",model.raw_white1_hex+">\n"]))throw Error("ASCIIHex payload binding");
 if(!pdf.includes("/K 0 /EndOfLine false /EncodedByteAlign true /Columns 16 /Rows 4 /EndOfBlock false /BlackIs1 false")||!pdf.includes("/K 0 /EndOfLine false /EncodedByteAlign false /Columns 16 /Rows 4 /EndOfBlock false /BlackIs1 false"))throw Error("Parameter binding");
 const want=new Set(["pdfium72","pdfium144","pdfjs72","pdfjs144","mupdf72","mupdf144"]),complete=a=>a.length===6&&new Set(a).size===6&&a.every(x=>want.has(x));
 if(!complete([...want])||complete([...want].slice(1))||complete([...want].slice(0,5).concat("pdfium72")))throw Error("Capture set");
 const dim=(w,h,dpi)=>[72,144].includes(dpi)&&w===640*dpi/72&&h===160*dpi/72;if(!dim(640,160,72)||!dim(1280,320,144)||dim(640,160,144)||dim(1280,319,144))throw Error("Dimension gate");
 return {synthetic_only:true,not_native_PDF_evidence:true,independent_literal_samples_and_flat_controls:true,disjoint_guards:82,aligned_prefix_decode:a,continuous_prefix_decode:c,rows,missing_engine_rejected:true,duplicate_engine_rejected:true,wrong_dimensions_rejected:true,ascii_structure:{objects:7,streams:4,all_offsets_and_lengths_match:true},native_reference_captures:0,product_runs:0,analyzer_builds:0};
}

// Node analytic replay only, not native PDF evidence.
import fs from "node:fs";
const P=new URL(".",import.meta.url),r=check(JSON.parse(fs.readFileSync(new URL("model-proof.json",P),"utf8")),JSON.parse(fs.readFileSync(new URL("oracle.json",P),"utf8")),fs.readFileSync(new URL("original.pdf",P),"utf8"));
fs.writeFileSync(new URL("analytic-node-check.json",P),JSON.stringify(r,null,2)+"\n");
console.log(JSON.stringify(r));
