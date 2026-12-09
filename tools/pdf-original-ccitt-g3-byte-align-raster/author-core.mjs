// SPDX-License-Identifier: MIT
export function build() {
 const id="ISO-CCITT-G3-BYTE-ALIGN-RASTER-01",width=640,height=160;
 const white={4:"1011",8:"10011",12:"001000"},black={4:"011",8:"000101"};
 const runs=[[4,4,4,4],[8,8],[12,4],[4,8,4]];
 const rowBits=runs.map(r=>r.map((n,i)=>(i%2?black:white)[n]).join(""));
 const rowPadding=rowBits.map(s=>(8-s.length%8)%8);
 const toBytes=bits=>{if(bits.length%8)throw Error("Incomplete byte");return Array.from({length:bits.length/8},(_,i)=>parseInt(bits.slice(i*8,i*8+8),2));};
 const aligned=toBytes(rowBits.map((s,i)=>s+"0".repeat(rowPadding[i])).join(""));
 const continuous=toBytes(rowBits.join(""));
 const raw=[240,240,255,0,255,240,240,15]; // Independent literal white=1 top-down rows.
 const hex=a=>a.map(x=>x.toString(16).padStart(2,"0")).join("");
 if(hex(aligned)!=="b76c98a02180b16c"||hex(continuous)!=="b76e6290ec5b")throw Error("Literal bit-pack binding");
 const stream=(data,entries="")=>"<< "+entries+" /Length "+data.length+" >>\nstream\n"+data+"endstream";
 const common="/Type /XObject /Subtype /Image /Width 16 /Height 4\n/BitsPerComponent 1 /ColorSpace /DeviceGray /Interpolate false";
 const parms=align=>common+"\n/Filter [/ASCIIHexDecode /CCITTFaxDecode]\n/DecodeParms [null << /K 0 /EndOfLine false /EncodedByteAlign "+align+" /Columns 16 /Rows 4 /EndOfBlock false /BlackIs1 false >>]";
 const flat=[[528,104,24,24],[576,104,24,24],[552,80,48,24],[576,56,24,24],[528,32,48,24]];
 const page="q 96 0 0 96 24 32 cm /Aligned Do Q\nq 96 0 0 96 184 32 cm /Continuous Do Q\nq 96 0 0 96 344 32 cm /Raw Do Q\n0 g "+flat.map(r=>r.join(" ")+" re f").join(" ")+"\n0 g 4 144 16 8 re f\n";
 const objects=[
 "<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
 "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 160]\n/CropBox [0 0 640 160] /Resources << /XObject << /Aligned 5 0 R /Continuous 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>",
 stream(page),stream(hex(aligned)+">\n",parms(true)),stream(hex(continuous)+">\n",parms(false)),stream(hex(raw)+">\n",common+"\n/Filter /ASCIIHexDecode")];
 let pdf="%PDF-1.7\n% Original MIT CCITT Group3 byte alignment\n";const offsets=[];objects.forEach((o,i)=>{offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+o+"\nendobj\n";});const startxref=pdf.length;
 pdf+="xref\n0 8\n0000000000 65535 f \n"+offsets.map(o=>String(o).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n"+startxref+"\n%%EOF\n";
 const literal=[[255,0,255,0],[255,255,0,0],[255,255,255,0],[255,0,0,255]],bases=[24,184,344,504],regions=[];
 const reg=(name,rect,c)=>regions.push({name,rect,rgb:[c,c,c]});
 for(let p=0;p<4;p++){
  for(let r=0;r<4;r++)for(let c=0;c<4;c++)reg("p"+p+"-r"+r+"c"+c,[bases[p]+c*24+2,32+(3-r)*24+2,20,20],literal[r][c]);
  reg("p"+p+"-below",[bases[p],24,96,4],255);reg("p"+p+"-above",[bases[p],132,96,4],255);
  reg("p"+p+"-left",[bases[p]-8,24,4,112],255);reg("p"+p+"-right",[bases[p]+100,24,4,112],255);
 }
 reg("orientation",[8,146,8,4],0);reg("bottom-white",[0,0,640,12],255);
 const visits=regions.reduce((s,g)=>s+g.rect[2]*g.rect[3],0);
 const oracle={schema_version:1,id,width,height,dpis:[72,144],background:[255,255,255,255],coordinates:"PDF bottom-left; half-open integer inset rectangles",regions,scope:"Byte-aligned Group3 rows without EOL markers paint the literal bitmap through the PDF Image XObject path. Continuous-bit CCITT, direct authored samples and flat geometry controls. Existing raw decoder, polarity, filter-array and counted-termination assertions retain credit; boundaries unscored."};
 const model={objects:7,streams:4,xref_offsets:offsets,startxref,page_stream_bytes:page.length,width_samples:16,height_samples:4,runs_top_down:runs,white_codes:white,black_codes:black,row_bits:rowBits,row_bit_lengths:rowBits.map(s=>s.length),zero_padding_per_row:rowPadding,aligned_hex:hex(aligned),aligned_bytes:aligned.length,continuous_hex:hex(continuous),continuous_bytes:continuous.length,raw_white1_hex:hex(raw),raw_white1_bytes:raw.length,raw_bits_top_down:["1111000011110000","1111111100000000","1111111111110000","1111000000001111"],literal_4pixel_cells_top_down:literal,parameters:{K:0,EndOfLine:false,EncodedByteAlign:true,Columns:16,Rows:4,EndOfBlock:false,BlackIs1:false},control_parameters_difference:{EncodedByteAlign:false},contains_EOL_or_RTC:false,all_rows_complete:true,flat_rectangles:flat,all_ASCII:true,guards:regions.length,visits72:visits,visits144:visits*4,status:"Frozen analytic original only; no native PDF parse, reference or product execution"};
 return {"original.pdf":pdf,"oracle.json":JSON.stringify(oracle,null,2)+"\n","model-proof.json":JSON.stringify(model,null,2)+"\n"};
}
export function buildManifest(pdfHash,oracleHash) {
 return {schema_version:1,batch:"ISO-CCITT-G3-BYTE-ALIGN-RASTER-01",status:"Frozen provisional preflight; zero native or product execution",cases:[{id:"ccitt-g3-byte-align-raster",file:"original.pdf",sha256:pdfHash,oracle_sha256:oracleHash,page:0,page_count:1,dpis:[72,144],width:640,height:160,user_unit:1,license:"MIT",contract:"Ordinary valid K0 Group3 1D rows without EOL, padded with zero bits so each begins on a byte boundary, must match independent continuous-bit, raw-sample and flat controls.",scope:"Serialized CCITT byte-alignment raster integration only. No new raw decoder arithmetic, EndOfBlock, polarity, filter-array alignment or full upstream visual-row credit."}]};
}
