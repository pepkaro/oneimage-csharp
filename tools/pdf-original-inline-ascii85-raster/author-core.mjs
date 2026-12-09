// SPDX-License-Identifier: MIT
export function build() {
 const id="inline-ascii85-raster",width=544,height=144;
 const samples=[0,255,0,255,255,0,255,0,0,0,255,255,255,255,0,0];
 const a85=data=>{let out="";for(let n=0;n<data.length;n+=4){let value=data[n]*16777216+data[n+1]*65536+data[n+2]*256+data[n+3],s="";for(let k=0;k<5;k++){s=String.fromCharCode(33+value%85)+s;value=Math.floor(value/85);}out+=s;}return out+"~>";};
 const encoded=a85(samples),hex=samples.map(n=>n.toString(16).padStart(2,"0")).join("")+">\n";
 if(samples.length!==16||encoded.length!==22||/\s|EI/.test(encoded))throw Error("Ordinary complete ASCII85 groups");
 const marker=x=>"0 g "+x+" 112 64 8 re f\n";
 const content=[
  "q 64 0 0 64 24 32 cm BI /W 4 /H 4 /BPC 8 /CS /G /F /A85 /I false ID\n"+encoded+"\nEI Q\n"+marker(24),
  "q 64 0 0 64 128 32 cm BI /Width 4 /Height 4 /BitsPerComponent 8 /ColorSpace /DeviceGray /Filter /ASCII85Decode /Interpolate false ID\n"+encoded+"\nEI Q\n"+marker(128),
  "q 64 0 0 64 232 32 cm /Enc Do Q\n"+marker(232),
  "q 64 0 0 64 336 32 cm /Raw Do Q\n"+marker(336)
 ].join("");
 // The flat control is an independently listed black-cell arrangement.
 const blackCells=[[0,80],[32,80],[16,64],[48,64],[0,48],[16,48],[32,32],[48,32]];
 let pageContent=content+"0 g\n"+blackCells.map(([x,y])=>(440+x)+" "+y+" 16 16 re f\n").join("")+marker(440)+"0 g 4 128 16 8 re f\n";
 const stream=(data,extra="")=>"<< "+extra+" /Length "+data.length+" >>\nstream\n"+data+"endstream";
 const image="/Type /XObject /Subtype /Image /Width 4 /Height 4 /BitsPerComponent 8 /ColorSpace /DeviceGray /Interpolate false";
 const objs=[
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 544 144] /CropBox [0 0 544 144] /Resources << /XObject << /Enc 5 0 R /Raw 6 0 R >> >> /Contents 4 0 R >>",
  stream(pageContent),stream(encoded+"\n",image+" /Filter /ASCII85Decode"),stream(hex,image+" /Filter /ASCIIHexDecode")
 ];
 let pdf="%PDF-1.7\n% Original MIT ordinary inline ASCII85 raster\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objs[i]+"\nendobj\n";}
 const startxref=pdf.length;pdf+="xref\n0 7\n0000000000 65535 f \n"+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const regions=[],reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 // Explicit semantic oracle: top-to-bottom rows black-white-black-white;
 // white-black-white-black; black-black-white-white; white-white-black-black.
 const literal=[[0,255,0,255],[255,0,255,0],[0,0,255,255],[255,255,0,0]];
 for(const [p,x]of [[0,24],[1,128],[2,232],[3,336],[4,440]]){
  for(let r=0;r<4;r++)for(let c=0;c<4;c++)reg("p"+p+"-r"+r+"c"+c,[x+c*16+4,32+(3-r)*16+4,8,8],literal[r][c]);
  reg("p"+p+"-left",[x-6,32,4,64],255);reg("p"+p+"-right",[x+66,32,4,64],255);
  reg("p"+p+"-below",[x,24,64,4],255);reg("p"+p+"-above",[x,100,64,4],255);
  reg("p"+p+"-following-paint",[x+4,114,56,4],0);
 }
 reg("orientation",[8,130,8,4],0);reg("bottom-white",[0,0,544,12],255);
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema_version:1,id,width,height,coordinates:"PDF bottom-left; half-open inset integer rectangles",dpis:[72,144],background:[255,255,255,255],regions,scope:"Ordinary ASCII85-filtered inline image through abbreviated and full dictionary names, plus following content painting. Existing decoder arithmetic, ASCII85 tails, generic inline and ASCIIHex assertions retain credit. No ambiguous terminator, recovery or upstream issue-reproduction claim."};
 const model={objects:6,streams:3,xref_offsets:offsets,startxref,page_stream_bytes:pageContent.length,sample_width:4,sample_height:4,bpc:8,color_space:"DeviceGray",samples_top_down:samples,literal_top_down:literal,ascii85:encoded,ascii85_encoded_bytes:encoded.length,decoded_bytes:16,complete_groups:4,partial_groups:0,zero_group_shortcuts:0,inline_count:2,inline_keys:[["W","H","BPC","CS","F","I"],["Width","Height","BitsPerComponent","ColorSpace","Filter","Interpolate"]],inline_filter_names:["A85","ASCII85Decode"],no_embedded_EI_token:true,inline_image_origins:[[24,32],[128,32]],xobject_origins:[[232,32],[336,32]],flat_origin:[440,32],flat_black_cells:blackCells,marker_rectangles:[24,128,232,336,440].map(x=>[x,112,64,8]),guards:regions.length,visits72:visits,visits144:visits*4,version:"1.7",status:"Frozen analytic preflight; no native rendering"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}
export function buildManifest(pdfHash,oracleHash){
 return {schema_version:1,batch:"ISO-INLINE-ASCII85-RASTER-01",status:"Frozen provisional preflight; zero native captures or product executions",cases:[{id:"inline-ascii85-raster",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:544,height:144,user_unit:1,license:"MIT",contract:"A valid16-sample DeviceGray inline image filtered with ASCII85 through abbreviated and full keys matches an ordinary XObject and independent flat cells. Following painting resumes normally.",scope:"Serialized ASCII85 inline-image raster integration only; no new decoder arithmetic, generic inline behavior, scanner ambiguity, complete upstream issue/row or suite parity credit."}]};
}
