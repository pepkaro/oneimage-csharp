# SPDX-License-Identifier: MIT
from pathlib import Path
from pypdf import PdfReader
from pypdf.generic import ContentStream,NullObject
import json,hashlib
p=Path(__file__).resolve().parent;m=json.loads((p/'model-proof.json').read_text());f=json.loads((p/'frozen-inputs.json').read_text())
for n,h in f['files'].items():
 b=(p/n).read_bytes();assert len(b)==h['bytes'] and hashlib.sha256(b).hexdigest()==h['sha256'],n
b=(p/'original.pdf').read_bytes();assert b.startswith(b'%PDF-1.7\n') and all(x<128 for x in b) and max(map(len,b.splitlines()))<=255
for i,o in enumerate(m['xref_offsets'],1):assert b[o:].startswith(f'{i} 0 obj\n'.encode())
assert b[m['startxref']:].startswith(b'xref\n')
r=PdfReader(p/'original.pdf',strict=True);assert len(r.pages)==1 and r.trailer['/Size']==8;pg=r.pages[0]
assert list(pg.mediabox)==list(pg.cropbox)==[0,0,640,160] and '/Annots' not in pg and set(pg['/Resources'])=={'/XObject'}
obj=pg['/Resources']['/XObject'];assert set(obj)=={'/Aligned','/Continuous','/Raw'}
for name,encoded,align in [('/Aligned',m['aligned_hex'],True),('/Continuous',m['continuous_hex'],False),('/Raw',m['raw_white1_hex'],None)]:
 d=obj[name];assert d['/Type']=='/XObject' and d['/Subtype']=='/Image' and d['/Width']==16 and d['/Height']==4 and d['/BitsPerComponent']==1 and d['/ColorSpace']=='/DeviceGray' and d['/Interpolate'].value is False
 assert d._data==(encoded+'>\n').encode() and '/Decode' not in d and '/Mask' not in d and '/SMask' not in d
 if align is None:assert d['/Filter']=='/ASCIIHexDecode' and '/DecodeParms' not in d
 else:
  assert list(d['/Filter'])==['/ASCIIHexDecode','/CCITTFaxDecode'];parms=d['/DecodeParms'];assert isinstance(parms[0],NullObject);a=parms[1]
  assert set(a)=={'/K','/EndOfLine','/EncodedByteAlign','/Columns','/Rows','/EndOfBlock','/BlackIs1'}
  assert a['/K']==0 and a['/Columns']==16 and a['/Rows']==4 and a['/EncodedByteAlign'].value is align and all(a[k].value is False for k in ['/EndOfLine','/EndOfBlock','/BlackIs1'])
ops=ContentStream(pg.get_contents(),r).operations
assert [list(a) for a,op in ops if op==b'cm']==[[96,0,0,96,x,32] for x in [24,184,344]]
assert [str(a[0]) for a,op in ops if op==b'Do']==['/Aligned','/Continuous','/Raw']
assert [list(a) for a,op in ops if op==b're']==m['flat_rectangles']+[[4,144,16,8]]
assert set(op for a,op in ops)=={b'q',b'cm',b'Do',b'Q',b'g',b're',b'f'}
print(json.dumps(dict(strict_native_reader=True,ASCII_PDF17=True,objects=7,streams=4,image_samples=64,complete_ordinary_Group3=True,matching_filter_parameters=True,no_EOL_RTC_or_damaged_rows=True,all_frozen_input_hashes_verified=True,scope='Structure and parameter binding only; native image rendering scored separately')))
