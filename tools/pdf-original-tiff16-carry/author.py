# SPDX-License-Identifier: MIT
"""Original complete Gray16 TIFF2 component carry and independent endpoint geometry."""
from author_support import *
import zlib,sys
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3
rows=[[0,65535,0,65535,65535,0,0,65535],[65535,0,65535,0,0,65535,65535,0],[0,0,65535,0,65535,0,65535,65535]]
words=[v for row in rows for v in row];raw=b''.join(v.to_bytes(2,'big') for v in words)
diffs=[(v-(row[i-1] if i else 0))%65536 for row in rows for i,v in enumerate(row)];residual=b''.join(v.to_bytes(2,'big') for v in diffs)
# Independent word decoder with ordinary zero-valued outside-row predictor.
restored=[]
for r in range(3):
 previous=0
 for col in range(8):
  k=2*(r*8+col);previous=(previous+int.from_bytes(residual[k:k+2],'big'))%65536;restored.append(previous)
assert restored==words
# Output model for the wrong bytewise two-byte-stride sum; no wrong input PDF is made.
bytewise=bytearray()
for r in range(3):
 row=bytearray(residual[r*16:(r+1)*16])
 for i in range(2,16):row[i]=(row[i]+row[i-2])%256
 bytewise.extend(row)
wrong_words=[int.from_bytes(bytewise[k:k+2],'big') for k in range(0,48,2)]
compressed=zlib.compress(residual,9);plain_compressed=zlib.compress(raw,9)
assert zlib.decompress(compressed)==residual and zlib.decompress(plain_compressed)==raw and len(raw)==len(residual)==48
for n,b in [('raw-gray16.bin',raw),('tiff2-residual16.bin',residual),('flate-predicted.bin',compressed),('flate-predecoded.bin',plain_compressed)]: (P/n).write_bytes(b)
image='/Type /XObject /Subtype /Image /Width 8 /Height 3 /ColorSpace /DeviceGray /BitsPerComponent 16 /Decode [0 1] /Interpolate false'
ops=[];regions=[];all_model=[]
for name,dx,obj in [('subject',16,'Predicted'),('raw16-control',144,'Raw'),('Flate16-control',272,'Flate'),('flat-control',400,None)]:
 if obj:ops.append(f'q 64 0 0 24 {dx} 40 cm /{obj} Do Q')
 for r,row in enumerate(rows):
  for col,v in enumerate(row):
   x=dx+8*col;y=40+(2-r)*8;rgb=white if v else black
   if obj is None:ops.append(f'{1 if v else 0} g {x} {y} 8 8 re f')
   all_model.append(dict(rect=[x,y,8,8],rgb=rgb));regions.append(dict(id=f'{name}/r{r}c{col}',rect=[x+2,y+2,4,4],rgb=rgb))
 for n,rect in [('above',[dx,72,64,4]),('below',[dx,32,64,4]),('left',[dx-8,42,4,20]),('right',[dx+68,42,4,20])]:regions.append(dict(id=name+'/'+n,rect=rect,rgb=white))
ops.append('0 g 496 96 8 8 re f');all_model.append(dict(rect=[496,96,8,8],rgb=black))
for n,rect,rgb in [('orientation',[498,98,4,4],black),('upper-paper',[8,88,472,6],white),('lower-paper',[8,12,472,6],white),('left-paper',[2,24,4,48],white)]:regions.append(dict(id='page/'+n,rect=rect,rgb=rgb))
def subject(values):return [dict(rect=[16+i%8*8,40+(2-i//8)*8,8,8],rgb=[v>>8]*3) for i,v in enumerate(values)]
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /Resources << /XObject << /Predicted 5 0 R /Raw 6 0 R /Flate 7 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(ops)+'\n'),stream(compressed,image+' /Filter /FlateDecode /DecodeParms << /Predictor 2 /Colors 1 /BitsPerComponent 16 /Columns 8 >>'),stream(raw,image),stream(plain_compressed,image+' /Filter /FlateDecode')]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='7.4.4.4: TIFF2 prediction adds complete16-bit components, including cross-byte carry.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),{'literal-correct':subject(words),'bytewise-instead-of-wordwise':subject(wrong_words),'ignore-prediction':subject(diffs),'omit-subject-image':[]})
strong=[i for i,(a,b) in enumerate(zip(words,wrong_words)) if a==0 and b>=65280];assert strong
carry_sites=[i for r,row in enumerate(rows) for col,v in enumerate(row) if col and row[col-1]==65535 and v==0 for i in [r*8+col]];assert carry_sites and all(diffs[i]==1 for i in carry_sites)
dump(C['proof'],dict(license='MIT',clauses=['7.4.4.3 Table8','7.4.4.4 TIFF full-component versus PNG byte prediction','8.9.3'],image=dict(width=8,height=3,Colors=1,BitsPerComponent=16),parameters=dict(Predictor=2,Colors=1,BitsPerComponent=16,Columns=8),literal_rows=rows,big_endian_words=words,residual_words=diffs,raw_sha256=H(raw),residual_sha256=H(residual),compressed_sha256=H(compressed),predecoded_compressed_sha256=H(plain_compressed),decoded_bytes=48,independent_word_decode_matches=True,carry_example=dict(previous=65535,residual=1,correct_next=0,bytewise_wrong_next=65280),carry_sample_indexes=carry_sites,wrong_bytewise_words=wrong_words,strong_wrong_black_to_nearwhite_indexes=strong,strong_wrong_visits72=len(strong)*16,strong_wrong_visits144=len(strong)*64,wrong_model_conversion='Word>>8 used only as a concrete bad-output model. At strong sites FF00 versus0000 differs by at least254 levels under either truncation or nearest8-bit conversion; no one-level rounding is needed to discriminate it.',controls=['raw Gray16','Flate predecoded Gray16, no predictor','independent flat endpoint cells'],minimum_probe_margin_points=2,encoder_runtime=dict(python=sys.version,zlib_compile=zlib.ZLIB_VERSION,zlib_runtime=zlib.ZLIB_RUNTIME_VERSION,level=9),scope='One Gray16 TIFF2-to-image raster integration assertion. Existing byte API TIFF16, raw16 layout, generic row reset and filter-array alignment receive no extra credit.'))
