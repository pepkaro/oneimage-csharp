# SPDX-License-Identifier: MIT
"""One original bounded MIT Type7 patch-continuation PDF and literal oracle."""
from pathlib import Path
import json,hashlib,base64,math
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda d:(json.dumps(d,indent=2)+'\n').encode()
W,HT=432,152;ID='ISO-TENSOR-FLAG3-BOTTOM-EDGE-01';SLUG='tensor-flag3-bottom-edge';TEST='TensorFlagThreeContinuationTests.cs'
ORDER=[(0,0),(0,1),(0,2),(0,3),(1,3),(2,3),(3,3),(3,2),(3,1),(3,0),(2,0),(1,0),(1,1),(1,2),(2,2),(2,1)]
old=[(24+24*i,72+16*j) for i,j in ORDER]
second=[(96-24*j,72-16*i) for i,j in ORDER]
implicit=[old[k] for k in [9,10,11,0]]
assert second[:4]==implicit
assert len(set(old))==16 and len(set(second))==16
def bern(t):return [(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]
def surface(pts,u,v):
 b=bern(u);c=bern(v)
 return tuple(sum(pts[k][axis]*b[i]*c[j] for k,(i,j) in enumerate(ORDER)) for axis in [0,1])
for u in [0,.125,.5,.875,1]:
 for v in [0,.125,.5,.875,1]:
  for actual,want in zip(surface(old,u,v),(24+72*u,72+48*v)):assert abs(actual-want)<1e-10
  for actual,want in zip(surface(second,u,v),(96-72*v,72-48*u)):assert abs(actual-want)<1e-10
def patch(flag,pts,colors):return bytes([flag]+[c for p in pts for c in p]+colors)
subject=patch(0,old,[0]*4)+patch(3,second[4:],[0,0]);control=patch(0,old,[0]*4)+patch(0,second,[0]*4)
assert len(subject)==64 and len(control)==74
content='q 1 0 0 1 16 0 cm /S sh Q\nq 1 0 0 1 160 0 cm /C sh Q\n0 g 328 24 72 96 re f\n0 g 16 136 16 6 re f\n'
def stream(b,extra=''):
 if isinstance(b,str):b=b.encode()
 return f'<< {extra} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
dicts='/ShadingType 7 /ColorSpace /DeviceGray /BitsPerCoordinate 8 /BitsPerComponent 8 /BitsPerFlag 8 /Decode [0 255 0 255 0 1]'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 152] /CropBox [0 0 432 152] /Resources << /Shading << /S 5 0 R /C 6 0 R >> >> /Contents 4 0 R >>',stream(content),stream(subject,dicts),stream(control,dicts)]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objs,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 7\n0000000000 65535 f \n'+b''.join(f'{i:010d} 00000 n \n'.encode() for i in offsets)+f'trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
regions=[]
def guard(name,r,c):
 x,y,w,h=r;assert x>=0 and y>=0 and x+w<=W and y+h<=HT;regions.append(dict(name=name,rect=list(r),rgb=[c,c,c]))
for label,base in [('flag3',16),('explicit0',160),('flat',304)]:
 for name,r,c in [('initial',(base+28,76,64,40),0),('continued',(base+28,28,64,40),0),('above',(base+24,124,72,4),255),('below',(base+24,16,72,4),255),('left',(base+16,24,4,96),255),('right',(base+100,24,4,96),255)]:
  guard(label+'/'+name,r,c)
guard('orientation',(20,138,8,2),0);guard('marker-paper',(40,138,8,2),255);guard('bottom-paper',(0,0,432,10),255)
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left half-open inset guards',regions=regions))
# Counterfactual arrays are synthetic geometry models, never PDF inputs.
# Rasterize only a bounded64x64 sampled wrong controlnet to check that
# the declared guards distinguish choosing another previous edge.
wrong={}
for mode,edge in [('omit-continuation',None),('reuse-flag1-edge',[3,4,5,6]),('reuse-flag2-edge',[6,7,8,9])]:
 im=Image.new('L',(W,HT),255);draw=ImageDraw.Draw(im)
 for base in [16,160,304]:
  if base!=16:draw.rectangle((base+24,HT-120,base+96-1,HT-24-1),fill=0)
  else:draw.rectangle((base+24,HT-120,base+96-1,HT-72-1),fill=0)
 if edge is not None:
  pts=[old[k] for k in edge]+second[4:];N=64;grid=[[surface(pts,i/N,j/N) for j in range(N+1)] for i in range(N+1)]
  for i in range(N):
   for j in range(N):
    v=[grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]]
    p=[(x+16,HT-y) for x,y in v];draw.polygon(p,fill=0)
 draw.rectangle((16,HT-142,31,HT-136-1),fill=0)
 wrong72=0
 for r in regions:
  x,y,w,h=r['rect'];value=r['rgb'][0]
  wrong72+=sum(im.getpixel((xx,HT-1-yy))!=value for xx in range(x,x+w) for yy in range(y,y+h))
 assert wrong72>0;wrong[mode]=dict(wrong72=wrong72,wrong144_nearest_replica=wrong72*4)
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
TEMPLATE='// SPDX-License-Identifier: MIT\nusing System;\nusing System.IO;\nusing System.Security.Cryptography;\nusing System.Text.Json;\nusing OneImage;\nusing OneImage.Pdf;\nusing Xunit;\n\nnamespace OneImage.Pdf.Tests;\n\n// Type7 flag3 continues from the previous bottom edge; explicit patches and flat geometry are controls.\n// Original MIT PDF with independently specified interior guards and vector controls.\npublic sealed class TensorFlagThreeContinuationTests\n{\n    private const string Pdf = "{PDF}";\n    private const string Oracle = "{ORACLE}";\n\n    [Theory]\n    [InlineData(72)]\n    [InlineData(144)]\n    [Trait("Section", "8.7.4.5.8")]\n    public void TensorFlagThreeReusesThePreviousBottomEdge(int dpi)\n    {\n        byte[] pdf = Decode(Pdf, "{PDFHASH}");\n        byte[] oracleBytes = Decode(Oracle, "{ORACLEHASH}");\n        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);\n        int scale = dpi / 72;\n        var options = new PdfRenderOptions\n        {\n            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,\n            Annotations = PdfAnnotationRendering.None, GenerateAppearances = false,\n            Background = new Rgba32(255, 255, 255, 255)\n        };\n        var configuration = new ImageConfiguration().Add(new PdfFormat(options));\n        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);\n        Assert.Equal(432 * scale, image.Width);\n        Assert.Equal(152 * scale, image.Height);\n        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);\n        int visits = 0, wrong = 0;\n        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())\n        {\n            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");\n            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)\n            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)\n            {\n                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];\n                visits++;\n                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;\n            }\n        }\n        Assert.Equal({VISITS} * scale * scale, visits);\n        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");\n        Capture(pixels, image.Width, image.Height, dpi);\n        Assert.Equal(0, wrong);\n    }\n\n    private static byte[] Decode(string value, string expected)\n    {\n        byte[] b = Convert.FromBase64String(value);\n        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));\n        return b;\n    }\n\n    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)\n    {\n        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");\n        if (string.IsNullOrWhiteSpace(folder)) return;\n        Directory.CreateDirectory(folder);\n        byte[] rgba = new byte[pixels.Length * 4];\n        for (int i = 0; i < pixels.Length; i++)\n        {\n            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;\n            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;\n        }\n        string name = "tensor-flag3-bottom-edge-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);\n        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);\n        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new\n        {\n            width, height, dpi, format = "RGBA8",\n            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))\n        }));\n    }\n}\n'
test=TEMPLATE.replace('{PDF}',base64.b64encode(pdf).decode()).replace('{ORACLE}',base64.b64encode(oracle).decode()).replace('{PDFHASH}',H(pdf)).replace('{ORACLEHASH}',H(oracle)).replace('{VISITS}',str(visits))
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:test.encode(),'subject-mesh.bin':subject,'control-mesh.bin':control,'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=wrong,xref_offsets=offsets,startxref=start,streams=[len(content.encode()),64,74],flags=[0,3],control_flags=[0,0],stream_order=ORDER,first_points=old,new_explicit_points=second,new_implicit_points=implicit,new_supplied_points=second[4:],first_surface=['24+72u','72+48v'],second_surface=['96-72v','72-48u'],jacobians=[3456,-3456],subject_sha256=H(subject),control_sha256=H(control),ordinary_conforming=True,scope='Type7 flag3 geometry/record consumption; no color/function/allflags credit'))}
for name,b in outputs.items():
 f=P/name
 if f.exists():assert f.read_bytes()==b,name
 else:f.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(test.encode()),guards=len(regions),visits72=visits,wrong_models=wrong),indent=2))
