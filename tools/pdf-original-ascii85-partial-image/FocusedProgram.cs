using System;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading.Tasks;
internal static class FocusedProgram {
 public static async Task<int> Main(string[] args) {
  foreach(Assembly a in new[]{typeof(OneImage.Image).Assembly,typeof(OneImage.Pdf.PdfFormat).Assembly,typeof(OnePdf.PdfDocument).Assembly,typeof(OnePdf.Fonts.FontsPackage).Assembly})
   Console.WriteLine(JsonSerializer.Serialize(new {kind="loaded-runtime-pin",name=a.GetName().Name,path=a.Location,sha256=Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(a.Location))).ToLowerInvariant(),version=a.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion,framework=System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription}));
  return await Xunit.Runner.InProc.SystemConsole.ConsoleRunner.Run(args);
 }
}
