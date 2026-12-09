// SPDX-License-Identifier: MIT
export function build(){
 const id="text-rise-rotated-matrix",width=512,height=128;
 const subject="0 g BT /F 40 Tf 0 Tc 0 Tw 100 Tz 0 Tr 12 Ts 0 1 -1 0 88 24 Tm (AA) Tj 0 Ts (A) Tj ET\n";
 const explicit="0 g BT /F 40 Tf 0 Tc 0 Tw 100 Tz 0 Tr 0 Ts 0 1 -1 0 204 24 Tm (A) Tj 0 1 -1 0 204 48 Tm (A) Tj 0 1 -1 0 216 72 Tm (A) Tj ET\n";
 const zero="0 g BT /F 40 Tf 0 Tc 0 Tw 100 Tz 0 Tr 0 Ts 0 1 -1 0 344 24 Tm (AAA) Tj ET\n";
 const flat="0 g 452 24 8 16 re f 452 48 8 16 re f 464 72 8 16 re f\n0 g 8 112 16 8 re f\n";
 const page=subject+explicit+zero+flat,glyph="600 0 0 0 400 200 d1\n0 0 400 200 re f\n";
 const stream=data=>"<< /Length "+data.length+" >>\nstream\n"+data+"endstream";
 const objs=[
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 128]\n/CropBox [0 0 512 128] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>",
  stream(page),
  "<< /Type /Font /Subtype /Type3\n/FontBBox [0 0 400 200] /FontMatrix [.001 0 0 .001 0 0]\n/CharProcs << /A 6 0 R >>\n/Encoding << /Type /Encoding /Differences [65 /A] >>\n/FirstChar 65 /LastChar 65 /Widths [600] /Resources << >> >>",
  stream(glyph)
 ];
 let pdf="%PDF-1.7\n% Original MIT rotated text rise\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objs[i]+"\nendobj\n";}
 const startxref=pdf.length;pdf+="xref\n0 7\n0000000000 65535 f \n"+offsets.map(x=>String(x).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const regions=[],reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 const bases=[0,128,256,384],columns=[56,68,80,92],ys=[24,48,72];
 for(let p=0;p<4;p++){
  for(let r=0;r<3;r++)for(let c=0;c<4;c++){
   const expected=p===2?80:r<2?68:80;
   reg("p"+p+"-r"+r+"c"+c,[bases[p]+columns[c]+2,ys[r]+2,4,12],columns[c]===expected?0:255);
  }
  reg("p"+p+"-below",[bases[p]+48,16,56,4],255);reg("p"+p+"-above",[bases[p]+48,96,56,4],255);
  reg("p"+p+"-left",[bases[p]+40,16,4,84],255);reg("p"+p+"-right",[bases[p]+108,16,4,84],255);
 }
 reg("orientation",[12,114,8,4],0);reg("bottom-white",[0,0,512,12],255);
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema_version:1,id,width,height,coordinates:"PDF bottom-left; half-open inset integer rectangles",dpis:[72,144],background:[255,255,255,255],regions,scope:"Ts is an unscaled text-space painting offset mapped through a quarter-turned horizontal text matrix. Explicit-position and flat controls; zero-rise and advance/reset are supporting controls with no new credit. Boundaries unscored."};
 const model={objects:6,streams:2,xref_offsets:offsets,startxref,page_stream_bytes:page.length,glyph_stream_bytes:glyph.length,font_type:"Type3",encoding_code:65,glyph_name:"A",glyph_width:600,font_matrix:[.001,0,0,.001,0,0],glyph_bbox:[0,0,400,200],font_bbox:[0,0,400,200],glyph_path_rectangle:[0,0,400,200],font_size:40,character_spacing:0,word_spacing:0,horizontal_scale:100,horizontal_advance:24,text_rise:[12,12,0],subject_text_matrix:[0,1,-1,0,88,24],subject_text_space_origins:[[0,0],[24,0],[48,0]],subject_page_baseline_origins:[[88,24],[88,48],[88,72]],subject_page_ink_rectangles:[[68,24,8,16],[68,48,8,16],[80,72,8,16]],explicit_zero_rise_anchors:[[204,24],[204,48],[216,72]],zero_rise_ink_rectangles:[[336,24,8,16],[336,48,8,16],[336,72,8,16]],flat_rectangles:[[452,24,8,16],[452,48,8,16],[464,72,8,16]],page_point_formula:["x=88-(.04*glyphY+Ts)","y=24+textAdvance+.04*glyphX"],rotation_determinant:1,guards:regions.length,visits72:visits,visits144:visits*4,ascii_only:true,status:"Frozen analytic original; no native rendering"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}
export function buildManifest(pdfHash,oracleHash){
 return {schema_version:1,batch:"ISO-TEXT-RISE-ROTATED-MATRIX-01",status:"Frozen provisional preflight; zero native or product execution",cases:[{id:"text-rise-rotated-matrix",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:512,height:128,user_unit:1,license:"MIT",contract:"Horizontal Type3 text under a90degree Tm maps Ts12 to page-x minus12. Two raised glyphs share that offset; a subsequent Ts0 glyph uses its normal position. Explicit zero-rise anchors and independent rectangles fix expected ink.",scope:"Rotated mapping of the text-rise painting offset only. Existing unrotated/vertical rise, font metrics, reset and advance retain their credit; no full upstream-row or suite parity claim."}]};
}
