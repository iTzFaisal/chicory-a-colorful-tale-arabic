// Export the title logo frames as full 700x394 images for tools/build_logo.py.   CH_WORK = work folder
using System.IO;
using UndertaleModLib.Util;
var dir = Path.Combine(Environment.GetEnvironmentVariable("CH_WORK") ?? throw new Exception("set CH_WORK to the work folder"), "logo", "in");
Directory.CreateDirectory(dir);
using (var tw = new TextureWorker())
    foreach (var n in new[] { "sprLogo", "sprLogo_alt", "sprLogo_2" })
    {
        var s = Data.Sprites.ByName(n);
        for (int i = 0; i < s.Textures.Count; i++)
        {
            tw.ExportAsPNG(s.Textures[i].Texture, Path.Combine(dir, $"{n}_{i}.png"), null, true);
            var t = s.Textures[i].Texture;
            Console.WriteLine($"{n}_{i}: src {t.SourceX},{t.SourceY} {t.SourceWidth}x{t.SourceHeight} target {t.TargetX},{t.TargetY} {t.TargetWidth}x{t.TargetHeight} bound {t.BoundingWidth}x{t.BoundingHeight}");
        }
    }
