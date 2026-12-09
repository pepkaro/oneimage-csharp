// SPDX-License-Identifier: MIT
export function check(model,oracle,pdf) {
 const decode85=text=>{
  if(!text.endsWith("~>"))throw Error("Missing ordinary EOD");
  const body=text.slice(0,-2);if(body.length%5||/[^!-u]/.test(body)||body.includes("EI"))throw Error("Complete ordinary groups");
  const out=[];
  for(let i=0;i<body.length;i+=5){let n=0;for(let j=0;j<5;j++)n=n*85+body.charCodeAt(i+j)-33;if(n>4294967295)throw Error("Overflow");out.push(Math.floor(n/16777216)%256,Math.floor(n/65536)%256,Math.floor(n/256)%256,n%256);}
  return out;
 };
 const decoded=decode85(model.ascii85);
 if(JSON.stringify(decoded)!==JSON.stringify(model.samples_top_down)||JSON.stringify(decoded)!==JSON.stringify(model.literal_top_down.flat()))throw Error("Sample binding");
 if(decoded.length!==16||model.complete_groups!==4||model.partial_groups||model.zero_group_shortcuts)throw Error("Small complete image");
 const xs=[24,128,232,336,440],black=[[0,80],[32,80],[16,64],[48,64],[0,48],[16,48],[32,32],[48,32]];
 const flat=(x,y,mode="literal")=>{
  if(4<=x&&x<20&&128<=y&&y<136)return 0;
  for(let p=0;p<xs.length;p++){
   const ox=xs[p];if(ox<=x&&x<ox+64&&112<=y&&y<120&&!(mode==="missing-following"&&p<2))return 0;
   if(ox<=x&&x<ox+64&&32<=y&&y<96){
    if(mode==="missing-inline"&&p<2)return 255;
    if(mode==="reverse-rows"&&p<2){const r=Math.floor((y-32)/16),c=Math.floor((x-ox)/16);return model.literal_top_down[r][c];}
    return black.some(([a,b])=>ox+a<=x&&x<ox+a+16&&b<=y&&y<b+16)?0:255;
   }
  }
  return 255;
 };
 const seen=new Set();
 for(const g of oracle.regions){const[x,y,w,h]=g.rect;if(x<0||y<0||x+w>544||y+h>144||w<=0||h<=0)throw Error("bounds");for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const k=yy*544+xx;if(seen.has(k))throw Error("overlapping guards");seen.add(k);}}
 const rows=[];
 for(const s of [1,2]){let visits=0,wrong=0,wrongOrigin=0,wrongScale=0,missingInline=0,missingFollowing=0,reverseRows=0,alteredInterior=0;
  for(const g of oracle.regions){const[x,y,w,h]=g.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){
   const px=(xx+.5)/s,py=(yy+.5)/s,c=g.rgb[0];visits++;wrong+=flat(px,py)!==c;wrongOrigin+=flat(px,144-py)!==c;wrongScale+=flat(px/2,py/2)!==c;missingInline+=flat(px,py,"missing-inline")!==c;missingFollowing+=flat(px,py,"missing-following")!==c;reverseRows+=flat(px,py,"reverse-rows")!==c;alteredInterior+=(xx===28*s&&yy===84*s?255:flat(px,py))!==c;
  }}
  if(wrong||visits!==model.visits72*s*s||!wrongOrigin||!wrongScale||missingInline!==1024*s*s||missingFollowing!==448*s*s||reverseRows!==1024*s*s||alteredInterior!==1)throw Error("Independent literal/negative controls");
  rows.push({dpi:72*s,width:544*s,height:144*s,visits,wrong,wrong_origin:wrongOrigin,wrong_scale:wrongScale,missing_inline_images:missingInline,missing_following_paint:missingFollowing,reversed_inline_rows:reverseRows,altered_interior:alteredInterior});
 }
 if(!/^[\x00-\x7f]*$/.test(pdf)||!model.xref_offsets.every((n,i)=>pdf.slice(n).startsWith((i+1)+" 0 obj\n"))||!pdf.slice(model.startxref).startsWith("xref\n"))throw Error("ASCII xref");
 const streams=[];let m,re=/<< ([^\n]*?)\/Length (\d+) >>\nstream\n/g;
 while((m=re.exec(pdf))){let begin=re.lastIndex,length=Number(m[2]);if(pdf.slice(begin+length,begin+length+9)!=="endstream")throw Error("Stream length");streams.push(pdf.slice(begin,begin+length));}
 if(streams.length!==3||streams[0].length!==model.page_stream_bytes||streams[1]!==model.ascii85+"\n")throw Error("Stream binding");
 const inlines=[...streams[0].matchAll(/BI ([^\n]+) ID\n([!-u]+~>)\nEI Q\n0 g (\d+) 112 64 8 re f/g)];
 if(inlines.length!==2||!inlines.every(x=>x[2]===model.ascii85)||inlines[0][3]!=="24"||inlines[1][3]!=="128")throw Error("Normal BI/ID/EI and following-paint binding");
 if(!inlines[0][1].includes("/F /A85")||!inlines[1][1].includes("/Filter /ASCII85Decode"))throw Error("Filter routes");
 const want=new Set(["pdfium72","pdfium144","pdfjs72","pdfjs144","mupdf72","mupdf144"]),complete=a=>a.length===6&&new Set(a).size===6&&a.every(x=>want.has(x));
 if(!complete([...want])||complete([...want].slice(1))||complete([...want].slice(0,5).concat("pdfium72")))throw Error("Capture-set gate");
 return {synthetic_only:true,not_native_PDF_evidence:true,independent_flat_oracle:true,all_four_ascii85_groups_decode_to_authored_samples:true,ordinary_no_embedded_EI_or_partial_group:true,disjoint_guards:oracle.regions.length,rows,missing_engine_rejected:true,duplicate_engine_rejected:true,ascii_structure:{objects:6,streams:3,inline_images:2,all_offsets_and_lengths_match:true},native_captures:0,product_runs:0,analyzer_builds:0};
}

// Node analytic replay only, not a PDF parser or renderer.
import fs from "node:fs";
const P=new URL(".",import.meta.url);
const r=check(JSON.parse(fs.readFileSync(new URL("model-proof.json",P),"utf8")),JSON.parse(fs.readFileSync(new URL("oracle.json",P),"utf8")),fs.readFileSync(new URL("original.pdf",P),"utf8"));
fs.writeFileSync(new URL("analytic-node-check.json",P),JSON.stringify({...r,execution_environment:"Node analytic replay; no native PDF evidence"},null,2)+"\n");
console.log(JSON.stringify({synthetic_only:true,guards:r.disjoint_guards,rows:r.rows}));
