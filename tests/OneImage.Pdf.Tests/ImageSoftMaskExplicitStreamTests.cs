// SPDX-License-Identifier: MIT
// Original endpoint image mask precedence; ISO32000 8.9.5/11.6.4.3.
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;
namespace OneImage.Pdf.Tests;
public sealed class ImageSoftMaskExplicitStreamTests
{
    private const string ExplicitPdf="H4sIAAAAAAACA81V30/bMBDmOX/FvfRxc5xfTSSERgt0iHV0BGmTEA8mcUtYGmeOO5X9VfsP2dlJS0i6oW0PkFqR/fl8/u67y3UwOzp5Q98OrQGcy2yRFSyH6ekl8CItRVYoyJZswWHJqq9QSp7wlBcJtyjYIG7urP19IJf3JQcyZorlYgFkhvYVOGhwAQcHFjrShk7vQG1HxmKFt1AgZ1lawZWrz123Dro7D+q35HiwvodMeZqxkVjDlY2A69hAnfAavUtR7oAveCVWMsH7tdsv5zd3PFFmPhLqFvzaaSzmCsJ6/p7JFKJ6PstZVgClTYhAjtdqEiumuHExNe94qiV7ZG2WJAZymJe3DMgEqL11cHgaw5zlFdolTIsxPtTv0RTIRyGXmBO0qgcKViiMvAKvI7H3qBSQD7xYYCQ0HGqLSknOlpYNC+sbBNpQq4Gx4TxZNlEfCfj0dHu7b5To7dNga2DkMQaOF0KIOgd6SA5zy8FlB4mCLoJ+cLQQl2p+Hv7MUgfZRNGE6/cKY5NHEq9ulEFOTfGSz1mK8XlIk2eLW100ZJSpasblWCxLUehCCrWyuZBxyRI8csS/ZwmfSHaPXlBwWYpcJ7jJUp3doCk+PR/W80b3sKX6XvP0QwheMoQdTB/2HnDsYjr8L6Zmx6ik5IrvYE4120SkXH+o9PpPfJ0W35/v+kzDV1MWf1UK0UvS/ucCNi3sOdon2MGQ4nNtWPe2iRSrstU067XumpeSFVWpe36CMYzjTkxNYZ01EWlfmw44DDsd0PE6zSfstB7P7gB+0AGczWoD0LDrtGmO7UN2169Du461n6eed4hOX1nb+H19rCWfWzrblr19IPB914c5bDEfW7nZKbYYtb0+FtAe5vlRDwuisIeFkdvFqB30McftYx6moov5/TtoNGzxU5JlOZcmR3H2g6MGWO9C6F7X/G1XikllFHKo51iDwfH5ifULQos0xZAJAAA=";
    private const string ExplicitOracle="H4sIAAAAAAACA32WS2/jIBSF9/MrIta44YIfOLtRV7PoZtpdNQuS0MSqXwKnHanqf5+L4zZzg2O1qigcLofzxb75YKbuj+bRNH1tPds8yyzjgoe/l5Hg4g9nu9qc/Khh+q68y9ZPZltbXTI+/p/fKRwB4CC9DDMchr3O7quBbdjjqceDGtsOpl75Xdfb/cp4b91Qda3nq7ZbHSs/dK7amXq9M23XjqNT7wdnTbOaKnG276vgpZAc0hSPOPh74y3bvJjaW86Oxu0fjH/9Sa/3fSFOLor7qz3aqxpzsIlvcGPSvVnnqr31if3b19WuGpKzBzx81P027/8XJj9YELfYNjhiD7+ecA/e6VC1Qau51hxyzWWqUdhjLZxVUnCQYcLZQ0gD555ZL9bjYWsndoJxAK4VBxF+8RC6DozL4rI+3osqJOOpWqiA3LLy5jpMDvLi1gkwefhWRBXODpYqnD3MKA4nZLo2WwTDOAYoUp6nPI0UW1t370GRyXlBbV/wEzTullzJaB1BHVFQxAogMMoIBhAYIGZoAKEBUi3UwChAlTcFMJmIsgLCI9i4AgIESDCxVGOyMSOhSGaYwBWTGAoQKHouc0IFslgi6TNSQBy7pGR0cZ2qJFykUIs1MBIJ5YIEvpxcJS8pGl3EsUoCJzi5XWPyEQkImPCqichISiZortFIggbyueAJG6liiSJsZBY9M4q+wPKZZ0ZRNlot1AiJlOVNAXy5iGJX9CWWRw+Noly0Wqwx+ZiREDbYAmI2irIJmms2irCR6VzwhI2CWGJ665Kh68PLECBHjfzviHF12w1D1wQBLpT5Zbkx7tW6UFfxEstKTAl711vlq8EXkm00oJy9u6493Hen9jz5wV5qg18EBPbQdrDO292QhHaL3S4VONs12GfHEKcJ/M6RhGaeYO8crMEurYX4/PzxD1BjCrO6CAAA";
    private static readonly int[] Alpha=[1,0,1,1,0,1,0,0];
    private static readonly int[] Origins=[8,88,168,248];

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void ImageSoftMaskOverridesConflictingExplicitStream(int dpi)
    {
        const bool gsCase=false;
        byte[] pdf=Expand(ExplicitPdf,"3db3ee76732ffc033f0151e51c9a227ff8387217e0351918c997d604fb5facaf");
        using JsonDocument oracle=JsonDocument.Parse(Expand(ExplicitOracle,"3196ab3a347f2762fcb45da7fa6ae9b2f96405b4e281cdbde9b1e5e76bca185d"));
        JsonElement root=oracle.RootElement;JsonElement regions=root.GetProperty("regions");int s=dpi/72;
        int visits=root.GetProperty("visits72").GetInt32()*s*s;
        foreach(JsonProperty model in root.GetProperty("wrongCounts72").EnumerateObject())
            Assert.Equal((model.Value.GetInt32()*s*s,visits),Score(Model(s,gsCase,model.Name),s,regions));
        var options=new PdfRenderOptions { Dpi=dpi,FirstPage=0,PageCount=1,Annotations=PdfAnnotationRendering.None };
        var config=new ImageConfiguration().Add(new PdfFormat(options));
        Image image=Image.Load(pdf,new LoadOptions { Configuration=config },TestContext.Current.CancellationToken);
        TestContext.Current.TestOutputHelper!.WriteLine($"DIMENSIONS gs={gsCase} dpi={dpi} actual={image.Width}x{image.Height}");
        Assert.Equal(320*s,image.Width);Assert.Equal(128*s,image.Height);
        Rgba32[] pixels=image.ToArray<Rgba32>(maxDegree:1,cancellationToken:TestContext.Current.CancellationToken);
        Capture(pixels,image.Width,image.Height,gsCase,dpi);
        var result=Score(pixels,s,regions);
        TestContext.Current.TestOutputHelper!.WriteLine($"GRADED gs={gsCase} dpi={dpi} visits={result.Visits} wrong={result.Wrong}");
        Assert.Equal((0,visits),result);
    }
    private static Rgba32[] Model(int s,bool gs,string model)
    {
        int width=320*s,height=128*s;var pixels=new Rgba32[width*height];
        Array.Fill(pixels,new Rgba32(255,255,255,255));
        for(int p=0;p<4;p++)
        {
            for(int r=0;r<2;r++)for(int c=0;c<4;c++)
            {
                bool on=Alpha[r*4+c]==1;if(p==2)on=!on;
                if(p==0 && model is "use-hard-instead" or "use-gs-instead")on=Alpha[r*4+c]==0;
                if(p==0 && model is "intersect-masks" or "multiply-gs-image" or "omit-image")on=false;
                if(on)Paint(pixels,s,Origins[p]+c*16,64+(1-r)*16,16,16);
            }
            if(gs)for(int c=0;c<4;c++)
            {
                bool on=p==1 || Alpha[c]==0;
                if(p==0 && model=="forget-caller-mask-after-image")on=true;
                if(on)Paint(pixels,s,Origins[p]+c*16,16,16,16);
            }
        }
        Paint(pixels,s,312,8,4,4);return pixels;
    }
    private static void Paint(Rgba32[] px,int s,int l,int b,int w,int h)
    {
        int width=320*s,height=128*s;
        for(int y=b*s;y<(b+h)*s;y++)for(int x=l*s;x<(l+w)*s;x++)px[(height-1-y)*width+x]=new Rgba32(0,0,0,255);
    }
    private static (int Wrong,int Visits) Score(Rgba32[] px,int s,JsonElement regions)
    {
        int width=320*s,height=128*s,wrong=0,visits=0;Assert.Equal(width*height,px.Length);
        foreach(JsonElement r in regions.EnumerateArray())
        {
            int l=r[1].GetInt32(),b=r[2].GetInt32(),w=r[3].GetInt32(),h=r[4].GetInt32();byte g=r[5].GetByte();
            for(int y=b*s;y<(b+h)*s;y++)for(int x=l*s;x<(l+w)*s;x++)
            {
                Rgba32 v=px[(height-1-y)*width+x];visits++;
                if(v.R!=g||v.G!=g||v.B!=g||v.A!=255)wrong++;
            }
        }
        return(wrong,visits);
    }
    private static void Capture(Rgba32[] px,int width,int height,bool gs,int dpi)
    {
        string? folder=Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");if(string.IsNullOrWhiteSpace(folder))return;
        Directory.CreateDirectory(folder);byte[] raw=new byte[px.Length*4];
        for(int i=0;i<px.Length;i++){raw[i*4]=px[i].R;raw[i*4+1]=px[i].G;raw[i*4+2]=px[i].B;raw[i*4+3]=px[i].A;}
        string name=(gs?"gstate":"explicit")+"-"+dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder,name+".rgba"),raw);
        File.WriteAllText(Path.Combine(folder,name+".json"),JsonSerializer.Serialize(new {width,height,channels=4,format="RGBA8",gsCase=gs,dpi,sha256=Convert.ToHexStringLower(SHA256.HashData(raw))}));
    }
    private static byte[] Expand(string data,string hash)
    {
        using var input=new MemoryStream(Convert.FromBase64String(data));using var gzip=new GZipStream(input,CompressionMode.Decompress);using var output=new MemoryStream();gzip.CopyTo(output);
        byte[] b=output.ToArray();Assert.Equal(hash,Convert.ToHexStringLower(SHA256.HashData(b)));return b;
    }
}
