// SPDX-License-Identifier: MIT
// Original stock RGB JPEG, unedited ordinary Adobe APP14 transform0 marker.
// ISO32000-1:2008 7.4.8 Table13: marker overrides explicit ColorTransform1.
// Independent raw/flat controls and dictionary-first/omitted-image wrong models.
// Broad PDF.js row864 APP14 association only; no exact upstream parity.
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

public sealed class App14PrecedenceTests
{
    private const string PdfHash = "a0eabb5388f4233f9f75b945a05710fe0ad249872f89a4ca284aabbbe749f009";
    private const string OracleHash = "3fc2f0644a88cec3ebae5fa8525f8915d15ebf5d5c3e1624c473f56d1fb9aee9";
    private const string PdfGzip = "H4sIAAAAAAACA+1WW3ATVRg+bS5Ntx2HgCLw4gGNoDOavWQ3KcPgNEkbCjINabDVDg/bzUm6JdlNz25py4zjeEV5U/GCb+IF9IXhLryAWq9veIX6BCgFnGG4a3kg/GeTXmh4B2b4T/bsOf//nf8+exJIxlufEp4OcwHcTvWcbqh5vLotjS3b1NbjlcmWBG5OJoUQLlKikQwxNMIJmMdmTx+3bBkOpoeLBAdjqq3mzRwOJtUcsbAIgBRevpwjRoYBxaoDZVxwlZ6xcLfE4OtAizlg2FiYdlC67UE2UwLQsp3gapLR1ag5hLt5YIg8j5sUUJciljlANbDDjne19/QRzXbWMdPI5nXYyGUFzTlKCFbKm5Q6iMOVANiPoW2wZuHQjLBCU97h4LPEyNm9WFBkhrBsStQCZIoNmsNTjmFKcJbrxyHeYcIrgiURa4VpbsVNvOYWiKxMYMquVgEEPjSBYP478rIQjAuyyIQhB8nMg8nycHxh4VT8rQQmV6V9InvBjoEe2+G0FZxKdOoZiDqCgyuInuu12Sqq21aS0JhZKJoGK1OEhZY3aUdR1eBInGzQNZJKREEJZJYWzbxqgyNq3gJpq54HHqBi6TjRzIxzgL2h5gWrUj5QlqaqYWVNWnAaZjL/UigyLf+lY6Xz6IFmCIqgDGJU+gvFUG0NIzbXMnK72Oxxu11ur8frdZ66eh88dV6vr8FXzzGCVWMD18g2pSPI70MwXCk/SvhR1I9KI+gRhGo8juYaVKGaWpfb460DDQ0A2DcLLLtcYM8DxkD6IsiR2++ZvVBo9s5Zo9Yt6n9QfPntj32PRnd9/VDq6IXHpB76Sj039+F58xcEHl+85IknQ7ISjjQtjcVbWhMr2lZ2pNc+19n1/AtahmRzvXqfZQ9sGBwa3vjqa6+/senNtza/8+6W997/4MOtH2375NPPPt++44svd+/Zu2//ga8OHvrm25Hvvv/hx59+/uXX337/489jx0dPnDz19z+nx86cPXfx0uUrV6/99//49dIoanSlUAJFEXoG3Xjp3/ES2jl243DpeHXbKPdU2/D32+buaJvwHWybia92kzit/Ogep+oUD1GShfsgwvGThBVZlmS4CyZ5cEuUJcYkT+CFap4cqeJJglLFkyVpJk8QYDeTpyjhKZ5NVT1PqNMLHfpGwqqZMk32r6By91q2Sm0nHpEXRS4QaGlv5W4C/diZmsYIAAA=";
    private const string OracleBase64 = "eyJhbm5vdGF0aW9ucyI6ZmFsc2UsImJhY2tncm91bmQiOiJvcGFxdWUtd2hpdGUiLCJjYXNlIjoiSVNPLURDVC1BUFAxNC1QUkVDRURFTkNFLTAxIiwiY2xhdXNlIjoiSVNPIDMyMDAwLTE6MjAwOCA3LjQuOCBUYWJsZSAxMyIsImRwaXMiOls3MiwxNDRdLCJvbWl0dGVkX3N1YmplY3RfY291bnRzIjpbMTAyNCw0MDk2XSwicGFnZSI6WzIwMCw5Nl0sInJlZ2lvbnMiOltbImNvbmZsaWN0L2NvcmUiLDEyLDM2LDQ0LDY4LDBdLFsiY29uZmxpY3QvbGVmdCIsMywzNiw1LDY4LDI1NV0sWyJjb25mbGljdC9yaWdodCIsNTEsMzYsNTMsNjgsMjU1XSxbImNvbmZsaWN0L2Fib3ZlIiwxMiw3Niw0NCw3OCwyNTVdLFsiY29uZmxpY3QvYmVsb3ciLDEyLDI2LDQ0LDI4LDI1NV0sWyJhZ3JlZS9jb3JlIiw2MCwzNiw5Miw2OCwwXSxbImFncmVlL2xlZnQiLDUxLDM2LDUzLDY4LDI1NV0sWyJhZ3JlZS9yaWdodCIsOTksMzYsMTAxLDY4LDI1NV0sWyJhZ3JlZS9hYm92ZSIsNjAsNzYsOTIsNzgsMjU1XSxbImFncmVlL2JlbG93Iiw2MCwyNiw5MiwyOCwyNTVdLFsicmF3L2NvcmUiLDEwOCwzNiwxNDAsNjgsMF0sWyJyYXcvbGVmdCIsOTksMzYsMTAxLDY4LDI1NV0sWyJyYXcvcmlnaHQiLDE0NywzNiwxNDksNjgsMjU1XSxbInJhdy9hYm92ZSIsMTA4LDc2LDE0MCw3OCwyNTVdLFsicmF3L2JlbG93IiwxMDgsMjYsMTQwLDI4LDI1NV0sWyJmbGF0L2NvcmUiLDE1NiwzNiwxODgsNjgsMF0sWyJmbGF0L2xlZnQiLDE0NywzNiwxNDksNjgsMjU1XSxbImZsYXQvcmlnaHQiLDE5NSwzNiwxOTcsNjgsMjU1XSxbImZsYXQvYWJvdmUiLDE1Niw3NiwxODgsNzgsMjU1XSxbImZsYXQvYmVsb3ciLDE1NiwyNiwxODgsMjgsMjU1XSxbImZvbGxvd2luZy1tYXJrZXIiLDEwLDEwLDE0LDE0LDBdLFsicGFwZXIiLDEsMSw0LDQsMjU1XV0sInNhbXBsZV9jb3VudHMiOls1MTQ1LDIwNTgwXSwidG9sZXJhbmNlIjowLCJ1bmlxdWVfcGl4ZWxzIjpbNDk1MywxOTgxMl0sIndyb25nX2RpY3Rpb25hcnlfZmlyc3RfY291bnRzIjpbMTAyNCw0MDk2XSwid3JvbmdfZGljdGlvbmFyeV9maXJzdF9yZ2IiOlswLDEzNSwwXX0=";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void AdobeMarkerOverridesTheOpposingDictionary(int dpi)
    {
        byte[] pdf = Inflate(PdfGzip);
        Assert.Equal(2246, pdf.Length);
        Assert.Equal(PdfHash, Hash(pdf));
        byte[] oracleBytes = Convert.FromBase64String(OracleBase64);
        Assert.Equal(OracleHash, Hash(oracleBytes));
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        JsonElement regions = oracle.RootElement.GetProperty("regions");
        Assert.Equal(22, regions.GetArrayLength());
        int scale = dpi / 72, width = 200 * scale, height = 96 * scale;
        int visits = 5145 * scale * scale, negative = 1024 * scale * scale;

        var flat = new Rgba32[width * height];
        Array.Fill(flat, new Rgba32(255, 255, 255, 255));
        foreach (int x in new[] { 8, 56, 104, 152 })
        {
            Paint(flat, width, height, scale, x, 32, x + 40, 72, new Rgba32(0, 0, 0, 255));
        }
        Paint(flat, width, height, scale, 8, 8, 16, 16, new Rgba32(0, 0, 0, 255));
        Assert.Equal((0, visits), Score(flat, width, height, scale, regions));

        // Wrong YCbCr conversion of the stock RGB zero sample: clipped RGB(0,135,0).
        int wrongGreen = Math.Clamp((int)Math.Round((0.344136 + 0.714136) * 128), 0, 255);
        Assert.Equal(135, wrongGreen);
        var dictionaryFirst = (Rgba32[])flat.Clone();
        Paint(dictionaryFirst, width, height, scale, 8, 32, 48, 72, new Rgba32(0, (byte)wrongGreen, 0, 255));
        Assert.Equal((negative, visits), Score(dictionaryFirst, width, height, scale, regions));
        var omitted = (Rgba32[])flat.Clone();
        Paint(omitted, width, height, scale, 8, 32, 48, 72, new Rgba32(255, 255, 255, 255));
        Assert.Equal((negative, visits), Score(omitted, width, height, scale, regions));

        var options = new PdfRenderOptions { Dpi = dpi, FirstPage = 0, PageCount = 1 };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(width, image.Width);
        Assert.Equal(height, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        Assert.Equal((0, visits), Score(pixels, width, height, scale, regions));
        foreach (string name in new[] { "OneImage", "OneImage.Pdf", "OnePdf", "OnePdf.Fonts" })
        {
            System.Reflection.Assembly assembly = System.Reflection.Assembly.Load(name);
            TestContext.Current.TestOutputHelper!.WriteLine($"LOADED {name} {Hash(File.ReadAllBytes(assembly.Location))}");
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

    private static void Paint(Rgba32[] pixels, int width, int height, int scale, int left, int bottom, int right, int top, Rgba32 color)
    {
        for (int y = bottom * scale; y < top * scale; y++)
        {
            for (int x = left * scale; x < right * scale; x++)
            {
                pixels[((height - 1 - y) * width) + x] = color;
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
