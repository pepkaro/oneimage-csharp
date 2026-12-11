# SPDX-License-Identifier: MIT
"""One original finite round-cap affine PDF with independent ellipse guards."""
from pathlib import Path
import json,hashlib,base64,math
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda d:(json.dumps(d,indent=2)+'\n').encode()
W,HT=864,160;ID='ISO-FINITE-ROUND-CAP-AFFINE-01';SLUG='anisotropic-round-cap';TEST='AnisotropicRoundCapTests.cs'
BLACK=[0,0,0];WHITE=[255,255,255]
ORIGINS=[96,384,672];CY=80;L=120
def capsule(u,v,rx,ry):
 if 0<=u<=L and abs(v)<16:return True
 if rx==0:return False
 d=u if u<0 else u-L if u>L else None
 return d is not None and (d/rx)**2+(v/ry)**2<1
def pixel(x,y,mode='correct'):
 if 848<=x<856 and 144<=y<150:return BLACK
 for n,ox in enumerate(ORIGINS):
  u=x-ox;v=y-CY;rx=16 if n==1 else 48;ry=16
  if n==0:
   if mode=='restroke-device-circle':rx=16
   elif mode=='omit-end-caps':rx=0
   elif mode=='uniform-max-radius':ry=48
  if capsule(u,v,rx,ry):return BLACK
 return WHITE
candidates=[('major-left',(-38,-2,6,4)),('major-right',(152,-2,6,4)),('diagonal-left',(-24,6,4,3)),('outside-left',(-56,-2,4,4)),('minor-axis-exterior',(-12,26,6,4)),('body',(12,-8,96,16)),('above-body',(12,22,96,6)),('below-body',(12,-28,96,6))]
for yy in range(-40,41,12):
 for xx in range(-56,181,16):candidates.append((f'grid-{xx}-{yy}',(xx,yy,4,4)))
regions=[]
for n,(label,ox) in enumerate(zip(['affine-round-stroke','device-circle-control','flat-ellipse-control'],ORIGINS)):
 count=0
 for rid,(name,(x,y,w,h)) in enumerate(candidates):
  x+=ox;y+=CY
  # Freeze a conservative3pt constant neighborhood before any capture.
  vals={tuple(pixel(x+a/2,y+b/2)) for a in range(-6,2*w+7) for b in range(-6,2*h+7)}
  if len(vals)!=1:continue
  if rid>=8 and count>=32:continue
  count+=1;regions.append(dict(name=label+'/'+name,rect=[x,y,w,h],rgb=list(vals.pop())))
 assert any(r['name']==label+'/major-left' for r in regions)
regions.extend([dict(name='orientation',rect=[850,146,4,2],rgb=BLACK),dict(name='marker-paper',rect=[836,146,8,2],rgb=WHITE)])
for r in regions:
 x,y,w,h=r['rect'];assert x>=0 and y>=0 and x+w<=W and y+h<=HT
 for s in [1,2]:assert all(pixel((a+.5)/s,(b+.5)/s)==r['rgb'] for a in range(x*s,(x+w)*s) for b in range(y*s,(y+h)*s))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);wrong={}
for mode in ['restroke-device-circle','omit-end-caps','uniform-max-radius']:
 v=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]) for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]))
 assert v>0;wrong[mode]=dict(wrong72=v,wrong144=v*4)
content='0 g 0 G\nq 3 0 0 1 96 80 cm 32 w 1 J [] 0 d 0 0 m 40 0 l S Q\nq 1 0 0 1 384 80 cm 32 w 1 J [] 0 d 0 0 m 120 0 l S Q\n'
# Independent direct page-coordinate filled outline. Cubic cap error is
# below .015pt,well outside each3pt guard neighborhood.
k=4*(math.sqrt(2)-1)/3;assert 48*.0003<.015
ox=672;oy=80;rx=48;ry=16
f=lambda a:format(a,'.12f').rstrip('0').rstrip('.') if isinstance(a,float) else str(a)
content+=f'{ox} {oy-ry} m {ox+L} {oy-ry} l '
for v in [(ox+L+k*rx,oy-ry,ox+L+rx,oy-k*ry,ox+L+rx,oy),(ox+L+rx,oy+k*ry,ox+L+k*rx,oy+ry,ox+L,oy+ry)]:
 content+=' '.join(f(q) for q in v)+' c '
content+=f'{ox} {oy+ry} l '
for v in [(ox-k*rx,oy+ry,ox-rx,oy+k*ry,ox-rx,oy),(ox-rx,oy-k*ry,ox-k*rx,oy-ry,ox,oy-ry)]:
 content+=' '.join(f(q) for q in v)+' c '
content+='h f\n848 144 8 6 re f\n'
b=content.encode();objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 864 160] /CropBox [0 0 864 160] /Resources << >> /Contents 4 0 R >>',f'<< /Length {len(b)} >>\nstream\n'.encode()+b+b'endstream']
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objs,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 5\n0000000000 65535 f \n'+b''.join(f'{i:010d} 00000 n \n'.encode() for i in offsets)+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left half-open inset guards',regions=regions))
TEMPLATE='// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// A finite round-cap stroke transforms its complete user-space capsule through the CTM.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class AnisotropicRoundCapTests\n{\n    private const string Pdf = "{PDF}";\n    private const string Oracle = "{ORACLE}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "8.4.3.3")]\n    public void FiniteRoundCapsBecomeEllipsesUnderNonuniformScale(int dpi)\n    {\n        byte[] pdf = Decode(Pdf, "{PDFHASH}");\n        byte[] oracleBytes = Decode(Oracle, "{ORACLEHASH}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        };\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);\n        Assert.Equal(864 * scale, image.Width);\n        Assert.Equal(160 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }\n        }\n        Assert.Equal({VISITS} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }\n\n    private static byte[] Decode(string value, string expected)\n    {\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }\n        string name = "anisotropic-round-cap-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }));\n    }\n}\n'
test=TEMPLATE.replace('{PDF}',base64.b64encode(pdf).decode()).replace('{ORACLE}',base64.b64encode(oracle).decode()).replace('{PDFHASH}',H(pdf)).replace('{ORACLEHASH}',H(oracle)).replace('{VISITS}',str(visits))
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:test.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=wrong,xref_offsets=offsets,startxref=start,streams=[len(b)],user_segment=[[0,0],[40,0]],user_width=32,CTM=[3,0,0,1],device_body_length=120,elliptic_cap_radii=[48,16],negative_control_cap_radii=[16,16],flat_cubic_kappa=k,flat_cubic_max_error_bound_points=.015,guard_neighborhood_points=3,ordinary_conforming=True))}
for name,b in outputs.items():
 f=P/name
 if f.exists():assert f.read_bytes()==b,name
 else:f.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(test.encode()),guards=len(regions),visits72=visits,wrong_models=wrong),indent=2))
