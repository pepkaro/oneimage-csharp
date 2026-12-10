// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading.Tasks;
internal static class FocusedProgram
{
    private static readonly Assembly[] RuntimeAssemblies = [typeof(OneImage.Image).Assembly, typeof(OneImage.Pdf.PdfFormat).Assembly, typeof(OnePdf.PdfDocument).Assembly, typeof(OnePdf.Fonts.FontsPackage).Assembly];
    public static Task<int> Main(string[] args)
    {
        foreach (Assembly a in RuntimeAssemblies)
            Console.WriteLine(JsonSerializer.Serialize(new { kind = "loaded-runtime-pin", name = a.GetName().Name, path = a.Location, sha256 = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(a.Location))), version = a.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion, framework = System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription }));
        return Xunit.Runner.InProc.SystemConsole.ConsoleRunner.Run(args);
    }
}
