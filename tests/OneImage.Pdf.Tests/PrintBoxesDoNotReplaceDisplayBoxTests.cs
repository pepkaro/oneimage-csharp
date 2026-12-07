// SPDX-License-Identifier: MIT
// Original ordinary page-boundary controls. ISO 32000 7.7.3.3 and14.11.2.1.
// Supplemental rendering assertions; no upstream/historical/canonical parity credit.
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;
namespace OneImage.Pdf.Tests;
public sealed class PrintBoxesDoNotReplaceDisplayBoxTests
{
    private const string ExplicitPdf = "H4sIAAAAAAACA22SX0vDMBTF3/MpzssetUmaZBVk4F8QFWXuTXyINquR2owkgvrpvenKFGYhpf3de3LPaTO7P788EIdzNsNd9J0fbI/bqxU2tnMHz+FjaG30LqH1adPbL7yEIcfQJybAEZ7f2PExqtXXxqE6s9n2oUN1T9oESQ1LLBbMDW1plHuCbV91RlMyBKpr3yY81kX39EdY/yss9+hIuJ1T3brW29PwiUdOQCoOIfkT7R7DZsSyEEhagjdUWEX/PhbmBrWB0AZNEZz2zrVjwSjIBqLhaIrgJOYRH3EoBUHLFLx0KXzEF0pCBheLkmfIZCxBbZ0tQ7bZ0fNvJPUn0o0buvyKI1nqKUdn3xlHx2i0LEEgDKLDmhUjUpZXyjCSWqJRpWvXYhpQnCJVE+EcWo7bTCKyME2ZzHxGt6aJmvHdBaN1rbHGjuk5tpVhxwQ3+8zUe6yeq1+Wo/W9i2PyB//toMsHCuX/T8clZRvz6EkLzWazi7tL9gOaAbtMpgIAAA==";
    private const string DefaultPdf = "H4sIAAAAAAACA22SX0vDMBTF3/MpzssetUnaZB3IwH8DUVGmb8OHaLMa6ZqRRHB+em+6MoVZSGnOvSfnd9tOHq8WJ+J0yiZ4CK51velwf/OMrWntyav/7BsTnI1oXNx2Zoc336fgu8gEOPzrBzs7Q/G821oUlyaZzrcoHskbIalhifmc2b7JjfLIsO8rLiklQaC4dU3Eqsy+lz/G8l9jvgdLxn1OcW8bZy78F1aSQ0hIWoLXL+QJbjMUphqlhlAaNSf9orO2GQq6gqwhao46G85DGuQZR1VB0NJZXtroP8MbIRPJfJ7B+0QEEdUeYemTSZaef9mrP+x3tm/TO2Yy12MK1mwYR8sompAlJWkEizXLIFLmLc0wKKVEXeWuQ4uuQeNkazUqnEPJ4ZjRRAhjygjzFeyaEhXjhwtaqVJhjYOmpthX+oMmuD7WdHmklUr8aikY19kwTP7kvi1UfkE+f+jxv4jJhDQwVTPJJpPrhwX7AeM3s/qPAgAA";
    private const string FlatPdf = "H4sIAAAAAAACA22Ru27CMABFd3/FXTLS2M4TCWUoLVLVIhBlQwyGmNRVGiPbSNCvr/MQINEMUXJ9j48fwfJlNmJPGQmwMKpSjagxf1vjKCo52ulTUwqjpEWp7LEWF+x144yuLWGg0LtvMpkgXF+OEuFUOFHrCuHSsxbcF1YoCiKbsi3yB6DvhVNvcWAI31VpsYlabnsHRv+C7dtID/aecC5LJZ71GRvqAzbmGKdbhCtp9cnsvcfjRdHaGucxi7jnVtoJJ/33TRjfCT9kU7kv5ON23DojxQ+hqEiOHDwGS2EkDoSl3knbX8aHhCPj4PRWiXOkMXjHdUlOEdNuloHx/kExrORs5MHrEkKvD9IkiRIccM2SDP1Ic80YTR+zNHrIeHbXc0aoWppu25/qVyJpT0e3VzPcpHXCuG5NMYtJELwuZuQPjhIdukECAAA=";
    private const string Oracle = "H4sIAAAAAAACA21TXU/bMBR936+w/OwE201dt3uCwaZK20Cje5gqHtzEpBaJHdnugFX8d+5N2aqiqWmkHJ977tfxnm5Mrrd0QZe318XN+Zer4uL65/fL8x/Lq9vicnl78/X8VyG5VELyGWW07swu2UQXazorZ+WknJytzKazEw6HoiqFKGUp6B2jzeCQNpNMVBV8d662PllI9W25AnIXWleb7iI8odyempiBPuesqjCCKQ1BoGwbgFXFpGZCc6YRztH1qK3YRDExVUxzQH+75CAADiRnQjIJf8H13Qujg2kRF3PJ5gqo0bYueKxvTZ1/KKB6wfE5RILaAReAK4kQPPqIS8ArNoNK1Ql/AviUM6WYrFDr30FFmZaskgi+6QxmsLHYhJxDX8Bsso2UVdA/lIi6cjo90jp7n4veNQ30B4wJaGl8n5Cia7dHFmwMh6Y0vk94OQzHhJrBivTY+QmpDtGPBPhJ9t9M7S6PGriXCtrS7/K89faXhkpCV++1sJojBTZ05MCmUh0GNM3qMRDcIojufGPiM2lcGjrzTMKmc63JuE9GgrfEh9ibzv2xDbnvTCZ18DmGriTX3t5cfibJ9sZnV5PeZtOYbEi9tfVDIiZaknbD0NkepmM6kgOxTy5l51uyCU8k25TTR0hAdkPK0Zr+bDDR5WdSR9u4XIKv0xa6Gp0FA0EbCDDcWqjRXqNd8FPi1NFs4yEs4eBwCTdljdPkY6S8e7N1TjNJF3MBE6aPMfj2E0zhAO7hTroBplgcboXgHEjYOF1wRkPvcoETgI7gUIAdoEQHbgqwROcBU5y/vHx4BXF3A0kLBAAA";
    private static readonly int[][] Shapes = [[8,8,24,16],[160,10,16,12],[12,72,20,16],[148,64,28,24],[80,40,24,12]];

    [Theory]
    [InlineData(true,72)]
    [InlineData(true,144)]
    [InlineData(false,72)]
    [InlineData(false,144)]
    public void DefaultDisplayUsesCropOrMediaDespiteSmallerPrintBoxes(bool explicitCrop, int dpi)
    {
        byte[] pdf=Expand(explicitCrop ? ExplicitPdf : DefaultPdf, explicitCrop ? "52a6cfcf0e5fc1b874bcd4a3230ada986a193c4e7df43660cda04a495dda1ddc" : "4974ce5ee0d295eac45a04e89b2460c01066716bb248c7b13e049f96fe534022");
        byte[] flat=Expand(FlatPdf,"1e8736d329bde6f996264f0a0ff77c47b4ef7941edfd0c3124d4a6ef6172e669");
        using JsonDocument oracle=JsonDocument.Parse(Expand(Oracle,"7bea8b0a7b9dff0147e7896ba2d06cf1c4b76ff73d9147e89ca1cccf402afa9c"));
        JsonElement regions=oracle.RootElement.GetProperty("regions");
        int s=dpi/72, visits=9188*s*s;
        Assert.Equal((0,visits),Score(Model(s,0),s,regions));
        Assert.Equal((1008*s*s,visits),Score(Model(s,1),s,regions));
        Assert.Equal((1600*s*s,visits),Score(Model(s,2),s,regions));
        Assert.Equal((1168*s*s,visits),Score(Model(s,3),s,regions));
        var options=new PdfRenderOptions { Dpi=dpi,FirstPage=0,PageCount=1,Annotations=PdfAnnotationRendering.None };
        // Box is deliberately left at its documented default CropBox.
        var config=new ImageConfiguration().Add(new PdfFormat(options));
        Image image=Image.Load(pdf,new LoadOptions { Configuration=config },TestContext.Current.CancellationToken);
        Image control=Image.Load(flat,new LoadOptions { Configuration=config },TestContext.Current.CancellationToken);
        Assert.Equal(192*s,image.Width);Assert.Equal(96*s,image.Height);
        Assert.Equal(192*s,control.Width);Assert.Equal(96*s,control.Height);
        Assert.Equal((0,visits),Score(image.ToArray<Rgba32>(maxDegree:1,cancellationToken:TestContext.Current.CancellationToken),s,regions));
        Assert.Equal((0,visits),Score(control.ToArray<Rgba32>(maxDegree:1,cancellationToken:TestContext.Current.CancellationToken),s,regions));
        TestContext.Current.TestOutputHelper!.WriteLine($"GRADED explicit={explicitCrop} dpi={dpi} subjectVisits={visits} controlVisits={visits} wrong=0");
    }
    private static Rgba32[] Model(int s,int model)
    {
        int width=192*s,height=96*s;var pixels=new Rgba32[width*height];
        Array.Fill(pixels,new Rgba32(255,255,255,255));
        foreach(int[] r in Shapes)
        {
            int l=r[0],b=r[1],right=l+r[2],top=b+r[3];
            if(model==2){l+=20;b+=12;right+=20;top+=12;}
            if(model==1){l=Math.Max(l,56);b=Math.Max(b,24);right=Math.Min(right,136);top=Math.Min(top,68);}
            if(model==3)continue;
            for(int y=Math.Max(b*s,0);y<Math.Min(top*s,height);y++)
                for(int x=Math.Max(l*s,0);x<Math.Min(right*s,width);x++)
                    pixels[(height-1-y)*width+x]=new Rgba32(0,0,0,255);
        }
        return pixels;
    }
    private static (int Wrong,int Visits) Score(Rgba32[] px,int s,JsonElement regions)
    {
        int width=192*s,height=96*s,wrong=0,visits=0;Assert.Equal(width*height,px.Length);
        foreach(JsonElement r in regions.EnumerateArray())
        {
            int l=r[1].GetInt32(),b=r[2].GetInt32(),w=r[3].GetInt32(),h=r[4].GetInt32();byte g=r[5].GetByte();
            for(int y=b*s;y<(b+h)*s;y++)for(int x=l*s;x<(l+w)*s;x++)
            {
                Rgba32 p=px[(height-1-y)*width+x];visits++;
                if(p.R!=g||p.G!=g||p.B!=g||p.A!=255)wrong++;
            }
        }
        return(wrong,visits);
    }
    private static byte[] Expand(string data,string expected)
    {
        using var input=new MemoryStream(Convert.FromBase64String(data));using var gzip=new GZipStream(input,CompressionMode.Decompress);using var output=new MemoryStream();gzip.CopyTo(output);
        byte[] bytes=output.ToArray();Assert.Equal(expected,Convert.ToHexStringLower(SHA256.HashData(bytes)));return bytes;
    }
}
