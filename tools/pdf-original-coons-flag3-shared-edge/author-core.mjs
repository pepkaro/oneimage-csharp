// SPDX-License-Identifier: MIT
export function build() {
 const id="coons-flag3-shared-edge",width=416,height=160;
 const old=[[24,72],[24,88],[24,104],[24,120],[48,120],[72,120],[96,120],[96,104],[96,88],[96,72],[72,72],[48,72]];
 const supplied=[[24,56],[24,40],[24,24],[48,24],[72,24],[96,24],[96,40],[96,56]];
 const implicit=[old[9],old[10],old[11],old[0]];
 const explicit=[[96,72],[72,72],[48,72],[24,72],...supplied];
 const patch=(flag,pts,colors)=>[flag,...pts.flat(),...colors];
 const subject=[...patch(0,old,[0,0,0,0]),...patch(3,supplied,[0,0])];
 const direct=[...patch(0,old,[0,0,0,0]),...patch(0,explicit,[0,0,0,0])];
 if(subject.length!==48||direct.length!==58||subject.some(x=>!Number.isInteger(x)||x<0||x>255))throw Error("Bounded byte records");
 const hex=a=>a.map(x=>x.toString(16).padStart(2,"0")).join("")+">\n";
 const content=[
  "q 1 0 0 1 16 0 cm /S sh Q",
  "q 1 0 0 1 152 0 cm /C sh Q",
  "0 g 312 24 72 96 re f",
  "0 g 16 144 24 8 re f"
 ].join("\n")+"\n";
 const stream=(data,extra="")=>"<< "+extra+" /Length "+data.length+" >>\nstream\n"+data+"endstream";
 const dict="/ShadingType 6 /ColorSpace /DeviceGray /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 255 0 255 0 1] /Filter /ASCIIHexDecode";
 const objs=[
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 416 160] /CropBox [0 0 416 160] /Resources << /Shading << /S 5 0 R /C 6 0 R >> >> /Contents 4 0 R >>",
  stream(content),stream(hex(subject),dict),stream(hex(direct),dict)
 ];
 let pdf="%PDF-1.7\n% Original MIT Coons geometry\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objs[i]+"\nendobj\n";}
 const startxref=pdf.length;
 pdf+="xref\n0 7\n0000000000 65535 f \n"+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const regions=[],reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 for(const [panel,base]of [[0,16],[1,152],[2,288]]){
  reg("p"+panel+"-old-patch",[base+28,76,64,40],0);
  reg("p"+panel+"-continued-patch",[base+28,28,64,40],0);
  reg("p"+panel+"-above",[base+24,124,72,4],255);
  reg("p"+panel+"-below",[base+24,16,72,4],255);
  reg("p"+panel+"-left",[base+16,24,4,96],255);
  reg("p"+panel+"-right",[base+100,24,4,96],255);
 }
 reg("orientation",[20,146,16,4],0);reg("bottom-white",[0,0,416,12],255);
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema_version:1,id,width,height,coordinates:"PDF bottom-left; half-open inset integer rectangles",dpis:[72,144],background:[255,255,255,255],regions,scope:"Flag3 reuses previous points10,11,12,1 as the new first boundary, followed by8 supplied points and2 colors. Constant-black rectangular geometry only. Explicit flag0 and independent flat controls; no gradient/function/all-flags credit."};
 const model={objects:6,streams:3,xref_offsets:offsets,startxref,page_stream_bytes:content.length,decoded_subject_bytes:subject.length,decoded_control_bytes:direct.length,subject_flags:[0,3],control_flags:[0,0],first_patch_points:old,continued_supplied_points:supplied,continued_implicit_points:implicit,explicit_second_patch_points:explicit,first_surface_formula:["24+72u","72+48v"],second_surface_formula:["96-72v","72-48u"],jacobian_determinants:[3456,-3456],flat_panel_rectangle:[312,24,72,96],guards:regions.length,visits72:visits,visits144:visits*4,unscored_shared_seam_y:72,components:"DeviceGray0 at every corner; Function absent",subject_hex:hex(subject).trim(),control_hex:hex(direct).trim(),status:"Analytic geometry only; no native rendering"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}
export function buildManifest(pdfHash,oracleHash) {
 return {schema_version:1,batch:"ISO-COONS-FLAG3-SHARED-EDGE-01",status:"Frozen preflight; zero native captures or product executions",cases:[{id:"coons-flag3-shared-edge",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:416,height:160,user_unit:1,license:"MIT",contract:"A complete initial Coons patch followed by legal flag3 reuses its bottom boundary in prescribed order. Constant-black second patch matches a fully explicit flag0 control and flat rectangle.",scope:"Flag3 geometry only. Existing flag1, parser tessellation, color interpolation and function assertions retain credit; narrow upstream source association only, no full visual-row credit."}]};
}
