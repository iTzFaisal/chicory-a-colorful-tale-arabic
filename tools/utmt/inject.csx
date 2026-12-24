// Put the Arabic font page (tools/build_fonts.py) into game.win: one new texture page, one region per font,
// extended glyph tables.   CH_WORK = work folder
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Collections.Generic;
using UndertaleModLib.Util;

var dir = Path.Combine(Environment.GetEnvironmentVariable("CH_WORK") ?? throw new Exception("set CH_WORK to the work folder"), "fonts");
var tg = Data.TextureGroupInfo.First(x => x.Name.Content == "Default");

UndertaleEmbeddedTexture AddPage(string png, UndertaleEmbeddedTexture like)
{
    var tex = new UndertaleEmbeddedTexture();
    tex.Name = new UndertaleString("Texture " + Data.EmbeddedTextures.Count);
    tex.Scaled = like.Scaled;
    tex.GeneratedMips = like.GeneratedMips;
    // same storage format as the game's own pages
    tex.TextureData.Image = GMImage.FromPng(File.ReadAllBytes(png)).ConvertToFormat(like.TextureData.Image.Format);
    tex.TextureWidth = tex.TextureData.Image.Width;
    tex.TextureHeight = tex.TextureData.Image.Height;
    tex.IndexInGroup = tg.TexturePages.Count;
    Data.EmbeddedTextures.Add(tex);
    var res = new UndertaleResourceById<UndertaleEmbeddedTexture, UndertaleChunkTXTR>();
    res.Resource = tex;
    tg.TexturePages.Add(res);
    return tex;
}

UndertaleTexturePageItem AddItem(UndertaleEmbeddedTexture tex, int x, int y, int w, int h)
{
    var tp = new UndertaleTexturePageItem();
    tp.Name = new UndertaleString("PageItem " + Data.TexturePageItems.Count);
    tp.SourceX = (ushort)x; tp.SourceY = (ushort)y; tp.SourceWidth = (ushort)w; tp.SourceHeight = (ushort)h;
    tp.TargetX = 0; tp.TargetY = 0; tp.TargetWidth = (ushort)w; tp.TargetHeight = (ushort)h;
    tp.BoundingWidth = (ushort)w; tp.BoundingHeight = (ushort)h;
    tp.TexturePage = tex;
    Data.TexturePageItems.Add(tp);
    return tp;
}

var doc = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "arabic_fonts.json")));
UndertaleEmbeddedTexture page = null;
foreach (var p in doc.RootElement.EnumerateObject())
{
    var font = Data.Fonts.ByName(p.Name);
    page ??= AddPage(Path.Combine(dir, "arabic_page.png"), font.Texture.TexturePage);
    var r = p.Value.GetProperty("region").EnumerateArray().Select(e => e.GetInt32()).ToArray();
    font.Texture = AddItem(page, r[0], r[1], r[2], r[3]);
    var old = font.Glyphs.ToDictionary(g => (int)g.Character);
    var list = new List<UndertaleFont.Glyph>();
    foreach (var e in p.Value.GetProperty("glyphs").EnumerateArray())
    {
        int cp = e[0].GetInt32();
        if (!old.TryGetValue(cp, out var g))
        {
            g = new UndertaleFont.Glyph();
            g.Character = (ushort)cp;
            g.SourceX = (ushort)e[1].GetInt32(); g.SourceY = (ushort)e[2].GetInt32();
            g.SourceWidth = (ushort)e[3].GetInt32(); g.SourceHeight = (ushort)e[4].GetInt32();
            g.Shift = (short)e[5].GetInt32(); g.Offset = (short)e[6].GetInt32();
        }
        list.Add(g);
    }
    font.Glyphs.Clear();
    foreach (var g in list.OrderBy(g => g.Character)) font.Glyphs.Add(g);
    font.RangeEnd = Math.Max(font.RangeEnd, (uint)list.Max(g => g.Character));
    Console.WriteLine($"{p.Name}: {font.Glyphs.Count} glyphs, region {string.Join(",", r)} on texture {Data.EmbeddedTextures.IndexOf(page)} ({page.TextureData.Image.Format})");
}

// Title logo. Frames are mirrored versions of the originals: same size, so they go back into their own slots.
var logoDir = Path.Combine(dir, "..", "logo", "out");
int n = 0;
foreach (var name in new[] { "sprLogo", "sprLogo_alt" })
{
    var spr = Data.Sprites.ByName(name);
    for (int i = 0; i < spr.Textures.Count; i++)
    {
        var t = spr.Textures[i].Texture;
        int tx = t.BoundingWidth - t.TargetX - t.TargetWidth;
        using var full = new ImageMagick.MagickImage(Path.Combine(logoDir, $"{name}_{i}.png"));
        full.Crop(new ImageMagick.MagickGeometry(tx, t.TargetY, t.TargetWidth, t.TargetHeight));
        full.ResetPage();
        t.TargetX = (ushort)tx;
        t.ReplaceTexture(full);
        n++;
    }
}
var sub = Data.Sprites.ByName("sprLogo_2");
var items = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "logo_items.json")));
foreach (var e in items.RootElement.EnumerateArray())
{
    var v = e.EnumerateArray().Select(q => q.GetInt32()).ToArray();
    var old = sub.Textures[v[0]].Texture;
    var it = AddItem(page, v[1], v[2], v[3], v[4]);
    it.TargetX = (ushort)v[5]; it.TargetY = (ushort)v[6];
    it.BoundingWidth = old.BoundingWidth; it.BoundingHeight = old.BoundingHeight;
    sub.Textures[v[0]].Texture = it;
    n++;
}
Console.WriteLine($"logo: {n} sprite frames");
