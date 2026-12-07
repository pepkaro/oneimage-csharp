// SPDX-License-Identifier: MIT
// Original MIT opaque-group artwork; ISO32000-1:2008 8.10.1-2 and 11.6.6.
// Row1239 issue16742 narrow association only; no upstream parity.
// Embedded PDF and oracle retain their pre-reference identities.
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

public sealed class OpaqueGroupBBoxTests
{
    private const string PdfHash = "3b1063c54db0a3d5d1842f6d061121e43c9e2d1aff24d05e05aa1fdeceff573a";
    private const string OracleHash = "e18e929d0af69f75cda26a280e37c9558b82ff95519681e2259afc2bc94f9819";
    private const string PdfGzip = "H4sIAAAAAAACA71TTU/jMBC9+1fMpceuY9dpgoQ4lG6rFYvophyQEAc3dbtBbdx1HAT7J/ew/wD+CDNOv9QCFySikRW/vJl58+y0Rv1BW3xLWOv55d9/JiACO7lnp6fAr59WBvi59nph58BHem4qkEjI4OyMmXJKRHmU0PD4RTGt4LZD9DusYuvSg9hL7LyZSKszSG368EszLXTPPsJthIBUEQghqZ6zqzfgzHrtDUI8M5WtXY5KqMHN1eTe5D68DyFuao+gux6GAiWWHjtXoA5GVDulwH+acu5/g+jExKi8M3rJ/gD5hiJASOhIyJfUpm8RmoNIoS0j+pKCMzCDX3v8VG34ow/4Ae4qUBgRJQRcJIpYWyIjwWtFa+nxkckbJ/i4nviADKxbNmtgCOC94GxKlVWKTdHYS+1dgeBGN653ByaTh0Nn6xXsujV7Psa902W1orPNn9BrRPrmochNNuwB/wHe1Ui/gJleVCaUWhstxZ7P5EM7pUgkxTtTd7946k9IfXRmhtyERdsHunGMt2sGW0zgMYYv5Q7D23CICRRwiMmTY0wl6RGWyL163uliYVzwb1z8NZDQn2V9cCBrhtTOB+3pScxare9XA/YKFtcb3EoEAAA=";
    private const string OracleBase64 = "eyJhbm5vdGF0aW9ucyI6ZmFsc2UsImJhY2tncm91bmQiOiJvcGFxdWUtd2hpdGUiLCJjYXNlIjoiSVNPLUdST1VQLU9QQVFVRS1CQk9YLU9WRVJIQU5HLTAxIiwiY29vcmRpbmF0ZXMiOiJQREYgbG93ZXItbGVmdCB4LHksd2lkdGgsaGVpZ2h0OyBzY29yZSBwaXhlbCBjZW50ZXJzIiwiZHBpcyI6WzcyLDE0NF0sImxpY2Vuc2UiOiJNSVQiLCJuZWdhdGl2ZV9tb2RlbHMiOnsiZ3JvdXAtY2xpcC1sZWFrcyI6WyJncm91cC9mb2xsb3dpbmciXSwiaWdub3JlLWdyb3VwLWJib3giOlsiZ3JvdXAvbGVmdCIsImdyb3VwL3JpZ2h0IiwiZ3JvdXAvYmVsb3ciLCJncm91cC9hYm92ZSJdLCJvbWl0LWdyb3VwIjpbImdyb3VwL2NvcmUiXX0sInBhZ2UiOlsyNDAsMTEyXSwicmVnaW9ucyI6W1siZ3JvdXAvY29yZSIsMjYsNTAsMjgsMjAsMF0sWyJncm91cC9sZWZ0IiwxMiw1Miw0LDE2LDI1NV0sWyJncm91cC9yaWdodCIsNjYsNTIsNiwxNiwyNTVdLFsiZ3JvdXAvYmVsb3ciLDMyLDMyLDE2LDYsMjU1XSxbImdyb3VwL2Fib3ZlIiwzMiw4MiwxNiw2LDI1NV0sWyJncm91cC9mb2xsb3dpbmciLDMyLDE0LDgsNCwwXSxbInBsYWluLWZvcm0vY29yZSIsOTgsNTAsMjgsMjAsMF0sWyJwbGFpbi1mb3JtL2xlZnQiLDg0LDUyLDQsMTYsMjU1XSxbInBsYWluLWZvcm0vcmlnaHQiLDEzOCw1Miw2LDE2LDI1NV0sWyJwbGFpbi1mb3JtL2JlbG93IiwxMDQsMzIsMTYsNiwyNTVdLFsicGxhaW4tZm9ybS9hYm92ZSIsMTA0LDgyLDE2LDYsMjU1XSxbInBsYWluLWZvcm0vZm9sbG93aW5nIiwxMDQsMTQsOCw0LDBdLFsiZmxhdC9jb3JlIiwxNzAsNTAsMjgsMjAsMF0sWyJmbGF0L2xlZnQiLDE1Niw1Miw0LDE2LDI1NV0sWyJmbGF0L3JpZ2h0IiwyMTAsNTIsNiwxNiwyNTVdLFsiZmxhdC9iZWxvdyIsMTc2LDMyLDE2LDYsMjU1XSxbImZsYXQvYWJvdmUiLDE3Niw4MiwxNiw2LDI1NV0sWyJmbGF0L2ZvbGxvd2luZyIsMTc2LDE0LDgsNCwwXSxbInBhcGVyIiw0LDEwNCwyMzIsNCwyNTVdXSwidG9sZXJhbmNlIjowfQo=";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void OpaqueGroupClipsOverhangingPaintAndRestoresCallerClip(int dpi)
    {
        byte[] pdf = Inflate(PdfGzip);
        Assert.Equal(1098, pdf.Length);
        Assert.Equal(PdfHash, Hash(pdf));
        byte[] oracleBytes = Convert.FromBase64String(OracleBase64);
        Assert.Equal(OracleHash, Hash(oracleBytes));
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal(19, regions.GetArrayLength());
        int scale = dpi / 72, width = 240 * scale, height = 112 * scale;
        int visits = 3760 * scale * scale;
        var flat = new Rgba32[width * height];
        Array.Fill(flat, new Rgba32(255, 255, 255, 255));
        foreach (int x in new[] { 12, 84, 156 })
        {
            Paint(flat, width, height, scale, x + 8, 44, x + 48, 76);
            Paint(flat, width, height, scale, x + 18, 12, x + 30, 20);
        }
        Assert.Equal((0, visits), Score(flat, width, height, scale, regions));

        // Each independent wrong-output model fails the original frozen probes.
        var ignoredBounds = (Rgba32[])flat.Clone();
        Paint(ignoredBounds, width, height, scale, 4, 24, 76, 96);
        Assert.Equal((352 * scale * scale, visits), Score(ignoredBounds, width, height, scale, regions));
        var leakedClip = (Rgba32[])flat.Clone();
        Paint(leakedClip, width, height, scale, 30, 12, 42, 20, 255);
        Assert.Equal((32 * scale * scale, visits), Score(leakedClip, width, height, scale, regions));
        var omittedGroup = (Rgba32[])flat.Clone();
        Paint(omittedGroup, width, height, scale, 20, 44, 60, 76, 255);
        Assert.Equal((560 * scale * scale, visits), Score(omittedGroup, width, height, scale, regions));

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
            int right = (region[1].GetInt32() + region[3].GetInt32()) * scale;
            int top = (region[2].GetInt32() + region[4].GetInt32()) * scale;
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

    private static void Paint(Rgba32[] pixels, int width, int height, int scale, int left, int bottom, int right, int top, byte value = 0)
    {
        for (int y = bottom * scale; y < top * scale; y++)
        {
            for (int x = left * scale; x < right * scale; x++)
            {
                pixels[((height - 1 - y) * width) + x] = new Rgba32(value, value, value, 255);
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
