using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class ManifestReaderTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    private string Write(string json)
    {
        var path = Path.Combine(_temp.Path, "payload-manifest.json");
        File.WriteAllText(path, json);
        return path;
    }

    private const string Executable = """{ "path": "RelicCOH.exe", "base": "RelicCOH.exe", "kept": "RelicCOH.exe.original", "patch": "patches/RelicCOH.json" }""";

    private static string Manifest(string filePath, string descriptors = "[\"Hedgefire.module\"]", string generated = "[]", string patched = Executable, string extra = "patches/RelicCOH.json") =>
        $$"""
        {
          "version": "1.0.0",
          "game_version": "2.602.0.199",
          "mod_folder": "Hedgefire",
          "descriptors": {{descriptors}},
          "patched": [{{patched}}],
          "files": [{ "path": "{{filePath}}", "size": 3, "sha256": "{{new string('a', 64)}}" }],
          "extras": [{ "path": "{{extra}}", "size": 4, "sha256": "{{new string('b', 64)}}" }],
          "generated": {{generated}}
        }
        """;

    [Fact]
    public void Read_ParsesSnakeCaseJson()
    {
        var manifest = ManifestReader.Read(Write(Manifest("Hedgefire/Data/a.rgd")));

        Assert.Equal("1.0.0", manifest.Version);
        Assert.Equal("2.602.0.199", manifest.GameVersion);
        Assert.Equal("Hedgefire", manifest.ModFolder);
        Assert.Equal(["Hedgefire.module"], manifest.Descriptors);
        Assert.Equal([new PatchedFile("RelicCOH.exe", "RelicCOH.exe", "RelicCOH.exe.original", "patches/RelicCOH.json")], manifest.Patched);
        Assert.Equal([new PayloadFile("patches/RelicCOH.json", 4, new string('b', 64))], manifest.Extras);
        Assert.Equal(new PayloadFile("Hedgefire/Data/a.rgd", 3, new string('a', 64)), manifest.Files[0]);
    }

    [Fact]
    public void Manifest_AcceptsALibraryOfTheGameMadeIntoOneOfTheMod()
    {
        var manifest = ManifestReader.Read(Write(Manifest("Hedgefire/Data/a.rgd", patched: """{ "path": "Hedgefire/HedgefireMod.dll", "base": "WW2Mod.dll", "kept": null, "patch": "patches/RelicCOH.json" }""")));

        Assert.Null(Assert.Single(manifest.Patched).Kept);
    }

    [Theory]
    [InlineData("HedgefireCOH.exe", "RelicCOH.exe", "RelicCOH.exe.original", "patches/RelicCOH.json")]
    [InlineData("RelicCOH.exe", "RelicCOH.exe", null, "patches/RelicCOH.json")]
    [InlineData("RelicCOH.exe", "Other.exe", "RelicCOH.exe.original", "patches/RelicCOH.json")]
    [InlineData("RelicCOH.exe.original", "RelicCOH.exe", null, "patches/RelicCOH.json")]
    [InlineData("WW2Mod.dll", "WW2Mod.dll", "WW2Mod.dll.original", "patches/RelicCOH.json")]
    [InlineData("Hedgefire/HedgefireMod.dll", "../WW2Mod.dll", null, "patches/RelicCOH.json")]
    [InlineData("Hedgefire/../evil.dll", "WW2Mod.dll", null, "patches/RelicCOH.json")]
    [InlineData("RelicCOH.exe", "RelicCOH.exe", "RelicCOH.exe.original", "patches/another.json")]
    public void Manifest_RejectsAnyProgramButTheTwoOfTheGame(string path, string @base, string? kept, string patch)
    {
        var patched = System.Text.Json.JsonSerializer.Serialize(new Dictionary<string, string?> { ["path"] = path, ["base"] = @base, ["kept"] = kept, ["patch"] = patch });

        Assert.Throws<InvalidDataException>(() => ManifestReader.Read(Write(Manifest("Hedgefire/Data/a.rgd", patched: patched))));
    }

    [Theory]
    [InlineData("setup.exe")]
    [InlineData("patches/../../evil.exe")]
    [InlineData("other/setup.exe")]
    public void Manifest_RejectsAnExtraFileOutsideItsFolders(string extra) =>
        Assert.Throws<InvalidDataException>(() => ManifestReader.Read(Write(Manifest("Hedgefire/Data/a.rgd", patched: string.Empty, extra: extra))));

    [Theory]
    [InlineData("../evil.dll")]
    [InlineData("Hedgefire/../../evil.dll")]
    [InlineData("C:/Windows/evil.dll")]
    [InlineData("/evil.dll")]
    [InlineData("RelicCOH.exe")]
    [InlineData("RelicCOH.exe.original")]
    [InlineData("Hedgefire\\\\Data\\\\a.rgd")]
    public void Manifest_RejectsPathEscapingTheGameRoot(string path)
    {
        var file = Write(Manifest(path));

        Assert.Throws<InvalidDataException>(() => ManifestReader.Read(file));
    }

    [Fact]
    public void Manifest_RejectsGeneratedPathOutsideModFolder()
    {
        var file = Write(Manifest("Hedgefire/Data/a.rgd", generated: "[\"Blitzkrieg/Data/x.rgt\"]"));

        Assert.Throws<InvalidDataException>(() => ManifestReader.Read(file));
    }

    [Fact]
    public void Manifest_RejectsDescriptorWithFolder()
    {
        var file = Write(Manifest("Hedgefire/Data/a.rgd", descriptors: "[\"sub/Hedgefire.module\"]"));

        Assert.Throws<InvalidDataException>(() => ManifestReader.Read(file));
    }
}
