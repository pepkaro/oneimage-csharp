// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text.Json;
using OneImage;
using OneImage.Pdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// A quarter-turn appearance Matrix precedes fitting to a nonsquare annotation rectangle.
// Original MIT PDF with independently specified interior guards and vector controls.
public sealed class AnnotationQuarterTurnAppearanceFitTests
{
    private const string Pdf = "JVBERi0xLjcKJeLjz9MKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9Db3VudCAxIC9LaWRzIFszIDAgUl0gPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAzNzYgMTI4XSAvQ3JvcEJveCBbMCAwIDM3NiAxMjhdIC9SZXNvdXJjZXMgPDwgPj4gL0NvbnRlbnRzIDQgMCBSIC9Bbm5vdHMgWzcgMCBSIDggMCBSXSA+PgplbmRvYmoKNCAwIG9iago8PCAgL0xlbmd0aCAxMzcgPj4Kc3RyZWFtCjEgMSAwIHJnIDIwIDIwIDg4IDU2IHJlIGYKMSAxIDAgcmcgMTQwIDIwIDg4IDU2IHJlIGYKMSAxIDAgcmcgMjYwIDIwIDg4IDU2IHJlIGYKMCBnIDI2NCAyNCA4MCAxMiByZSBmIDMyNCAyNCAyMCA0OCByZSBmCjM2MCAxMTIgOCA2IHJlIGYKCmVuZHN0cmVhbQplbmRvYmoKNSAwIG9iago8PCAvVHlwZSAvWE9iamVjdCAvU3VidHlwZSAvRm9ybSAvQkJveCBbMTAgMjAgNTAgNDBdIC9NYXRyaXggWzAgMSAtMSAwIDAgMF0gL1Jlc291cmNlcyA8PCA+PiAvTGVuZ3RoIDM3ID4+CnN0cmVhbQowIGcgMTAgMjAgMTAgMjAgcmUgZiAxMCAyMCA0MCA1IHJlIGYKCmVuZHN0cmVhbQplbmRvYmoKNiAwIG9iago8PCAvVHlwZSAvWE9iamVjdCAvU3VidHlwZSAvRm9ybSAvQkJveCBbMCAwIDgwIDQ4XSAvTWF0cml4IFsxIDAgMCAxIDAgMF0gL1Jlc291cmNlcyA8PCA+PiAvTGVuZ3RoIDM1ID4+CnN0cmVhbQowIGcgMCAwIDgwIDEyIHJlIGYgNjAgMCAyMCA0OCByZSBmCgplbmRzdHJlYW0KZW5kb2JqCjcgMCBvYmoKPDwgL1R5cGUgL0Fubm90IC9TdWJ0eXBlIC9TdGFtcCAvUmVjdCBbMjQgMjQgMTA0IDcyXSAvRiA0IC9BUCA8PCAvTiA1IDAgUiA+PiAvQm9yZGVyIFswIDAgMF0gPj4KZW5kb2JqCjggMCBvYmoKPDwgL1R5cGUgL0Fubm90IC9TdWJ0eXBlIC9TdGFtcCAvUmVjdCBbMTQ0IDI0IDIyNCA3Ml0gL0YgNCAvQVAgPDwgL04gNiAwIFIgPj4gL0JvcmRlciBbMCAwIDBdID4+CmVuZG9iagp4cmVmCjAgOQowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwMTUgMDAwMDAgbiAKMDAwMDAwMDA2NCAwMDAwMCBuIAowMDAwMDAwMTIxIDAwMDAwIG4gCjAwMDAwMDAyNzAgMDAwMDAgbiAKMDAwMDAwMDQ1OSAwMDAwMCBuIAowMDAwMDAwNjM2IDAwMDAwIG4gCjAwMDAwMDA4MDggMDAwMDAgbiAKMDAwMDAwMDkxOSAwMDAwMCBuIAp0cmFpbGVyCjw8IC9TaXplIDkgL1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjEwMzEKJSVFT0YK";
    private const string Oracle = "ewogICJpZCI6ICJJU08tQU5OT1RBVElPTi1BUC1RVUFSVEVSVFVSTi1GSVQtMDEiLAogICJsaWNlbnNlIjogIk1JVCIsCiAgIndpZHRoIjogMzc2LAogICJoZWlnaHQiOiAxMjgsCiAgImRwaXMiOiBbCiAgICA3MiwKICAgIDE0NAogIF0sCiAgInRvbGVyYW5jZSI6IDAsCiAgImNvb3JkaW5hdGVzIjogIlBERiBib3R0b20tbGVmdDsgaGFsZi1vcGVuIGludGVnZXIgZ3VhcmRzIGluc2V0IGZyb20gYWxsIGVkZ2VzIiwKICAicmVnaW9ucyI6IFsKICAgIHsKICAgICAgIm5hbWUiOiAicXVhcnRlcnR1cm4tQVAvYm90dG9tLWluayIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI4LAogICAgICAgIDI4LAogICAgICAgIDcyLAogICAgICAgIDQKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJxdWFydGVydHVybi1BUC9yaWdodC1pbmsiLAogICAgICAicmVjdCI6IFsKICAgICAgICA4OCwKICAgICAgICA0MCwKICAgICAgICAxMiwKICAgICAgICAyOAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInF1YXJ0ZXJ0dXJuLUFQL29wZW4taW50ZXJpb3IiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyOCwKICAgICAgICA0MiwKICAgICAgICA0OCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJxdWFydGVydHVybi1BUC90b3AtZnJhbWUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyOCwKICAgICAgICA3NCwKICAgICAgICA3MiwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInF1YXJ0ZXJ0dXJuLUFQL2xlZnQtZnJhbWUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyMSwKICAgICAgICAyOCwKICAgICAgICAyLAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogInF1YXJ0ZXJ0dXJuLUFQL3JpZ2h0LWZyYW1lIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTA1LAogICAgICAgIDI4LAogICAgICAgIDIsCiAgICAgICAgNDAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAicXVhcnRlcnR1cm4tQVAvcGFwZXItbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEyLAogICAgICAgIDI4LAogICAgICAgIDQsCiAgICAgICAgNDAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDI1NQogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJpZGVudGl0eS1BUC1jb250cm9sL2JvdHRvbS1pbmsiLAogICAgICAicmVjdCI6IFsKICAgICAgICAxNDgsCiAgICAgICAgMjgsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImlkZW50aXR5LUFQLWNvbnRyb2wvcmlnaHQtaW5rIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjA4LAogICAgICAgIDQwLAogICAgICAgIDEyLAogICAgICAgIDI4CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMCwKICAgICAgICAwLAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaWRlbnRpdHktQVAtY29udHJvbC9vcGVuLWludGVyaW9yIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQ4LAogICAgICAgIDQyLAogICAgICAgIDQ4LAogICAgICAgIDI0CiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImlkZW50aXR5LUFQLWNvbnRyb2wvdG9wLWZyYW1lIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQ4LAogICAgICAgIDc0LAogICAgICAgIDcyLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaWRlbnRpdHktQVAtY29udHJvbC9sZWZ0LWZyYW1lIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMTQxLAogICAgICAgIDI4LAogICAgICAgIDIsCiAgICAgICAgNDAKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiaWRlbnRpdHktQVAtY29udHJvbC9yaWdodC1mcmFtZSIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDIyNSwKICAgICAgICAyOCwKICAgICAgICAyLAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImlkZW50aXR5LUFQLWNvbnRyb2wvcGFwZXItbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDEzMiwKICAgICAgICAyOCwKICAgICAgICA0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1jb250cm9sL2JvdHRvbS1pbmsiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNjgsCiAgICAgICAgMjgsCiAgICAgICAgNzIsCiAgICAgICAgNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogImZsYXQtY29udHJvbC9yaWdodC1pbmsiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzMjgsCiAgICAgICAgNDAsCiAgICAgICAgMTIsCiAgICAgICAgMjgKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAwLAogICAgICAgIDAsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWNvbnRyb2wvb3Blbi1pbnRlcmlvciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI2OCwKICAgICAgICA0MiwKICAgICAgICA0OCwKICAgICAgICAyNAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWNvbnRyb2wvdG9wLWZyYW1lIiwKICAgICAgInJlY3QiOiBbCiAgICAgICAgMjY4LAogICAgICAgIDc0LAogICAgICAgIDcyLAogICAgICAgIDIKICAgICAgXSwKICAgICAgInJnYiI6IFsKICAgICAgICAyNTUsCiAgICAgICAgMjU1LAogICAgICAgIDAKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAiZmxhdC1jb250cm9sL2xlZnQtZnJhbWUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAyNjEsCiAgICAgICAgMjgsCiAgICAgICAgMiwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWNvbnRyb2wvcmlnaHQtZnJhbWUiLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNDUsCiAgICAgICAgMjgsCiAgICAgICAgMiwKICAgICAgICA0MAogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDI1NSwKICAgICAgICAyNTUsCiAgICAgICAgMAogICAgICBdCiAgICB9LAogICAgewogICAgICAibmFtZSI6ICJmbGF0LWNvbnRyb2wvcGFwZXItbGVmdCIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDI1MiwKICAgICAgICAyOCwKICAgICAgICA0LAogICAgICAgIDQwCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfSwKICAgIHsKICAgICAgIm5hbWUiOiAib3JpZW50YXRpb24iLAogICAgICAicmVjdCI6IFsKICAgICAgICAzNjIsCiAgICAgICAgMTE0LAogICAgICAgIDQsCiAgICAgICAgMgogICAgICBdLAogICAgICAicmdiIjogWwogICAgICAgIDAsCiAgICAgICAgMCwKICAgICAgICAwCiAgICAgIF0KICAgIH0sCiAgICB7CiAgICAgICJuYW1lIjogIm1hcmtlci1wYXBlciIsCiAgICAgICJyZWN0IjogWwogICAgICAgIDM0MCwKICAgICAgICAxMTQsCiAgICAgICAgOCwKICAgICAgICAyCiAgICAgIF0sCiAgICAgICJyZ2IiOiBbCiAgICAgICAgMjU1LAogICAgICAgIDI1NSwKICAgICAgICAyNTUKICAgICAgXQogICAgfQogIF0KfQo=";

    [Theory]
    [InlineData(72)]
    [InlineData(144)]
    [Trait("Section", "12.5.5")]
    public void AppearanceMatrixRotationPrecedesRectangleFitting(int dpi)
    {
        byte[] pdf = Decode(Pdf, "2c174bc43a0e08ef19bb409e345e3148df1ba275aee44882dacc59be687bcc0b");
        byte[] oracleBytes = Decode(Oracle, "1810c7c3a8e42180ac49110c5c54a0301508b1ab8705dd90bf65a467bd4e3a0a");
        using JsonDocument oracle = JsonDocument.Parse(oracleBytes);
        int scale = dpi / 72;
        var options = new PdfRenderOptions
        {
            Dpi = dpi, FirstPage = 0, PageCount = 1, Box = PdfPageBox.CropBox,
            Annotations = PdfAnnotationRendering.View, GenerateAppearances = false,
            Background = new Rgba32(255, 255, 255, 255)
        };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(376 * scale, image.Width);
        Assert.Equal(128 * scale, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        int visits = 0, wrong = 0;
        foreach (JsonElement p in oracle.RootElement.GetProperty("regions").EnumerateArray())
        {
            JsonElement r = p.GetProperty("rect"), rgb = p.GetProperty("rgb");
            for (int y = r[1].GetInt32() * scale; y < (r[1].GetInt32() + r[3].GetInt32()) * scale; y++)
            for (int x = r[0].GetInt32() * scale; x < (r[0].GetInt32() + r[2].GetInt32()) * scale; x++)
            {
                Rgba32 v = pixels[((image.Height - 1 - y) * image.Width) + x];
                visits++;
                if (v.R != rgb[0].GetByte() || v.G != rgb[1].GetByte() || v.B != rgb[2].GetByte() || v.A != 255) wrong++;
            }
        }
        Assert.Equal(6744 * scale * scale, visits);
        TestContext.Current.TestOutputHelper!.WriteLine($"dpi={dpi} samples={visits} wrong={wrong}");
        Capture(pixels, image.Width, image.Height, dpi);
        Assert.Equal(0, wrong);
    }

    private static byte[] Decode(string value, string expected)
    {
        byte[] b = Convert.FromBase64String(value);
        Assert.Equal(expected, Convert.ToHexStringLower(SHA256.HashData(b)));
        return b;
    }

    private static void Capture(Rgba32[] pixels, int width, int height, int dpi)
    {
        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");
        if (string.IsNullOrWhiteSpace(folder)) return;
        Directory.CreateDirectory(folder);
        byte[] rgba = new byte[pixels.Length * 4];
        for (int i = 0; i < pixels.Length; i++)
        {
            rgba[i * 4] = pixels[i].R; rgba[(i * 4) + 1] = pixels[i].G;
            rgba[(i * 4) + 2] = pixels[i].B; rgba[(i * 4) + 3] = pixels[i].A;
        }
        string name = "annotation-ap-quarterturn-fit-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), rgba);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, dpi, format = "RGBA8",
            sha256 = Convert.ToHexStringLower(SHA256.HashData(rgba))
        }));
    }
}
