// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using OnePdf;
using Xunit;

namespace OneImage.Pdf.Tests;

// Original endpoint masks and flat geometry, ISO 32000-1 11.6.4.2-11.6.4.3.
// The failing image fixture is byte-identical to the independently qualified original.
// Stencil coverage is intrinsic shape and must still combine with the caller's soft mask.
public sealed class ImageCallerSoftMaskTests
{
    private const string GraphicsPdf = "H4sIAAAAAAACA9VW3U7bMBTmOk9xbrjcHOevqYTQaIEObR0dQdokxIVJ3BCWxpnjTrCn2huyYyeEzulA2i7YUteyv5xz/J2fnGR3cXj8ir4eObtwKou8qFgJ85Nz4FVWi6JSUKxYzmHFmi9QS57yjFcpdyi4IK5unL09IOd3NQcyZYqVIgeyQPkGPBQ4g/19Bw1pQW+g0MqRqVjjKRTIuyJr4MLXepcbiv5WRT1LjortOWTOs4JNxC1cuAj4ngvUiy/RuhT1FviMN2ItUzxfm/18enXDU2XWE6GuIWyNJmKpIG7Xb5nMYNyuFyUrKqC0cxHI0a2aJYopbkzMzZzMdcgeWZstSYAclPU1AzID6vYGDk4SWLKyQbmU6WBMD/Q8mQP5IOQKc4JS7cCAVQo9byCwQhw8RgrIe17l6IkXB1qiUZKzleNC7nzVBPMGIi2uY4Ie4jpddb4fCkRz/GNVhEjCxVlyWMJHVN1Q6rVMlJ7Usg+kUa/chvIJbS+IIca0RXpozPFwayHjyEbQPA4LabcPiE+16wH+zFZHsQtTF89wUHkPhUKS9ZUyyIl5OsinIsPQBVgmvMivdVWSSaGaBZdTsapFpSs11qkrhUxqlqLKIf9WpHwm2R1awYzKWpS6groyaMsnaguuS2a8kcqd7hrSjl6S9ham9zv3OLYxHf0VU3PHREnJNd/CnGq2qci4fvrp5VN8vQ2+P94Mmcb/ZymMX5K2YT36A9amLz5H+xjbIlJ8rrfrhjmTYl1vdOJ2r1vxuWRVU+sXSYo+TBPLp66w3nUeaVudI3QUW23VC6wWFFsNKHAtIIzsFmV3KBrbRrvOuank2nY9ahvWdn61vCXo9B9rG7+vj1vJl47OtuP2F0Rh6If4xuixENu3uVP1GHWDIRbRARaE4wE2Gg/tjbEKLIzSYIj5dIiF7uBcTK5vY56LZdJjSrKi5NLkKCm+c4wB1rsQutd13wKNYlKZCHmeh191u0enx85PCMJKReUJAAA=";
    private const string GraphicsOracle = "H4sIAAAAAAACA4WWTW/jIBCG7/srIs6k8YA/cG6rnvbQy7a3ag8kIY5Vf8mQVquq/30Hx206xvEqUUTgZXiZeQS8M111J/2o664ylm2fRZLwiPvfayvi0R/O9pU+20HD1F1+l2ye9K4yKmd8+J/eSWwBYCO+NhNs+rm9OZSObdnjucOFatM4Xa3svu3MYaWtNb0r28byVdOuTqV1bV/udbXZ66Zthta5s643ul6NkTg7dKX3kgkOcYxLFPZeW8O2rj8bzk66Pzxo+/KT7u5rP5zsE6eXB3RX1rowa1vjxHX7avq+PBi7LqzTzuCSw/Bv/fY9HvlgnKrcm8b7YA+/nnAO7qQoG69VXCkOqeIiVijsMBb2ShFxEL6jN4XPAfY9sy7aDItt+mgfMQ7AleQQ+S8uQseBcZFdx4ftUIVgPJYLEbBaSX5zHEYHaXZrBRg9fCmCCBcHSxEuHmYUxRlLudE7rAfjmMAo5mnM40CxM1X75hWJmBdU5ojcDLMFlyIYx0KdUJDNKY5thdHLptiMyYA8MPpNc0nHlyYKFZeELEe5pCTQAEEjD9AAggZEM2wAYQOEXIiBLkDmNwUwmggqB4QOb2OCBxA8vImlGKONGQkFZIYQmBASIgIEERUSAJQRSOYkFJIcpgDABBGfkyXJmJUlyZiViUTQwyODkABBIVHZtMCCICIiuRgDfQjIFyTw6WQCgaCUqCyssCCceCe3Y4w+AgFhxJ/BASSCQuI1U0oEoQTSkAFBMRFyTjI5S7KZw0RMSVFZWGNKis/LcpwxN4FIElpEEhwokt416cyBIiktSi7E8D7y/KYAPl0EIEh636TBiSIpKUouxhh9zEgILXhbh7RISovXTGmRhBYRhyhISouEOQmlxedlpoCTqycNaJFTWpT8T5wxO4FId6Zfu7bzNylAiq7Ft00Po7vWubb2AhzI0+twrfsX0/udSp7jRgW6w4fPa2lLZzPBtnmGcvbWt01x356bS+c7O1Ya344RZ8e2L4xb44OwwnWGZ5o+OmwORWVbGaGoPleu7Kq/+G777I99f1uXjnTga3bQNNYZjc8/FUUfHz/+AX/DLgwSCwAA";
    private const string StencilPdf = "H4sIAAAAAAACA9VW207bQBDNs79iXvLY2utbHAmhkgBpRFNSjNRKiIfF3hhTx+uuNwj6Vf1DOrs2wfWm8IDUi+Os1scz45kzk+MMl4fHb8jbkTWEU5FneUkLWMzPoZasTPICaJlCQouCCVjT+itkGypSi4AD/OrG2tsD+/y+YmBPqaQFz8Be0ozV4KLBGezvW6xMlaFrODR29pRvSgkE7JM8reHCU36XHUdvp6NaBUPH5jn2gqU5nfA7uHAQ8FwHiBtdYnTBqx3wGav5RiT4fBX2y+nVDUuk3k+4vIagCRrzlYSo2b/HqmHc7JcFzUsgpC0R7KM7OYsllUyHWOg1Xii2nrLWl3YM9kFRXVOwZ0CcbYCDeQwrWtRol1BFxvRArZMF2B+5WGNL0Ko5kbASWyNr8HsU+09Mgf2BlRlW4hJXWdRSMLq2HMisbyrBrIZQmStOsELcJ+u29kOOaIZfHIoAk3BwFQxW8AldO05bL83Ss179B5Jw69xQ+Yy3i4YkbE+FWR5RKfv40Zeq+ra8lofAmJjHBtvx5kpqZL7WQ/Q5T7FkH9vL8uxaTVNzRzdLig2aTHJZL5mY8nXFS9aM6iFLeMrgAjPFYZpjP0TFC9X/tomP7He4//HOzDR8VaZGZpEajoKLuKIJU1ne5gmbCXr/XI5RJ8eHwQOeg4GZ6eiPcYo/0VdxGv033R//ze7rGkeNnu2YhEF7mFlr1Xop7WMULUzxJeVVcjYTfFN1dLK5VkJ5LmhZV0rmE6xhGvdqajt00lakYrWFkFHUEz3Xh8jpiogWoM617/SAIOwBbl+HSNQP2upa18npx3VJP7CK82vkHaSTf0wpfj8fd4KtLNVty9keEAaBF6Ceb7EAXwb6TrnFiOOZWOgYmB9EBjZyXQOLxgZGnNDEXM/EfMfEgsjImYyD0RMmBc3xb5LuUZx/Z8gBzjvnSjTaN3UtqZCaIXwxR9ZweHR6bP0EfwJ3VIIJAAA=";
    private const string StencilOracle = "H4sIAAAAAAACA4WWTW/jIBCG7/srIs6kYcDxR26rnvbQy3Zv1R5oQlKrjrHAaQ9V//sOidtmDGXVqLLM4+FleIT9xnQ3POl7fRw649nmQa7XXPDw/+tKcPGXs22nT/7MsPqmuSlvJOMMAC+K60vFAuvMrh3Zht2fBix8NP2ou4Xf2sHsFtp748bW9p4vert4av1oXbvV3Wqre9ufr06DH53Rx8VUibPd0Ia5K8mhKHCKg7/V3rDN6E6GsyftdnfaP/+kq/nMz8m68PF2h+n8aPpt2y2dGXXb+yXO3Bm3PGIhnLE96oP5rV+vy5E/LNO1W9OHGOzu1x98BhdywErI1ryuOZQ1l0WN4IC18K6SgoMMN5w5hBbgvQc2iNV5spUTW8E4AK8VBxF+57SUAMZllSVwOwqVJRTj6yZDwJSjrL4nLjlyxCVHjrjkSBCHE+7oSj/aF8M4NlIUvCx4ERGPprOvgVjLNNCZPepzflpyJaNx3LAnBKoUsbcdVm/7w2pqBzRR0Cvm0pBPRsTEpSH5KpeWRAwQRZorRcR8HHOASBgCxBCQKlMDU4BqvgVgChHtHBA/QoxPJCoxhcjVmGIkECpIwhCYGRIrAkSROjYAqCOwTiFUkgbmAsBMkdCTHDJ1JYdMXZkhkh4iVeIUkVSSuppvsCSKSKGyNTCHhCaDwEeSmQSSWlInjhFJPAlJvq8x5YgA4kg4iyNJJJUkMHNLJLEEytgBSTWRKoXMzpIqcZjIuSl1Fe8xNSX0JV9n6k0EKWKLXCdsUfSdU1ZZJKSpVRYJWZomg8BHlkgHRd87ZZVFpiw5ZMqSQIg1+PaOrVHUmsDMrVHEGlnESihqjYIUQq0JnUls5OwVVEbWqLk1tfpPnak7EaQH/D4a7RDeqAAlppZXiz6PPtpxtMcA4EBTfg0ftXs2LqxU8QYXKjEdfgi9tL4dfSXZpqkQZ6/O9odbe+ovN9/Yztnh+tNsubduOX26sU0hBGf7TuPXpnh///EPMgebJtEKAAA=";

    private static readonly byte[] SoftAlpha = [255, 0, 255, 255, 0, 255, 0, 0];
    private static readonly int[] Alpha = [1, 0, 1, 1, 0, 1, 0, 0];
    private static readonly int[] Origins = [8, 88, 168, 248];

    [Theory]
    [InlineData(false, 72)]
    [InlineData(false, 144)]
    [InlineData(true, 72)]
    [InlineData(true, 144)]
    [Trait("Section", "11.6.4.3")]
    public void ImageMaskSelectionPreservesTheCallerForFollowingPaint(bool stencil, int dpi)
    {
        byte[] pdf = Expand(stencil ? StencilPdf : GraphicsPdf, stencil
            ? "dbbbd9a224bf6b296fd94d32e5c33eeaf15663032e4169d433c4894780c82124"
            : "8d980ac4a9984cd2d944db154b6382f889134d21647f422a686a4580c10e27d8");
        using JsonDocument oracle = JsonDocument.Parse(Expand(stencil ? StencilOracle : GraphicsOracle, stencil
            ? "78457f83e02003c8c7fb9aaa1aff2f40d5c0fb786dedfd7d79fa1c9c9299163a"
            : "cf0cb489bb80c78f09fbe1619a3d3a8348e8d72924ba0d69710920639809a852"));
        JsonElement root = oracle.RootElement;
        JsonElement regions = root.GetProperty("regions");
        int scale = dpi / 72;
        int visits = root.GetProperty("visits72").GetInt32() * scale * scale;
        foreach (JsonProperty model in root.GetProperty("wrongCounts72").EnumerateObject())
        {
            Assert.Equal((model.Value.GetInt32() * scale * scale, visits),
                Score(Model(scale, stencil, model.Name), scale, regions));
        }

        var options = new PdfRenderOptions
        {
            Dpi = dpi, FirstPage = 0, PageCount = 1, Annotations = PdfAnnotationRendering.None
        };
        var configuration = new ImageConfiguration().Add(new PdfFormat(options));
        Image image = Image.Load(pdf, new LoadOptions { Configuration = configuration }, TestContext.Current.CancellationToken);
        Assert.Equal(320 * scale, image.Width);
        Assert.Equal(128 * scale, image.Height);
        Rgba32[] pixels = image.ToArray<Rgba32>(maxDegree: 1, cancellationToken: TestContext.Current.CancellationToken);
        Capture(pixels, image.Width, image.Height, stencil, dpi);
        var result = Score(pixels, scale, regions);
        TestContext.Current.TestOutputHelper!.WriteLine($"stencil={stencil}; dpi={dpi}; visits={result.Visits}; wrong={result.Wrong}");
        Assert.Equal((0, visits), result);
    }

    // Characterizes the parser/device boundary, separately from raster assertions.
    [Fact]
    public void OnePdfSuppliesImageAlphaAndRetainsCallerState()
    {
        byte[] pdf = Expand(GraphicsPdf, "8d980ac4a9984cd2d944db154b6382f889134d21647f422a686a4580c10e27d8");
        using PdfDocument document = PdfDocument.Open(pdf);
        var device = new MaskTrace();
        document.Pages[0].Interpret(device, cancellationToken: TestContext.Current.CancellationToken);
        Assert.Equal(3, device.Images.Count);
        Assert.Equal(SoftAlpha, device.Images[0].Alpha);
        Assert.Equal(device.Images[0].Alpha, device.Images[1].Alpha);
        Assert.Null(device.Images[2].Alpha);
        Assert.NotEqual(0, device.Images[0].Mask);
        Assert.Equal(0, device.Images[1].Mask);
        Assert.NotEqual(0, device.Images[2].Mask);
        Assert.Equal(3, device.Following.Count);
        for (int i = 0; i < 3; i++)
        {
            Assert.Equal(device.Images[i].Mask, device.Following[i]);
        }

        TestContext.Current.TestOutputHelper!.WriteLine("Image alpha is the authored soft mask; plain image has no alpha; each following fill retains its caller mask.");
    }

    private sealed class MaskTrace : PdfDevice
    {
        public readonly List<(int Mask, byte[]? Alpha)> Images = [];
        public readonly List<int> Following = [];
        private bool _awaiting;

        public override void DrawImage(in PdfImage image, in PdfGraphicsState state)
        {
            PdfImageData? data = image.GetData(cancellationToken: TestContext.Current.CancellationToken);
            Assert.NotNull(data);
            Images.Add((state.SoftMaskId, data.Alpha?.Values.ToArray()));
            _awaiting = true;
        }

        public override void FillPath(in PdfPath path, bool evenOdd, in PdfGraphicsState state)
        {
            if (_awaiting)
            {
                Following.Add(state.SoftMaskId);
                _awaiting = false;
            }
        }
    }

    // Independently rasterized flat rectangles; these are tool controls, not PDF evidence.
    private static Rgba32[] Model(int scale, bool stencil, string model)
    {
        var pixels = new Rgba32[320 * scale * 128 * scale];
        Array.Fill(pixels, new Rgba32(255, 255, 255, 255));
        for (int panel = 0; panel < 4; panel++)
        {
            for (int row = 0; row < 2; row++)
            {
                for (int column = 0; column < 4; column++)
                {
                    bool on = Alpha[row * 4 + column] == 1;
                    if (panel == 2) on = !on;
                    if (stencil && panel is 0 or 3) on = false;
                    if (stencil && panel == 0 && model == "drop-caller-mask-for-stencil") on = Alpha[row * 4 + column] == 1;
                    if (panel == 0 && model == "use-gs-instead") on = Alpha[row * 4 + column] == 0;
                    if (panel == 0 && model is "multiply-gs-image" or "omit-image") on = false;
                    if (on) Paint(pixels, scale, Origins[panel] + column * 16, 64 + (1 - row) * 16, 16, 16);
                }
            }

            for (int column = 0; column < 4; column++)
            {
                bool on = panel == 1 || Alpha[column] == 0;
                if (panel == 0 && model == "forget-caller-mask-after-image") on = true;
                if (on) Paint(pixels, scale, Origins[panel] + column * 16, 16, 16, 16);
            }
        }

        Paint(pixels, scale, 312, 8, 4, 4);
        return pixels;
    }

    private static void Paint(Rgba32[] pixels, int scale, int left, int bottom, int width, int height)
    {
        for (int y = bottom * scale; y < (bottom + height) * scale; y++)
        {
            for (int x = left * scale; x < (left + width) * scale; x++)
            {
                pixels[(128 * scale - 1 - y) * 320 * scale + x] = new Rgba32(0, 0, 0, 255);
            }
        }
    }

    private static (int Wrong, int Visits) Score(Rgba32[] pixels, int scale, JsonElement regions)
    {
        int width = 320 * scale, height = 128 * scale, wrong = 0, visits = 0;
        Assert.Equal(width * height, pixels.Length);
        foreach (JsonElement region in regions.EnumerateArray())
        {
            int left = region[1].GetInt32(), bottom = region[2].GetInt32();
            int w = region[3].GetInt32(), h = region[4].GetInt32();
            byte gray = region[5].GetByte();
            for (int y = bottom * scale; y < (bottom + h) * scale; y++)
            {
                for (int x = left * scale; x < (left + w) * scale; x++)
                {
                    Rgba32 value = pixels[(height - 1 - y) * width + x];
                    visits++;
                    if (value.R != gray || value.G != gray || value.B != gray || value.A != 255) wrong++;
                }
            }
        }

        return (wrong, visits);
    }

    private static void Capture(Rgba32[] pixels, int width, int height, bool stencil, int dpi)
    {
        string? folder = Environment.GetEnvironmentVariable("ORIGINAL_PDF_CASE_CAPTURE_DIR");
        if (string.IsNullOrWhiteSpace(folder)) return;
        Directory.CreateDirectory(folder);
        byte[] raw = new byte[pixels.Length * 4];
        for (int i = 0; i < pixels.Length; i++)
        {
            raw[i * 4] = pixels[i].R;
            raw[i * 4 + 1] = pixels[i].G;
            raw[i * 4 + 2] = pixels[i].B;
            raw[i * 4 + 3] = pixels[i].A;
        }

        string name = (stencil ? "stencil" : "gstate") + "-" + dpi.ToString(System.Globalization.CultureInfo.InvariantCulture);
        File.WriteAllBytes(Path.Combine(folder, name + ".rgba"), raw);
        File.WriteAllText(Path.Combine(folder, name + ".json"), JsonSerializer.Serialize(new
        {
            width, height, channels = 4, format = "RGBA8", stencil, dpi,
            sha256 = Convert.ToHexStringLower(SHA256.HashData(raw))
        }));
    }

    private static byte[] Expand(string data, string hash)
    {
        using var input = new MemoryStream(Convert.FromBase64String(data));
        using var gzip = new GZipStream(input, CompressionMode.Decompress);
        using var output = new MemoryStream();
        gzip.CopyTo(output);
        byte[] bytes = output.ToArray();
        Assert.Equal(hash, Convert.ToHexStringLower(SHA256.HashData(bytes)));
        return bytes;
    }
}
