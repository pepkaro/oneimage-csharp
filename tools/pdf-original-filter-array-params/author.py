# SPDX-License-Identifier: MIT
"""Original valid filter-array parameter alignment, complete TIFF2 rows and flat controls."""
from author_support import *
import zlib
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3
# Authored literal endpoint rows, top first. No external samples or image data.
rows=[[0,255,255,0,0,255,255,255],[255,255,0,0,255,255,0,0],[0,0,255,255,255,0,255,255],[255,0,0,255,255,255,0,255]]
raw=bytes(v for r in rows for v in r);residual=bytes((v-(r[i-1] if i else 0))%256 for r in rows for i,v in enumerate(r))
# An independent bounded row decoder validates encoding and row reset.
restored=[]
for start in range(0,len(residual),8):
 acc=0
 for v in residual[start:start+8]:acc=(acc+v)%256;restored.append(acc)
assert bytes(restored)==raw
compressed=zlib.compress(residual,9);hexdata=compressed.hex().upper().encode()+b'>'
assert bytes.fromhex(hexdata[:-1].decode())==compressed and zlib.decompress(compressed)==residual
for name,b in [('raw-samples.bin',raw),('tiff2-residuals.bin',residual),('flate-data.bin',compressed),('asciihex-data.txt',hexdata)]: (P/name).write_bytes(b)
params='<< /Predictor 2 /Colors 1 /BitsPerComponent 8 /Columns 8 >>';image='/Type /XObject /Subtype /Image /Width 8 /Height 4 /ColorSpace /DeviceGray /BitsPerComponent 8 /Decode [0 1] /Interpolate false'
ops=[];regions=[];all_model=[]
for name,dx,obj,values in [('subject',16,'Chain',raw),('single-Flate-control',144,'Flate',raw),('raw-control',272,'Raw',raw),('flat-control',400,None,raw),('residual-negative',528,'Residual',residual)]:
 if obj:ops.append(f'q 64 0 0 32 {dx} 32 cm /{obj} Do Q')
 for r in range(4):
  for col in range(8):
   v=values[r*8+col];x=dx+col*8;y=32+(3-r)*8
   if obj is None:ops.append(f'{1 if v==255 else 0} g {x} {y} 8 8 re f')
   all_model.append(dict(rect=[x,y,8,8],rgb=[v]*3))
   # Residual value1 is valid but unscored: no one-level/channel rounding calibration.
   if name=='residual-negative' and v not in [0,255]:continue
   regions.append(dict(id=f'{name}/r{r}c{col}',rect=[x+2,y+2,4,4],rgb=[v]*3))
 for n,rect in [('above',[dx,72,64,4]),('below',[dx,24,64,4]),('left',[dx-8,34,4,28]),('right',[dx+68,34,4,28])]:regions.append(dict(id=name+'/'+n,rect=rect,rgb=white))
ops.append('0 g 624 96 8 8 re f');all_model.append(dict(rect=[624,96,8,8],rgb=black))
for n,rect,rgb in [('orientation',[626,98,4,4],black),('upper-paper',[8,88,600,8],white),('lower-paper',[8,8,600,8],white),('left-paper',[2,24,4,48],white)]:regions.append(dict(id='page/'+n,rect=rect,rgb=rgb))
def subject(values):return [dict(rect=[16+i%8*8,32+(3-i//8)*8,8,8],rgb=[v]*3) for i,v in enumerate(values)]
models={'literal-correct':subject(raw),'ignore-index1-parameter-dictionary':subject(residual),'omit-subject-image':[]}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /Resources << /XObject << /Chain 5 0 R /Flate 6 0 R /Raw 7 0 R /Residual 8 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(ops)+'\n'),stream(hexdata,image+' /Filter [/ASCIIHexDecode /FlateDecode] /DecodeParms [null '+params+']'),stream(compressed,image+' /Filter /FlateDecode /DecodeParms '+params),stream(raw,image),stream(residual,image)]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='7.3.8.2 Table5: a null DecodeParms slot preserves the second filter parameter index.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
strong=sum(abs(a-b)>=128 for a,b in zip(raw,residual))*16;assert strong>0
dump(C['proof'],dict(license='MIT',clauses=['7.3.8.2 Table5','7.4.1','7.4.2','7.4.4.3/7.4.4.4 TIFF2','8.9.3'],filter_array=['ASCIIHexDecode','FlateDecode'],DecodeParms=[None,dict(Predictor=2,Colors=1,BitsPerComponent=8,Columns=8)],literal_rows=rows,raw_sha256=H(raw),residual_sha256=H(residual),compressed_sha256=H(compressed),asciihex_sha256=H(hexdata),decoded_byte_count=len(raw),residual_byte_count=len(residual),hex_digits=len(hexdata)-1,asciihex_eod='>',independent_decode='ASCIIHex->zlib->per-row modulo256 horizontal sum equals all32 literal samples',ignored_parameter_samples=list(residual),ignored_parameter_strong_wrong_visits72=strong,ignored_parameter_strong_wrong_visits144=4*strong,controls=['same compressed bytes single Flate/predictor','predecoded raw samples','independent literal flat cells','valid raw residual image; value1 cells unscored'],minimum_probe_margin_points=2,scope='One serialized image filter-array/parallel-parameter integration assertion. Byte-level chaining/predictor semantics already have baseline tests and receive no extra credit. Even complete hex byte pairs; no odd-nibble or decoder-recovery route.'))
