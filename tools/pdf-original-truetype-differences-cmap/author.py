# SPDX-License-Identifier: MIT
"""Original bounded conforming PDF with independently specified flat guards."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255]
def inside(x,y,r):
 a,b,w,h=r
 return a<=x<a+w and b<=y<b+h
def stream(meta,b):
 if isinstance(b,str):b=b.encode()
 return ('<< '+meta+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def build(objects):
 pdf=b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n';offsets=[]
 for i,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 start=len(pdf);size=len(objects)+1
 pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
 return pdf,offsets,start





ID='pending'
from io import BytesIO
import struct,fontTools
assert fontTools.__version__=='4.61.1'
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
def make_font(zero):
 name='OwnedZeroAdvance' if zero else 'OwnedPositiveAdvance';aw=0 if zero else 600
 fb=FontBuilder(1000,isTTF=True);order=['.notdef','A','B'];fb.setupGlyphOrder(order);glyphs={}
 specs=[('.notdef',0,0,0),('A',200,200,400),('B',300,0,200)]
 for g,w,lo,hi in specs:
  pen=TTGlyphPen(None)
  if w:pen.moveTo((0,lo));pen.lineTo((0,hi));pen.lineTo((w,hi));pen.lineTo((w,lo));pen.closePath()
  glyphs[g]=pen.glyph()
 fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({'.notdef':(500,0),'A':(aw,0),'B':(700,0)});fb.setupHorizontalHeader(ascent=800,descent=0);fb.setupCharacterMap({65:'A',66:'B'})
 fb.setupNameTable(dict(familyName=name,styleName='Regular',uniqueFontIdentifier=name+'1.0',fullName=name,psName=name,version='Version 1.0',copyright='Original MIT geometric font 2026',licenseDescription='MIT License'))
 fb.setupOS2(sTypoAscender=800,sTypoDescender=0,sTypoLineGap=0,usWinAscent=800,usWinDescent=0,fsType=0,sCapHeight=400);fb.setupPost();fb.setupMaxp()
 fb.font['head'].created=2082844800;fb.font['head'].modified=2082844800;fb.font['head'].flags|=2;fb.font.recalcTimestamp=False
 buf=BytesIO();fb.font.save(buf);b=buf.getvalue();f=TTFont(BytesIO(b),checkChecksums=2)
 for tag in f.keys():
  if tag!='GlyphOrder':f[tag]
 assert f.sfntVersion=='\x00\x01\x00\x00' and f['head'].unitsPerEm==1000 and f['OS/2'].fsType==0
 assert f.getBestCmap()=={65:'A',66:'B'} and f['hmtx']['A']==(aw,0) and f['hmtx']['B']==(700,0)
 assert not any(tag in f for tag in ['kern','GSUB','GPOS','GDEF','CFF ','CFF2'])
 assert f['glyf']['.notdef'].numberOfContours==0 and f.getGlyphID('A')==1 and f.getGlyphID('B')==2
 for g,w,lo,hi in specs[1:]:
  assert f['glyf'][g].numberOfContours==1 and list(f['glyf'][g].coordinates)==[(0,lo),(0,hi),(w,hi),(w,lo)]
 padded=b+b'\0'*((-len(b))%4);assert sum(struct.unpack('>'+str(len(padded)//4)+'I',padded))&0xffffffff==0xB1B0AFBA
 return b,name

ID='ISO-TRUETYPE-DIFFERENCES-CMAP-01';SLUG='truetype-differences-cmap';TEST='TrueTypeDifferencesCmapTests.cs';W,HT=824,112
pf,pn=make_font(False);assert H(pf)=='836e4f47066597dea6f61027f8806cfdfaece492313134a0ce53eb192f8ab0b2'
q=P/'original-positive.ttf'
if q.exists():assert q.read_bytes()==pf
else:q.write_bytes(pf)
def shapes(panel,mode='correct'):
 isA=panel==4 or (panel==0 and mode=='ignore-Differences')
 step=60 if panel==4 or (panel==0 and mode=='use-base-encoding-width') else 70
 if panel==0 and mode=='omit-replacement':return []
 return [(0,52,20,20),(step,52,20,20)] if isA else [(0,32,30,20),(step,32,30,20)]
def pixel(x,y,mode='correct'):
 if inside(x,y,(808,100,8,6)):return BLACK
 for panel,origin in enumerate([24,184,344,504,664]):
  for a,b,w,h in shapes(panel,mode):
   if inside(x,y,(origin+a,b,w,h)):return BLACK
 return WHITE
content='0 g BT /F1 100 Tf 0 Tr 0 Tc 0 Tw 100 Tz 1 0 0 1 24 32 Tm (AA) Tj ET\n'
content+='BT /F2 100 Tf 1 0 0 1 184 32 Tm (BB) Tj ET\n'
content+='BT /F1 100 Tf 1 0 0 1 344 32 Tm (A) Tj 1 0 0 1 414 32 Tm (A) Tj ET\n'
for a,b,w,h in shapes(3):content+=f'{504+a} {b} {w} {h} re f\n'
content+='BT /F2 100 Tf 1 0 0 1 664 32 Tm (AA) Tj ET\n808 100 8 6 re f\n'
def fd(enc,widths):return f'<< /Type /Font /Subtype /TrueType /BaseFont /{pn} /Encoding {enc} /FirstChar 65 /LastChar {65 if len(widths)==1 else 66} /Widths [{" ".join(map(str,widths))}] /FontDescriptor 7 0 R >>'.encode()
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 824 112] /CropBox [0 0 824 112] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 4 0 R >>',stream('',content),fd('<< /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences [65 /B] >>',[700]),fd('/WinAnsiEncoding',[600,700]),f'<< /Type /FontDescriptor /FontName /{pn} /Flags 32 /FontBBox [0 0 300 400] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 400 /StemV 80 /FontFile2 8 0 R >>'.encode(),stream('/Length1 '+str(len(pf)),pf)]
stream_lengths=[len(content.encode()),len(pf)]
regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 assert {tuple(pixel((a+.5)/2,(b+.5)/2)) for b in range(y*2,(y+h)*2) for a in range(x*2,(x+w)*2)}==values
 regions.append(dict(name=name,rect=list(r),rgb=list(values.pop())))
for panel,(label,o) in enumerate(zip(['Differences-Tj','plain-B-control','explicit-Tm-control','flat-control','plain-A-negative'],[24,184,344,504,664])):
 for n,r in [('lower-first',(o+3,35,14,12)),('lower-first-wide',(o+23,35,4,12)),('upper-first',(o+3,55,14,12)),('lower-at60',(o+62,35,6,12)),('lower-at70',(o+73,35,14,12)),('lower-second-tail',(o+93,35,4,12)),('upper-second',(o+63,55,14,12)),('gap',(o+34,35,20,12)),('below',(o+3,24,94,4)),('above',(o+3,78,94,4)),('left',(o-6,34,3,38)),('right',(o+105,34,3,38))]:guard(label+'/'+n,r)
guard('orientation',(810,102,4,2));guard('marker-paper',(792,102,8,2))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);proof={}
for mode in ['ignore-Differences','use-base-encoding-width','omit-replacement']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
 assert wrong>0;proof[mode]=dict(wrong72=wrong,wrong144=wrong*4,scaling='exact integer-aligned flat masks')
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open inset guards',regions=regions))
pdf,offsets,start=build(objects)
t=f'// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// A nonsymbolic TrueType Differences replacement selects B through the Unicode cmap.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class TrueTypeDifferencesCmapTests\n{{\n    private const string Pdf = "{base64.b64encode(pdf).decode()}";\n    private const string Oracle = "{base64.b64encode(oracle).decode()}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "9.6.6.4")]\n    public void DifferencesSelectsUnicodeCmapGlyphBeforePainting(int dpi)\n    {{\n        byte[] pdf = Decode(Pdf, "{H(pdf)}");\n        byte[] oracleBytes = Decode(Oracle, "{H(oracle)}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {{\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        }};\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions {{ Configuration = configuration }}, TestContext.Current.CancellationToken);\n        Assert.Equal(824 * scale, image.Width);\n        Assert.Equal(112 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {{\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {{\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }}\n        }}\n        Assert.Equal({visits} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={{dpi}} samples={{visits}} wrong={{wrong}}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }}\n\n    private static byte[] Decode(string value, string expected)\n    {{\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }}\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {{\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {{\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }}\n        string name = "truetype-differences-cmap-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {{\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }}));\n    }}\n}}\n'

outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=proof,xref_offsets=offsets,startxref=start,streams=stream_lengths,ordinary_conforming=True,new_decoder_credit=0,font_hashes={'original-positive.ttf':H(pf)},literal_subject_origins=[24,94],literal_plain_A_origins=[664,724],selected_code=65,replacement_name='B',unicode='U+0042',gid=2))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,font_hashes={'original-positive.ttf':H(pf)},wrong_models=proof),indent=2))
