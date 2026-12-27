using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Hedgefire.Launcher.Core.Artwork;

namespace Hedgefire.Launcher.Core.Tests.Artwork;

public sealed class ArtworkRotationTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    private string ModRoot => Path.Combine(_temp.Path, "Hedgefire");

    /// <summary>A small catalog in the real schema: two surfaces, three variants each, given targets.</summary>
    private void WriteCatalog(params (string Surface, string Target, string Asset)[] targets)
    {
        var surfaces = new Dictionary<string, object>();
        foreach (var surface in new[] { "loading", "menu" })
        {
            var variants = new Dictionary<string, object>();
            foreach (var variant in "abc")
            {
                var relative = $"Branding/{surface}-{variant}-wide.rgt";
                var data = Encoding.UTF8.GetBytes($"{surface} {variant}");
                var path = Path.Combine(ModRoot, relative.Replace('/', Path.DirectorySeparatorChar));
                Directory.CreateDirectory(Path.GetDirectoryName(path)!);
                File.WriteAllBytes(path, data);
                variants[variant.ToString()] = new Dictionary<string, object>
                {
                    ["wide"] = new { path = relative, sha256 = Convert.ToHexStringLower(SHA256.HashData(data)), width = 1067, height = 600 },
                };
            }

            surfaces[surface] = new
            {
                variants,
                targets = targets.Where(target => target.Surface == surface).Select(target => new { path = target.Target, asset = target.Asset }),
            };
        }

        var catalog = new { version = 1, layout_revision = 3, brand = "Hedgefire", selection = "independent per launch, no immediate repeat", surfaces };
        File.WriteAllText(Path.Combine(ModRoot, "Branding", "catalog.json"), JsonSerializer.Serialize(catalog));
    }

    [Fact]
    public void Choose_NeverRepeatsPreviousPerSurface()
    {
        var random = new Random(20261114);
        ArtworkSelection? previous = null;
        for (var draw = 0; draw < 300; draw++)
        {
            var next = ArtworkRotation.Choose(previous, random);
            if (previous is not null)
            {
                Assert.NotEqual(previous.Loading, next.Loading);
                Assert.NotEqual(previous.Menu, next.Menu);
            }

            previous = next;
        }
    }

    [Fact]
    public void Choose_ReachesAllNineCombinations()
    {
        var random = new Random(7);
        var seen = new HashSet<ArtworkSelection>();
        ArtworkSelection? previous = null;
        for (var draw = 0; draw < 300; draw++)
        {
            previous = ArtworkRotation.Choose(previous, random);
            seen.Add(previous);
        }

        Assert.Equal(9, seen.Count);
    }

    [Fact]
    public void Apply_WritesEveryCatalogTarget()
    {
        WriteCatalog(("loading", "Data/art/ui/textures/textures_fe/bkg_app_loading.rgt", "wide"),
                     ("menu", "Data/art/ui/textures/textures_fe/bkg_mainmenu.rgt", "wide"),
                     ("menu", "Data/art/ui/textures/hedgefire/menu.rgt", "wide"));

        var written = ArtworkRotation.Apply(ModRoot, new ArtworkSelection('b', 'c'));

        Assert.Equal(3, written.Count);
        Assert.Equal("loading b", File.ReadAllText(Path.Combine(ModRoot, "Data", "art", "ui", "textures", "textures_fe", "bkg_app_loading.rgt")));
        Assert.Equal("menu c", File.ReadAllText(Path.Combine(ModRoot, "Data", "art", "ui", "textures", "hedgefire", "menu.rgt")));
    }

    [Fact]
    public void Apply_RejectsTamperedVariant()
    {
        WriteCatalog(("menu", "Data/art/ui/textures/textures_fe/bkg_mainmenu.rgt", "wide"));
        File.WriteAllText(Path.Combine(ModRoot, "Branding", "menu-a-wide.rgt"), "tampered");

        Assert.Throws<InvalidDataException>(() => ArtworkRotation.Apply(ModRoot, new ArtworkSelection('a', 'a')));
        Assert.False(File.Exists(Path.Combine(ModRoot, "Data", "art", "ui", "textures", "textures_fe", "bkg_mainmenu.rgt")));
    }

    [Theory]
    [InlineData("../RelicCOH.exe")]
    [InlineData("Data/scar/hedgefire.scar.rgt")]
    [InlineData("Data/art/ui/textures/textures_fe/bkg.exe")]
    public void Apply_RejectsTargetOutsideAllowedFolders(string target)
    {
        WriteCatalog(("loading", target, "wide"));

        Assert.Throws<InvalidDataException>(() => ArtworkRotation.Apply(ModRoot, new ArtworkSelection('a', 'a')));
    }

    [Fact]
    public void Apply_GameInAnotherLanguage_WritesThePicturesAndLeavesTheTextsAlone()
    {
        WriteCatalog(("loading", "Data/scenarios/default_loadscreen.tga", "wide"));
        File.WriteAllText(Path.Combine(ModRoot, "Branding", "title-strings.json"), """{"562008": "Company of Heroes: Hedgefire"}""");
        var german = Path.Combine(_temp.Path, "CoH", "Engine", "Locale", "German");
        Directory.CreateDirectory(german);
        File.WriteAllText(Path.Combine(german, "RelicCoH.German.ucs"), "562008\tCompany of Heroes\r\n", Encoding.Unicode);

        Assert.Equal(["Data/scenarios/default_loadscreen.tga"], ArtworkRotation.Apply(ModRoot, new ArtworkSelection('a', 'a')));

        Assert.False(Directory.Exists(Path.Combine(ModRoot, "Locale")));
    }

    [Fact]
    public void Apply_RealCatalog_WritesTwentyFiveAliasesAndLocalizesTheTitle()
    {
        Assert.SkipUnless(TestGame.IsInstalled, "needs the game's own English texts");
        var kit = Path.Combine(TestKit.Root, "mod", "Hedgefire", "Branding");
        var branding = Path.Combine(ModRoot, "Branding");
        Directory.CreateDirectory(branding);
        foreach (var file in Directory.EnumerateFiles(kit))
        {
            File.Copy(file, Path.Combine(branding, Path.GetFileName(file)));
        }
        var original = Path.Combine("CoH", "Engine", "Locale", "English", "RelicCoH.English.ucs");
        var testUcs = Path.Combine(_temp.Path, original);
        Directory.CreateDirectory(Path.GetDirectoryName(testUcs)!);
        File.Copy(Path.Combine(TestGame.Root, original), testUcs);
        var stockBytes = File.ReadAllBytes(testUcs);

        var written = ArtworkRotation.Apply(ModRoot, new ArtworkSelection('a', 'c'));

        Assert.Equal(25, written.Count);
        Assert.Contains("Data/scenarios/default_loadscreen.tga", written);
        var localized = File.ReadAllText(Path.Combine(ModRoot, "Locale", "EnglishBase", "RelicCoH.English.ucs"));
        Assert.Contains("562008\tCompany of Heroes: Hedgefire\r\n", localized, StringComparison.Ordinal);
        Assert.DoesNotContain("Tales of Valor", localized, StringComparison.OrdinalIgnoreCase);
        Assert.Contains("1080\tInvasion of Normandy\r\n", localized, StringComparison.Ordinal);
        Assert.Equal(stockBytes, File.ReadAllBytes(testUcs));
    }
}
