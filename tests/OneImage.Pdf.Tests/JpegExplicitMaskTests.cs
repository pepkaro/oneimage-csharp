// SPDX-License-Identifier: MIT
// Original MIT artwork; ISO 32000-1:2008 8.9.6.2-3, 7.4.5 and 8.9.5.
// Local row745 issue4890 masked-JPEG association only; no exact upstream parity.
// The original PDF and pre-reference oracle are embedded unchanged.
// One DPI theory row includes the independent omitted-mask oracle self-check.
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

public sealed class JpegExplicitMaskTests
{
    private const string PdfHash = "f1f1dc7f707945f9faa6e8f2d92d1f96109a152ea427e7fac0c61199bac6a017";
    private const string OracleHash = "df33efa485ef44ef2d55d7f3d7f1fa1e5fd62749ac8321e6a37583383cafab96";
    private const string PdfGzip = "H4sIAAAAAAACA+1VSXDTVhiW4yWOwkyhLF0u/VvqtjADlmTJljsMDLHjkEAmwUmAwnCQ7RdHQZbCk0wTZhiGtcutLbSlt9LS7daFtnBip3CjhZblwtb9wtINDnX/JzvBRLkxQ3vo/6Tn53953//97z29SHc6M0ecm+Aj0EX1om5qBnS290JJs9eQAuQ0mxi6SaCju7UN8pbpUMvgRRDAyg3y8+ZBtHdkiEA0pTmaYRUh2q0ViQ0SOmRh/nyemAXmKHkCqn7RxXrBhlUx5r4aZ7HKpgNiXWBswkDWU4KuVZxoJynoWos1DKsEVEiCAKqK02WJbZVpHnFY+Iqu3CDJO+64A5RqZBbi1UEfqLWc2YOZmA4C2CCPYyLfSQiiS4hZdAZATAjMw3Yo0UpYHNZoEe7kApRAP78WZMFV4o8Kkgz5EsskbcHSu2xKfNSY9RpFRRq19lWtVRPiiYIMsoyQ7GGIIKKndJdGrTU3IcaplnSNneIp92jVoj3lnONq2kvuCizXC0hdhegiohcHHDZq0R27m9CUVRqyTLY8KiukYdGeIS2PIWmyTs+TNqqN4CxYXzpkGZqDmWiGjeaMbqAO3VK9aZK3CqjqxF0IieoK1Yodi8Xqil05W7nITe7ItGc4n4/jfNi4ygUuxTX4mLC+gUnAz/pgIOAPhIKhkPs2NoXxbQyFws3hJp4JjiY185PYn8oBrjnMYfP5pnCVI9xjOHnQnRMRquJr8AeCoUaMbUaHvZMR0+9HpCDCoHUD2rnAlOCDj4sLQ1OXao1PrJ0mbXrl7fDMlo8PTs+euvZkLEc3N/EzHnr4kUcjTz39zKzZshJPqMlnU+nWTNui9o6e3r5ly1c8tzJfIP3FAX3Qdsrrnh8eWb9l67btL7z40suvvrZj5+tvvLnrrd3vvLvnvfc/+PCjTz79bO/nX3y5b/+hw0eOHjv+1YmTX39z+sy33509d/7S5StXv//hx59+/uX6jZu//f7Hn3/dul05z/hx3ALu742/Vs5590P839wPEyx+XK5be+4exUs3cU90XYubtEPLZAL6IqPsbmz8TomrJyRdI6rW8XwA5RqKN1/1P3Zc/z+i9/+IDlPSj3dAkhfGBOKKElPwaz+mU/AedS3mmE4UJK9OSXp0MbxVxusUKT5eJwqKx0+Ukh5cUY7XYThU0w1C3Q3co68nkMRLz7LYUaldu7ajUcflKCZVhY9EWrsy/D+tiWe8tQgAAA==";
    private const string OracleBase64 = "eyJhbm5vdGF0aW9ucyI6ZmFsc2UsImJhY2tncm91bmQiOiJvcGFxdWUtd2hpdGUiLCJjYXNlIjoiSVNPLUpQRUctRVhQTElDSVQtTUFTSy0wMSIsImRwaXMiOls3MiwxNDRdLCJwYWdlIjpbMjAwLDg4XSwicmVnaW9ucyI6W1sianBlZy1tYXNrL3VwcGVyLWxlZnQiLDExLDQ3LDI1LDYxLDBdLFsianBlZy1tYXNrL3VwcGVyLXJpZ2h0IiwzMSw0Nyw0NSw2MSwyNTVdLFsianBlZy1tYXNrL2xvd2VyLWxlZnQiLDExLDI3LDI1LDQxLDI1NV0sWyJqcGVnLW1hc2svbG93ZXItcmlnaHQiLDMxLDI3LDQ1LDQxLDBdLFsianBlZy1tYXNrL2d1YXJkLWxlZnQiLDMsMjcsNSw2MSwyNTVdLFsianBlZy1tYXNrL2d1YXJkLXJpZ2h0Iiw1MSwyNyw1Myw2MSwyNTVdLFsianBlZy1tYXNrL2d1YXJkLWFib3ZlIiwxMSw2Nyw0NSw2OSwyNTVdLFsianBlZy1tYXNrL2d1YXJkLWJlbG93IiwxMSwxOSw0NSwyMSwyNTVdLFsicmF3LW1hc2svdXBwZXItbGVmdCIsNTksNDcsNzMsNjEsMF0sWyJyYXctbWFzay91cHBlci1yaWdodCIsNzksNDcsOTMsNjEsMjU1XSxbInJhdy1tYXNrL2xvd2VyLWxlZnQiLDU5LDI3LDczLDQxLDI1NV0sWyJyYXctbWFzay9sb3dlci1yaWdodCIsNzksMjcsOTMsNDEsMF0sWyJyYXctbWFzay9ndWFyZC1sZWZ0Iiw1MSwyNyw1Myw2MSwyNTVdLFsicmF3LW1hc2svZ3VhcmQtcmlnaHQiLDk5LDI3LDEwMSw2MSwyNTVdLFsicmF3LW1hc2svZ3VhcmQtYWJvdmUiLDU5LDY3LDkzLDY5LDI1NV0sWyJyYXctbWFzay9ndWFyZC1iZWxvdyIsNTksMTksOTMsMjEsMjU1XSxbImZsYXQvdXBwZXItbGVmdCIsMTA3LDQ3LDEyMSw2MSwwXSxbImZsYXQvdXBwZXItcmlnaHQiLDEyNyw0NywxNDEsNjEsMjU1XSxbImZsYXQvbG93ZXItbGVmdCIsMTA3LDI3LDEyMSw0MSwyNTVdLFsiZmxhdC9sb3dlci1yaWdodCIsMTI3LDI3LDE0MSw0MSwwXSxbImZsYXQvZ3VhcmQtbGVmdCIsOTksMjcsMTAxLDYxLDI1NV0sWyJmbGF0L2d1YXJkLXJpZ2h0IiwxNDcsMjcsMTQ5LDYxLDI1NV0sWyJmbGF0L2d1YXJkLWFib3ZlIiwxMDcsNjcsMTQxLDY5LDI1NV0sWyJmbGF0L2d1YXJkLWJlbG93IiwxMDcsMTksMTQxLDIxLDI1NV0sWyJqcGVnLXVubWFza2VkL3VwcGVyLWxlZnQiLDE1NSw0NywxNjksNjEsMF0sWyJqcGVnLXVubWFza2VkL3VwcGVyLXJpZ2h0IiwxNzUsNDcsMTg5LDYxLDBdLFsianBlZy11bm1hc2tlZC9sb3dlci1sZWZ0IiwxNTUsMjcsMTY5LDQxLDBdLFsianBlZy11bm1hc2tlZC9sb3dlci1yaWdodCIsMTc1LDI3LDE4OSw0MSwwXSxbImpwZWctdW5tYXNrZWQvZ3VhcmQtbGVmdCIsMTQ3LDI3LDE0OSw2MSwyNTVdLFsianBlZy11bm1hc2tlZC9ndWFyZC1yaWdodCIsMTk1LDI3LDE5Nyw2MSwyNTVdLFsianBlZy11bm1hc2tlZC9ndWFyZC1hYm92ZSIsMTU1LDY3LDE4OSw2OSwyNTVdLFsianBlZy11bm1hc2tlZC9ndWFyZC1iZWxvdyIsMTU1LDE5LDE4OSwyMSwyNTVdLFsiZm9sbG93aW5nLW1hcmtlciIsMTAsMTAsMTQsMTQsMF0sWyJwYXBlciIsMSwxLDQsNCwyNTVdXSwic2FtcGxlX2NvdW50cyI6WzQyNDksMTY5OTZdLCJ0b2xlcmFuY2UiOjAsIndyb25nX21vZGVsIjoib21pdCBvbmx5IEpQRUcgTWFzazogdXBwZXItcmlnaHQgYW5kIGxvd2VyLWxlZnQgYmVjb21lIGJsYWNrIiwid3JvbmdfbW9kZWxfY291bnRzIjpbMzkyLDE1NjhdfQ==";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void ExplicitMaskPreservesTheFrozenJpegInteriors(int dpi)
    {
        byte[] pdf = Inflate(PdfGzip);
        Assert.Equal(2229, pdf.Length);
        Assert.Equal(PdfHash, Hash(pdf));
        byte[] oracleBytes = Convert.FromBase64String(OracleBase64);
        Assert.Equal(OracleHash, Hash(oracleBytes));
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal(34, regions.GetArrayLength());
        int scale = dpi / 72, width = 200 * scale, height = 88 * scale;
        int visits = 4249 * scale * scale, negative = 392 * scale * scale;

        // Independent flat geometry, not obtained by decoding the mask.
        var flat = new Rgba32[width * height];
        Array.Fill(flat, new Rgba32(255, 255, 255, 255));
        foreach (int x in new[] { 8, 56, 104 })
        {
            PaintBlack(flat, width, height, scale, x, 44, x + 20, 64);
            PaintBlack(flat, width, height, scale, x + 20, 24, x + 40, 44);
        }
        PaintBlack(flat, width, height, scale, 152, 24, 192, 64);
        PaintBlack(flat, width, height, scale, 8, 8, 16, 16);
        Assert.Equal((0, visits), Score(flat, width, height, scale, regions));

        // The hypothesized omitted-mask output must fail the unchanged oracle.
        var omitted = (Rgba32[])flat.Clone();
        PaintBlack(omitted, width, height, scale, 8, 24, 48, 64);
        Assert.Equal((negative, visits), Score(omitted, width, height, scale, regions));

        var options = new PdfRenderOptions { Dpi = dpi, FirstPage = 0, PageCount = 1 };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(width, image.Width);
        Assert.Equal(height, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        Assert.Equal((0, visits), Score(pixels, width, height, scale, regions));

        foreach (string assemblyName in new[] { "OneImage", "OneImage.Pdf", "OnePdf", "OnePdf.Fonts" })
        {
            System.Reflection.Assembly assembly = System.Reflection.Assembly.Load(assemblyName);
            string loadedHash = Hash(File.ReadAllBytes(assembly.Location));
            TestContext.Current.TestOutputHelper!.WriteLine($"LOADED {assemblyName} {loadedHash}");
        }

    }

    private static (int Wrong, int Visits) Score(Rgba32[] pixels, int width, int height, int scale, JsonElement regions)
    {
        Assert.Equal(width * height, pixels.Length);
        int wrong = 0, visits = 0;
        foreach (JsonElement region in regions.EnumerateArray())
        {
            int left = region[1].GetInt32() * scale, bottom = region[2].GetInt32() * scale;
            int right = region[3].GetInt32() * scale, top = region[4].GetInt32() * scale;
            byte expected = region[5].GetByte();
            for (int y = bottom; y < top; y++)
            {
                for (int x = left; x < right; x++)
                {
                    Rgba32 p = pixels[((height - 1 - y) * width) + x];
                    visits++;
                    if (p.R != expected || p.G != expected || p.B != expected || p.A != 255)
                    {
                        wrong++;
                    }
                }
            }
        }
        return (wrong, visits);
    }

    private static void PaintBlack(Rgba32[] pixels, int width, int height, int scale, int left, int bottom, int right, int top)
    {
        for (int y = bottom * scale; y < top * scale; y++)
        {
            for (int x = left * scale; x < right * scale; x++)
            {
                pixels[((height - 1 - y) * width) + x] = new Rgba32(0, 0, 0, 255);
            }
        }
    }

    private static byte[] Inflate(string encoded)
    {
        using var input = new MemoryStream(Convert.FromBase64String(encoded));
        using var gzip = new GZipStream(input, CompressionMode.Decompress);
        using var output = new MemoryStream();
        gzip.CopyTo(output);
        return output.ToArray();
    }

    private static string Hash(byte[] bytes) => Convert.ToHexStringLower(SHA256.HashData(bytes));
}
