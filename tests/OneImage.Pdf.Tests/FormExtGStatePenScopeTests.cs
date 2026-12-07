// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Original PDF corpus contributors
using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using Xunit;

namespace OneImage.Pdf.Tests;

/// <summary>ISO 32000-1 7.8.3, 8.4.5/Table58 and 8.10: Form-local gs names select their own line widths.</summary>
public class FormExtGStatePenScopeTests
{
    private readonly ITestOutputHelper _output;

    public FormExtGStatePenScopeTests(ITestOutputHelper output) => _output = output;

    private const string PdfHash = "1f63c6767b2ffb28d311c86e832bfdf1adc828bffb240fd7d1fb61bed8b03257";
    private const string OracleHash = "c8111e031aa43df81d804e8e70d0bcd496dea357f4ed4c427f26792a9a272831";
    private const string PdfGzip = "H4sIAAAAAAACA8VU3W7aMBi991N8N1x2sR0nJFJVabSl0taqDCZtEuIigMmCIO4cI7G95C76BtuL7LMTSBQj9WbSkGLM8fl+js8XBpO78RV7NySD339+vRIGFNRyS66vIfj840VCcJuZbKdyCCZZLivgSJjCzQ2R5doSuRdQ84KPxbqCeWjpC8yiDqUB1gkMLwbaVUuk1nWCJ7kuspE6wpwiwKMYOBc2n1YvF+CpMpmRCAVTWamDXmEntsDX5+VWrozbv4eozj2CuBEDwf3RPMxcrKVMZAnp6cwe36rSYFcViJ580aqA4FGWufmGraSWURktsz2h8ICcHJ8P+GxhvsCvNXE18op8B3vlFFcugCUUVnvb4p2CT4RFHNgwAUQFaAmbHjuMHXvUYXPHZvEFesr7uVPaSd00ZJkigT0w6jY7mDmuCF1iWpO5EHYfQ1PIXkejt7mYyLP35EEwOyyNQ8ZK7+vVMRhKaTy9YtyV4+jpU2Z0gehJCq6Lvr++fcOufWdjOr6c9Nqke1uMOq2ekPg/C0n+lZChJ6QtFjx+wTloxzp5g4sD1pLTt8i0Qz5quSF2kAg9fyCOojCCDZwxhuPjTsoWi4WHMc48LGSph8X4q48l1ItllHIfE7GPpZ1Yo7NiJ7WTPyt+SqsX/4iUcRZPa6cybZxyhi8tGQzun8fkL50cFS96BQAA";
    private const string OracleGzip = "H4sIAAAAAAACA52YbW/aOhiG/4qVzwnkFQL7VCbONOlsnQbSmVRVRyZxQ06NneMko1XV/77HCVSQN+yorUqCfeWxb+cK+M3AjPECFylnubE0GGfEMI0djp4TwUsWw7njPi3kyYjiMifQ6sH4urn3XNu2LWcJ/0I0n4QTb7rFO0o8D5qGE38S1MdBiP7+pzrl2BPn/MKt31wE6CfJeSki4D6aRpylkj93Tcf34XhP0mRfGEvX9U0jlcXAla2/7n9+s9a/tl8227vt2vqx/m5tPt//WFu25NM0Iiwn0Pbb1y0cM/6b0OIVjr9jIfgRJfl0/VJ82cCoCdSGxKkCi+EDQRGnNM1hOkx4g8LE/Cao4Ii84KhAuIxhLmKU4YRYnNFXgOXFKyXTJI9xvkeYxejX/e4/EhXTz5xysclwRD4ukU8/XrkI5zkR1cR/QoyjMssLQfABcQFFHDJKoLwIQyJphCmC2U8PMBx5aWNpm4YgSR3aw1s9NXfWUyrywoJCS0ytiAuZmoBSoI1nm858Yc5C04V5FckOztkm/Dy+m939U8aIsMosI+IaE3oS43xg3CAwT383YJQfm7D5TB/Gy6KnstGwrspGDBPvYLFdYxa2PmZHoJ5rzGyhgXmCddvI3wlC5QVQde+Mv6Jo5X/BasxxXdFMl9UZfl3XSFZnXdpjbERfUbSyryiN5CuKVvSExVZSYhFbzuyCM6vCdy+yV6XY4QXGDkdzfP+C4/tjOa53MSw4UOOs+qXoBYP3xOqmDr1GPMOADtF4rhqgV3u+FqCjAldxCB1681VuutWA2NxACdCntJvx3ZDZzfRuCOxmeDek5Wv077q+q1R/l5wUk+vVkmJw/UKC6BRu3CEVaRNaEtIltPWjQrizcIJT1iuhhXPjuXzVvc9Ei0DpOdHBaishDPVZfX5ajGZ11DVijB3Wsl19TNtdoaNB6RGYYvTDFtNKflhoWsEPu20xEtVVlfYAu4ynlXqf97RC75UfxK5sjQEDjsQ0NTgO03KhCqb65tznQX8+eDNc9u2TYOAMPg/biLZjYEJUEX3KC3yFRdIGddTiaILasgtCTURbdN5cFdFjOZVghxWnkuuw2VRiHRaaeqrDNlMPtU9l6pn2aUw90l6HQahqt/uAwMYwmvYawWipS41xtSLgwiasaTsc7nXA4vmym+sHpuNAX7+5EuUxP8oNvYfzF1/odmeYTmjL1g/GCo7hz5GfO2fyxEnKdbOFW7eqdghPG4WmL597j4DO4a5MWQIVrautTJ7h/0uCdhRHz9NqixfJCjFLKEEpg6WbcpF/QphSVLKYRBQLufOZvhCawxnJI3G1c0nihJjQMNtjU+5eVr2ZFDyO9uRj5/KYxsXeWLrBDF4LzpJ/DzwGmLF8g8/Yu5TFUJ+VF5iCip7kvbOqpll+V6gHbNS7AeemEc6KEoo4hVFPaZX0ucUTFxYMoFps5vn38f39D//gAWX3FgAA";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    public void PenNameUsesTheActiveFormDictionary(int dpi)
    {
        byte[] pdf = Expand(PdfGzip, PdfHash);
        byte[] oracle = Expand(OracleGzip, OracleHash);
        using JsonDocument model = JsonDocument.Parse(oracle);
        var configuration = new ImageConfiguration().Add(new PdfFormat(new PdfRenderOptions
        {
            Dpi = dpi,
            FirstPage = 0,
            PageCount = 1,
            Annotations = PdfAnnotationRendering.None,
        }));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        int scale = dpi / 72;
        Assert.Equal(256 * scale, image.Width);
        Assert.Equal(224 * scale, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(cancellationToken: TestContext.Current.CancellationToken);
        int visits = 0;
        int[] negativeWrong = new int[3];
        int[][] wrongWidths = [[10, 10, 10, 10], [4, 4, 4, 4], [4, 16, 16, 16]];
        foreach (JsonElement region in model.RootElement.GetProperty("regions").EnumerateArray())
        {
            JsonElement box = region.GetProperty("rect");
            double left = box[0].GetDouble(), bottom = box[1].GetDouble();
            double right = left + box[2].GetDouble(), top = bottom + box[3].GetDouble();
            int x0 = (int)Math.Ceiling(left * scale - 0.5), x1 = (int)Math.Ceiling(right * scale - 0.5);
            int y0 = (int)Math.Ceiling((224 - top) * scale - 0.5), y1 = (int)Math.Ceiling((224 - bottom) * scale - 0.5);
            int expected = region.GetProperty("rgb")[0].GetInt32();
            int wrong = 0;
            for (int y = y0; y < y1; y++)
            {
                for (int x = x0; x < x1; x++)
                {
                    Rgba32 p = pixels[y * image.Width + x];
                    if (p.R != expected || p.G != expected || p.B != expected || p.A != 255) wrong++;
                    double px = (x + 0.5) / scale, py = 224 - (y + 0.5) / scale;
                    for (int n = 0; n < wrongWidths.Length; n++)
                        if (WrongPaint(px, py, wrongWidths[n]) != expected) negativeWrong[n]++;
                    visits++;
                }
            }
            Assert.True(wrong == 0, $"{dpi} DPI {region.GetProperty("id").GetString()}: {wrong} wrong interior pixels");
        }
        foreach (int wrong in negativeWrong) Assert.True(wrong > 0, "A wrong resource-binding model must fail the frozen probes.");
        Assert.Equal(scale * scale * 6096, visits);
        foreach (string name in new[] { "OneImage", "OneImage.Pdf", "OnePdf", "OnePdf.Fonts" })
        {
            Assembly assembly = Assembly.Load(name);
            _output.WriteLine($"LOADED {name} {Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(assembly.Location)))}");
        }
        _output.WriteLine($"SCORED {dpi} {visits} NEGATIVE {string.Join(',', negativeWrong)}");
    }

    private static byte[] Expand(string text, string expectedHash)
    {
        using var input = new MemoryStream(Convert.FromBase64String(text));
        using var gzip = new GZipStream(input, CompressionMode.Decompress);
        using var output = new MemoryStream();
        gzip.CopyTo(output);
        byte[] bytes = output.ToArray();
        Assert.Equal(expectedHash, Convert.ToHexStringLower(SHA256.HashData(bytes)));
        return bytes;
    }

    private static int WrongPaint(double x, double y, int[] widths)
    {
        int[] ys = [180, 136, 92, 48];
        int[] correct = [4, 16, 4, 10];
        for (int i = 0; i < ys.Length; i++)
        {
            if ((x >= 24 && x < 104 && y >= ys[i] - widths[i] / 2.0 && y < ys[i] + widths[i] / 2.0) ||
                (x >= 152 && x < 232 && y >= ys[i] - correct[i] / 2.0 && y < ys[i] + correct[i] / 2.0)) return 0;
        }
        return x >= 244 && x < 250 && y >= 10 && y < 16 ? 0 : 255;
    }
}
