// SPDX-License-Identifier: MIT
export function build() {
 const id="tensor-flag2-shared-edge",width=560,height=136;
 const order=[[0,0],[0,1],[0,2],[0,3],[1,3],[2,3],[3,3],[3,2],[3,1],[3,0],[2,0],[1,0],[1,1],[1,2],[2,2],[2,1]];
 const old=order.map(([i,j])=>[24+20*i,24+24*j]);
 const explicit=order.map(([i,j])=>[84+20*i,96-24*j]);
 const supplied=explicit.slice(4),implicit=[old[6],old[7],old[8],old[9]];
 if(JSON.stringify(explicit.slice(0,4))!==JSON.stringify(implicit))throw Error("Shared edge");
 const patch=(flag,pts,colors)=>[flag,...pts.flat(),...colors];
 const subject=[...patch(0,old,[0,0,0,0]),...patch(2,supplied,[0,0])];
 const direct=[...patch(0,old,[0,0,0,0]),...patch(0,explicit,[0,0,0,0])];
 if(subject.length!==64||direct.length!==74||[...subject,...direct].some(x=>!Number.isInteger(x)||x<0||x>255))throw Error("Bounded byte records");
 const hex=a=>a.map(x=>x.toString(16).padStart(2,"0")).join("")+">\n";
 const content=[
  "q 1 0 0 1 16 0 cm /S sh Q",
  "q 1 0 0 1 200 0 cm /C sh Q",
  "0 g 408 24 120 72 re f",
  "0 g 16 120 24 8 re f"
 ].join("\n")+"\n";
 const stream=(data,extra="")=>"<< "+extra+" /Length "+data.length+" >>\nstream\n"+data+"endstream";
 const dict="/ShadingType 7 /ColorSpace /DeviceGray /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 255 0 255 0 1] /Filter /ASCIIHexDecode";
 const objs=[
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 560 136] /CropBox [0 0 560 136] /Resources << /Shading << /S 5 0 R /C 6 0 R >> >> /Contents 4 0 R >>",
  stream(content),stream(hex(subject),dict),stream(hex(direct),dict)
 ];
 let pdf="%PDF-1.7\n% Original MIT tensor geometry\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objs[i]+"\nendobj\n";}
 const startxref=pdf.length;
 pdf+="xref\n0 7\n0000000000 65535 f \n"+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const regions=[],reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 for(const [panel,base]of [[0,16],[1,200],[2,384]]){
  reg("p"+panel+"-old-patch",[base+28,28,52,64],0);
  reg("p"+panel+"-continued-patch",[base+88,28,52,64],0);
  reg("p"+panel+"-above",[base+24,100,120,4],255);
  reg("p"+panel+"-below",[base+24,16,120,4],255);
  reg("p"+panel+"-left",[base+16,24,4,72],255);
  reg("p"+panel+"-right",[base+148,24,4,72],255);
 }
 reg("orientation",[20,122,16,4],0);reg("bottom-white",[0,0,560,12],255);
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema_version:1,id,width,height,coordinates:"PDF bottom-left; half-open inset integer rectangles",dpis:[72,144],background:[255,255,255,255],regions,scope:"Type7 flag2 reuses previous p33,p32,p31,p30 as the new p00,p01,p02,p03, followed by12 supplied points and2 colors. Constant-black rectangular geometry only. Explicit flag0 and independent flat controls; no gradient/function/all-flags credit."};
 const model={objects:6,streams:3,xref_offsets:offsets,startxref,page_stream_bytes:content.length,decoded_subject_bytes:subject.length,decoded_control_bytes:direct.length,subject_flags:[0,2],control_flags:[0,0],stream_order:order,first_patch_points:old,continued_supplied_points:supplied,continued_implicit_points:implicit,explicit_second_patch_points:explicit,first_surface_formula:["24+60u","24+72v"],second_surface_formula:["84+60u","96-72v"],jacobian_determinants:[4320,-4320],flat_panel_rectangle:[408,24,120,72],guards:regions.length,visits72:visits,visits144:visits*4,unscored_shared_seam_x:84,components:"DeviceGray0 at every corner; Function absent",subject_hex:hex(subject).trim(),control_hex:hex(direct).trim(),status:"Analytic geometry only; no native rendering"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}
export function buildManifest(pdfHash,oracleHash) {
 return {schema_version:1,batch:"ISO-TENSOR-FLAG2-SHARED-EDGE-01",status:"Frozen preflight; zero native captures or product executions",cases:[{id:"tensor-flag2-shared-edge",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:560,height:136,user_unit:1,license:"MIT",contract:"A complete initial tensor patch followed by legal flag2 reuses its right boundary in prescribed order. Constant-black second patch matches a fully explicit flag0 control and flat rectangle.",scope:"Type7 flag2 geometry and continuation record consumption only. Existing flag1 and interior-point semantics retain credit; no new generic tessellation, color/function, all-flags or full upstream visual-row credit."}]};
}
