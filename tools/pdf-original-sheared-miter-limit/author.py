# SPDX-License-Identifier: MIT
"""One bounded original MIT PDF; an analytic user-space stroke oracle."""
from pathlib import Path
import json,hashlib,base64,math
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255]
W,HT=900,320
ID='ISO-SHEARED-MITER-USER-ANGLE-01'
SLUG='sheared-miter-limit'
TEST='ShearedMiterLimitTests.cs'
# Original right-angle L in user space: (0,-64)->(0,0)->(72,0), width48.
# Ratio = sqrt(2). Shear maps interior angle to atan(1/2), giving a
# device-space ratio sqrt(10+4*sqrt(5)) > 4, incorrectly beveling at M2.
assert 1.1 < math.sqrt(2) < 2
device_ratio=1/math.sin(math.atan(.5)/2)
assert device_ratio>4
POLYS={
 'miter':[(-24,-64),(24,-64),(24,-24),(72,-24),(72,24),(-24,24)],
 'bevel':[(-24,-64),(24,-64),(24,-24),(72,-24),(72,24),(0,24),(-24,0)]
}
PANELS=[('M2-sheared-miter',90,90,'stroke','miter'),
        ('M1.1-sheared-bevel',390,90,'stroke','bevel'),
        ('explicit-bevel',690,90,'bevel','bevel'),
        ('M10-control',90,250,'stroke10','miter'),
        ('flat-miter',390,250,'flat','miter'),
        ('flat-bevel',690,250,'flat','bevel')]
def inpoly(u,v,poly):
 inside=False
 for i,(a,b) in enumerate(poly):
  c,d=poly[(i+1)%len(poly)]
  if (b>v)!=(d>v) and u<(c-a)*(v-b)/(d-b)+a:inside=not inside
 return inside
def pixel(x,y,mode='correct'):
 if 880<=x<888 and 306<=y<312:return BLACK
 for n,(label,ox,oy,kind,join) in enumerate(PANELS):
  if n==0 and mode=='threshold-from-device-angle':join='bevel'
  if n==1 and mode=='ignore-low-limit':join='miter'
  if mode=='omit-shear' and n<4:u=x-ox;v=y-oy
  else:v=y-oy;u=x-ox+2*v
  if inpoly(u,v,POLYS[join]):return BLACK
 return WHITE
# Guard rectangles are chosen before any engine runs; corners and complete
# expanded neighborhoods avoid antialiasing and every constituent contour.
candidates=[(-54,18,4,2),(52,-32,4,4),(38,6,6,4),(22,-32,4,4),
 (-76,20,4,4),(136,-70,4,4),(80,0,4,4),(0,30,4,4)]
for yy in range(-58,22,10):
 for xx in range(-66,154,14):candidates.append((xx,yy,3,3))
regions=[]
for panel,(label,ox,oy,kind,join) in enumerate(PANELS):
 count=0
 for rid,(x,y,w,h) in enumerate(candidates):
  x+=ox;y+=oy
  # Conservative independent 2pt surround at a half-point lattice.
  vals={tuple(pixel(x+a/2,y+b/2)) for a in range(-4,2*w+5) for b in range(-4,2*h+5)}
  if len(vals)!=1:continue
  val=list(vals.pop())
  if rid>=8 and count>=32:continue
  count+=1
  regions.append(dict(name=label+'/'+str(rid),rect=[x,y,w,h],rgb=val))
 assert any(r['name']==label+'/0' for r in regions)
regions.extend([dict(name='orientation',rect=[882,308,4,2],rgb=BLACK),dict(name='marker-paper',rect=[866,308,8,2],rgb=WHITE)])
for r in regions:
 x,y,w,h=r['rect']
 for s in [1,2]:
  assert all(pixel((a+.5)/s,(b+.5)/s)==r['rgb'] for a in range(x*s,(x+w)*s) for b in range(y*s,(y+h)*s))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
wrong={}
for mode in ['threshold-from-device-angle','ignore-low-limit','omit-shear']:
 v=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]) for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]))
 assert v>0;wrong[mode]=dict(wrong72=v,wrong144=v*4)
content='0 g 0 G\n'
for n,(label,ox,oy,kind,join) in enumerate(PANELS):
 if kind=='flat':
  pts=[(u-2*v+ox,v+oy) for u,v in POLYS[join]]
  content+=f'{pts[0][0]} {pts[0][1]} m '+' '.join(f'{x} {y} l' for x,y in pts[1:])+' h f\n'
 else:
  M=['2','1.1','10','10'][n];j='2' if kind=='bevel' else '0'
  content+=f'q 1 0 -2 1 {ox} {oy} cm 48 w 0 J {j} j {M} M 0 -64 m 0 0 l 72 0 l S Q\n'
content+='880 306 8 6 re f\n'
stream=content.encode()
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 900 320] /CropBox [0 0 900 320] /Resources << >> /Contents 4 0 R >>',f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'endstream']
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objs,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 5\n0000000000 65535 f \n'+b''.join(f'{off:010d} 00000 n \n'.encode() for off in offsets)+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left, half-open interior rectangles',regions=regions))
TEMPLATE='// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// Miter-limit selection uses the angle in user space before the complete stroke outline is sheared.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class ShearedMiterLimitTests\n{\n    private const string Pdf = "{PDF}";\n    private const string Oracle = "{ORACLE}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "8.4.3.5")]\n    public void MiterThresholdUsesTheUserSpaceAngle(int dpi)\n    {\n        byte[] pdf = Decode(Pdf, "{PDFHASH}");\n        byte[] oracleBytes = Decode(Oracle, "{ORACLEHASH}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        };\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);\n        Assert.Equal(900 * scale, image.Width);\n        Assert.Equal(320 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }\n        }\n        Assert.Equal({VISITS} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }\n\n    private static byte[] Decode(string value, string expected)\n    {\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }\n        string name = "sheared-miter-limit-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }));\n    }\n}\n'
test=TEMPLATE.replace('{PDF}',base64.b64encode(pdf).decode()).replace('{ORACLE}',base64.b64encode(oracle).decode()).replace('{PDFHASH}',H(pdf)).replace('{ORACLEHASH}',H(oracle)).replace('{VISITS}',str(visits))
assert not any(t in test for t in ['{PDF}','{ORACLE}','{PDFHASH}','{ORACLEHASH}','{VISITS}'])
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:test.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(user_angle_degrees=90,user_ratio=math.sqrt(2),device_angle_degrees=math.degrees(math.atan(.5)),device_ratio=device_ratio,miter_limits=[1.1,2],stroke_width=48,CTM=[1,0,-2,1],guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=wrong,polygons=POLYS,xref_offsets=offsets,startxref=start,streams=[len(stream)],ordinary_conforming=True))}
for name,b in outputs.items():
 f=P/name
 if f.exists():assert f.read_bytes()==b,name
 else:f.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(test.encode()),guards=len(regions),visits72=visits,wrong_models=wrong),indent=2))
