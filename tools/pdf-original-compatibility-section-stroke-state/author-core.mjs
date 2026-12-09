// SPDX-License-Identifier: MIT
export function build() {
 const id="compatibility-section-stroke-state",width=416,height=160,bases=[16,152,288],centers=[56,104];
 const content=[
  "q 1 0 0 1 16 0 cm 0 G 4 w 0 J 0 j 10 M [] 0 d",
  "BX 12 w 0 104 m 96 104 l S EX",
  "0 56 m 96 56 l S Q",
  "q 1 0 0 1 152 0 cm 0 G 12 w 0 J 0 j 10 M [] 0 d",
  "0 104 m 96 104 l S 0 56 m 96 56 l S Q",
  "0 g 288 98 96 12 re f 288 50 96 12 re f",
  "0 g 16 144 24 8 re f"
 ].join("\n")+"\n";
 const objs=[
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 416 160] /CropBox [0 0 416 160] /Resources << >> /Contents 4 0 R >>",
  "<< /Length "+content.length+" >>\nstream\n"+content+"endstream"
 ];
 let pdf="%PDF-1.7\n% Original MIT geometric fixture\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objs[i]+"\nendobj\n";}
 const startxref=pdf.length;
 pdf+="xref\n0 5\n0000000000 65535 f \n"+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const regions=[],reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 for(let panel=0;panel<3;panel++)for(const cy of centers){
  const b=bases[panel],prefix="p"+panel+"-y"+cy;
  reg(prefix+"-core",[b+2,cy-1,92,2],0);
  reg(prefix+"-lower-wing",[b+2,cy-5,92,2],0);
  reg(prefix+"-upper-wing",[b+2,cy+3,92,2],0);
  reg(prefix+"-below",[b+2,cy-10,92,2],255);
  reg(prefix+"-above",[b+2,cy+8,92,2],255);
  reg(prefix+"-left",[b-4,cy-4,2,8],255);
  reg(prefix+"-right",[b+98,cy-4,2,8],255);
 }
 reg("orientation",[20,146,16,4],0);reg("bottom-white",[0,0,416,16],255);
 const visits=regions.reduce((s,r)=>s+r.rect[2]*r.rect[3],0);
 const oracle={schema_version:1,id,width,height,coordinates:"PDF bottom-left; half-open inset integer rectangles",dpis:[72,144],background:[255,255,255,255],regions,scope:"Known operators inside a balanced compatibility section paint normally; its line-width change persists after EX. A direct stroke panel and independent filled rectangles supply controls. No unknown-operator or diagnostic credit."};
 const model={objects:4,streams:1,xref_offsets:offsets,startxref,stream_length:content.length,panel_bases:bases,line_centers:centers,subject_initial_width:4,subject_width_inside_and_after:12,flat_rectangles:[[288,50,96,12],[288,98,96,12]],guards:regions.length,visits72:visits,visits144:visits*4,forbidden_models:["ignore-entire-compatibility-section","save-and-restore-at-BX-EX"],status:"Analytic geometry only; no reference or product render"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}

export function buildManifest(pdfHash,oracleHash) {
 return {schema_version:1,batch:"ISO-COMPATIBILITY-STROKE-STATE-01",status:"Frozen preflight; zero native captures or product executions",cases:[{id:"compatibility-section-stroke-state",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:416,height:160,user_unit:1,license:"MIT",contract:"Known operators inside BX/EX execute normally; a legal line-width change persists after EX. Direct strokes and independently filled rectangles supply controls.",scope:"Compatibility-boundary raster integration only; no unknown-operator diagnostic, generic stroke, marked-content, upstream visual or suite credit."}]};
}
