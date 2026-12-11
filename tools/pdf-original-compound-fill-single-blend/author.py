# SPDX-License-Identifier: MIT
"""Original bounded MIT compound-fill blending witness, no external assets."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda d:(json.dumps(d,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255];W,HT=584,136
ID='ISO-COMPOUND-FILL-SINGLE-BLEND-01';SLUG='compound-fill-single-blend';TEST='CompoundFillSingleBlendTests.cs'
ORIGINS=[20,164,308,452]
A=(8,16,56,48);B=(40,40,56,48);OVERLAP=(40,40,24,24)
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,model='correct'):
 if inside(x,y,(568,124,8,6)):return BLACK
 for n,ox in enumerate(ORIGINS):
  u=x-ox;v=y-20
  if inside(u,v,(0,0,112,96)):
   a=inside(u,v,A);b=inside(u,v,B);on=(a or b) if n in [0,2] else (a!=b)
   if n==0 and model=='split-compound-into-two-paints':on=a!=b
   if n==1 and model=='ignore-difference':on=a or b
   if n==0 and model=='omit-first-subpath':on=b
   return WHITE if on else BLACK
 return WHITE
regions=[]
guards=[('A-only',(12,20,20,16)),('B-only',(72,72,16,12)),('shared-overlap',(44,44,16,16)),('A-upper-left',(12,48,20,12)),('B-lower-right',(72,44,16,16)),('black-upper-left',(10,76,20,12)),('black-lower-right',(80,8,16,10)),('black-below',(12,6,42,6)),('black-above',(44,90,42,4)),('left-paper',(-10,24,6,48)),('right-paper',(116,24,6,48)),('top-paper',(12,104,88,6))]
for n,(label,ox) in enumerate(zip(['compound-Difference','separate-Difference','flat-union','flat-XOR'],ORIGINS)):
 for name,(x,y,w,h) in guards:
  r=(ox+x,20+y,w,h);v={tuple(pixel(xx+.5,yy+.5)) for xx in range(r[0]-2,r[0]+w+2) for yy in range(r[1]-2,r[1]+h+2)}
  assert len(v)==1,(label,name,v);regions.append(dict(name=label+'/'+name,rect=list(r),rgb=list(v.pop())))
regions.extend([dict(name='orientation',rect=[570,126,4,2],rgb=BLACK),dict(name='marker-paper',rect=[554,126,8,2],rgb=WHITE)])
for r in regions:
 x,y,w,h=r['rect']
 for s in [1,2]:assert all(pixel((a+.5)/s,(b+.5)/s)==r['rgb'] for a in range(x*s,(x+w)*s) for b in range(y*s,(y+h)*s))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);wrong={}
for mode in ['split-compound-into-two-paints','ignore-difference','omit-first-subpath']:
 v=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]) for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]))
 assert v>0;wrong[mode]=dict(wrong72=v,wrong144=v*4)
content=''
for n,ox in enumerate(ORIGINS):
 content+=f'0 g {ox} 20 112 96 re f\n'
 if n<2:content+='q /D gs 1 g\n'
 else:content+='1 g\n'
 aa=f'{ox+8} 36 56 48 re';bb=f'{ox+40} 60 56 48 re'
 if n==0:content+=aa+' '+bb+' f\n'
 else:content+=aa+' f '+bb+' f\n'
 if n<2:content+='Q\n'
 if n==3:content+=f'0 g {ox+40} 60 24 24 re f\n'
content+='0 g 568 124 8 6 re f\n';stream=content.encode()
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 584 136] /CropBox [0 0 584 136] /Resources << /ExtGState << /D << /BM /Difference /ca 1 /CA 1 >> >> >> /Contents 4 0 R >>',f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'endstream']
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objs,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 5\n0000000000 65535 f \n'+b''.join(f'{i:010d} 00000 n \n'.encode() for i in offsets)+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left half-open interiors',regions=regions))
TEMPLATE='// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// One compound nonzero fill blends the union once; separate fills invert the overlap twice.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class CompoundFillSingleBlendTests\n{\n    private const string Pdf = "{PDF}";\n    private const string Oracle = "{ORACLE}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "8.5.3.3.1")]\n    public void CompoundNonzeroFillBlendsItsOverlapOnce(int dpi)\n    {\n        byte[] pdf = Decode(Pdf, "{PDFHASH}");\n        byte[] oracleBytes = Decode(Oracle, "{ORACLEHASH}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        };\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);\n        Assert.Equal(584 * scale, image.Width);\n        Assert.Equal(136 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }\n        }\n        Assert.Equal({VISITS} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }\n\n    private static byte[] Decode(string value, string expected)\n    {\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }\n        string name = "compound-fill-single-blend-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }));\n    }\n}\n'
test=TEMPLATE.replace('{PDF}',base64.b64encode(pdf).decode()).replace('{ORACLE}',base64.b64encode(oracle).decode()).replace('{PDFHASH}',H(pdf)).replace('{ORACLEHASH}',H(oracle)).replace('{VISITS}',str(visits))
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:test.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=wrong,xref_offsets=offsets,startxref=start,streams=[len(stream)],opaque_endpoint_difference='abs(0-1)=1 once;abs(1-1)=0 twice',ordinary_conforming=True))}
for name,b in outputs.items():
 f=P/name
 if f.exists():assert f.read_bytes()==b,name
 else:f.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(test.encode()),guards=len(regions),visits72=visits,wrong_models=wrong),indent=2))
