// Export the font glyph tables and their texture pages for tools/build_fonts.py.   CH_WORK = work folder
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Collections.Generic;
var outDir = Path.Combine(Environment.GetEnvironmentVariable("CH_WORK") ?? throw new Exception("set CH_WORK to the work folder"), "fonts");
Directory.CreateDirectory(outDir);
var pages = new HashSet<int>();
foreach (var f in Data.Fonts)
{
    var t = f.Texture;
    int pi = Data.EmbeddedTextures.IndexOf(t.TexturePage);
    if (pages.Add(pi))
        using (var fs = File.Create(Path.Combine(outDir, $"page_{pi}.png"))) t.TexturePage.TextureData.Image.SavePng(fs);
    var meta = new Dictionary<string, object> {
        ["name"] = f.Name.Content, ["page"] = pi,
        ["src"] = new[] { (int)t.SourceX, (int)t.SourceY, (int)t.SourceWidth, (int)t.SourceHeight },
        ["glyphs"] = f.Glyphs.Select(g => new[] { (int)g.Character, (int)g.SourceX, (int)g.SourceY, (int)g.SourceWidth, (int)g.SourceHeight, (int)g.Shift, (int)g.Offset, g.Kerning.Count }).ToList()
    };
    File.WriteAllText(Path.Combine(outDir, f.Name.Content + ".json"), JsonSerializer.Serialize(meta));
}
