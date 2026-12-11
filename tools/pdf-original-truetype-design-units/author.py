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






from io import BytesIO
import struct,fontTools
assert fontTools.__version__=='4.61.1'
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
def make_font(upm):
 name=f'OwnedUnits{upm}';assert upm in [1000,2048]
 # All rational design fractions have integral coordinates in both fonts.
 lo=upm//8;right=3*upm//8;top=5*upm//8;aw=upm//2
 fb=FontBuilder(upm,isTTF=True);fb.setupGlyphOrder(['.notdef','A']);glyphs={}
 for n in ['.notdef','A']:
  pen=TTGlyphPen(None)
  if n=='A':pen.moveTo((lo,lo));pen.lineTo((lo,top));pen.lineTo((right,top));pen.lineTo((right,lo));pen.closePath()
  glyphs[n]=pen.glyph()
 fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({'.notdef':(aw,0),'A':(aw,lo)});fb.setupHorizontalHeader(ascent=3*upm//4,descent=0);fb.setupCharacterMap({65:'A'})
 fb.setupNameTable(dict(familyName=name,styleName='Regular',uniqueFontIdentifier=name+'1.0',fullName=name,psName=name,version='Version 1.0',copyright='Original MIT geometric font 2026',licenseDescription='MIT License'))
 fb.setupOS2(sTypoAscender=3*upm//4,sTypoDescender=0,sTypoLineGap=0,usWinAscent=3*upm//4,usWinDescent=0,fsType=0,sCapHeight=top);fb.setupPost();fb.setupMaxp();fb.font['head'].created=2082844800;fb.font['head'].modified=2082844800;fb.font['head'].flags|=2;fb.font.recalcTimestamp=False
 buf=BytesIO();fb.font.save(buf);b=buf.getvalue();f=TTFont(BytesIO(b),checkChecksums=2)
 for tag in f.keys():
  if tag!='GlyphOrder':f[tag]
 assert f.sfntVersion=='\x00\x01\x00\x00' and f['head'].unitsPerEm==upm and f['OS/2'].fsType==0 and f.getBestCmap()=={65:'A'}
 assert f['hmtx']['A']==(aw,lo) and f.getGlyphID('A')==1 and f['glyf']['.notdef'].numberOfContours==0
 assert list(f['glyf']['A'].coordinates)==[(lo,lo),(lo,top),(right,top),(right,lo)]
 assert not any(t in f for t in ['kern','GSUB','GPOS','GDEF','CFF ','CFF2'])
 padded=b+b'\0'*((-len(b))%4);assert sum(struct.unpack('>'+str(len(padded)//4)+'I',padded))&0xffffffff==0xB1B0AFBA
 return b,name

ID='ISO-TRUETYPE-DESIGN-UNITS-RASTER-01';SLUG='truetype-design-units';TEST='TrueTypeDesignUnitsTests.cs';W,HT=576,112
fonts={}
for upm in [2048,1000]:
 b,name=make_font(upm);fn=f'original-{upm}.ttf';fonts[upm]=(b,name)
 q=P/fn
 if q.exists():assert q.read_bytes()==b
 else:q.write_bytes(b)
def shapes(panel,mode='correct'):
 # Final user-space outline is [8,8,24,40] at each origin; advance32.
 factor=2.048 if panel==0 and mode=='assume-1000-design-units' else .48828125 if panel==0 and mode=='normalize-twice' else 1
 step=65.536 if panel==0 and mode=='use-raw-design-advance' else 32
 if panel==0 and mode=='omit-glyph':return []
 return [(8*factor,32+8*factor,16*factor,32*factor),(step+8*factor,32+8*factor,16*factor,32*factor)]
def pixel(x,y,mode='correct'):
 if inside(x,y,(560,100,8,6)):return BLACK
 for panel,o in enumerate([24,164,304,444]):
  for a,b,w,h in shapes(panel,mode):
   if inside(x,y,(o+a,b,w,h)):return BLACK
 return WHITE
content='0 g BT /F1 64 Tf 0 Tr 0 Tc 0 Tw 100 Tz 1 0 0 1 24 32 Tm (AA) Tj ET\n'
content+='BT /F2 64 Tf 1 0 0 1 164 32 Tm (AA) Tj ET\n'
content+='BT /F1 64 Tf 1 0 0 1 304 32 Tm (A) Tj 1 0 0 1 336 32 Tm (A) Tj ET\n'
for a,b,w,h in shapes(3):content+=f'{444+a:g} {b:g} {w:g} {h:g} re f\n'
content+='560 100 8 6 re f\n'
def fd(name,desc):return f'<< /Type /Font /Subtype /TrueType /BaseFont /{name} /Encoding /WinAnsiEncoding /FirstChar 65 /LastChar 65 /Widths [500] /FontDescriptor {desc} 0 R >>'.encode()
def desc(name,fileref):return f'<< /Type /FontDescriptor /FontName /{name} /Flags 32 /FontBBox [125 125 375 625] /ItalicAngle 0 /Ascent 750 /Descent 0 /CapHeight 625 /StemV 250 /FontFile2 {fileref} 0 R >>'.encode()
f2048,n2048=fonts[2048];f1000,n1000=fonts[1000]
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 112] /CropBox [0 0 576 112] /Resources << /Font << /F1 5 0 R /F2 8 0 R >> >> /Contents 4 0 R >>',stream('',content),fd(n2048,6),desc(n2048,7),stream('/Length1 '+str(len(f2048)),f2048),fd(n1000,9),desc(n1000,10),stream('/Length1 '+str(len(f1000)),f1000)]
stream_lengths=[len(content.encode()),len(f2048),len(f1000)]
regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 assert {tuple(pixel((a+.5)/2,(b+.5)/2)) for b in range(y*2,(y+h)*2) for a in range(x*2,(x+w)*2)}==values
 regions.append(dict(name=name,rect=list(r),rgb=list(values.pop())))
for label,o in zip(['units2048-Tj','units1000-control','explicit-Tm-control','flat-control'],[24,164,304,444]):
 for n,r in [('first-ink',(o+10,44,12,24)),('second-ink',(o+42,44,12,24)),('first-bearing',(o+2,44,4,24)),('inter-glyph-gap',(o+27,44,10,24)),('after-second',(o+60,44,8,24)),('below',(o+10,34,44,4)),('above',(o+10,76,44,8)),('far-right',(o+76,44,12,24)),('far-above',(o+24,88,48,8)),('left',(o-6,40,3,32))]:guard(label+'/'+n,r)
guard('orientation',(562,102,4,2));guard('marker-paper',(544,102,8,2))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);proof={}
for mode in ['assume-1000-design-units','normalize-twice','use-raw-design-advance','omit-glyph']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
 wrong144=sum(pixel((x+.5)/2,(y+.5)/2,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1]*2,(r['rect'][1]+r['rect'][3])*2) for x in range(r['rect'][0]*2,(r['rect'][0]+r['rect'][2])*2))
 assert wrong>0 and wrong144>0;proof[mode]=dict(wrong72=wrong,wrong144=wrong144,scaling='independently sampled continuous analytic rectangles at both resolutions')
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open inset guards',regions=regions))
pdf,offsets,start=build(objects)
t=f'// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// Embedded TrueType design units normalize to PDF glyph space without changing the declared advance.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class TrueTypeDesignUnitsTests\n{{\n    private const string Pdf = "{base64.b64encode(pdf).decode()}";\n    private const string Oracle = "{base64.b64encode(oracle).decode()}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "9.6.3")]\n    public void DesignUnitsNormalizeOutlineWhilePdfWidthsKeepOrigins(int dpi)\n    {{\n        byte[] pdf = Decode(Pdf, "{H(pdf)}");\n        byte[] oracleBytes = Decode(Oracle, "{H(oracle)}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {{\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        }};\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions {{ Configuration = configuration }}, TestContext.Current.CancellationToken);\n        Assert.Equal(576 * scale, image.Width);\n        Assert.Equal(112 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {{\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {{\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }}\n        }}\n        Assert.Equal({visits} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={{dpi}} samples={{visits}} wrong={{wrong}}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }}\n\n    private static byte[] Decode(string value, string expected)\n    {{\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }}\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {{\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {{\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }}\n        string name = "truetype-design-units-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {{\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }}));\n    }}\n}}\n'

outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=proof,xref_offsets=offsets,startxref=start,streams=stream_lengths,ordinary_conforming=True,new_decoder_credit=0,font_hashes={f'original-{u}.ttf':H(fonts[u][0]) for u in [1000,2048]},literal_subject_origins=[24,56],literal_outline_at_each_origin=[8,8,24,40],pdf_width=500,font_design_advances={'1000':500,'2048':1024},normalization='1000*1024/2048=500; glyph-space contour125,125,375,625') )}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,font_hashes={f'original-{u}.ttf':H(fonts[u][0]) for u in [1000,2048]},wrong_models=proof),indent=2))
