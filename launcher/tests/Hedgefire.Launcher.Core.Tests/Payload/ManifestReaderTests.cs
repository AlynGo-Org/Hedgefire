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

    private static string Manifest(string filePath, string descriptors = "[\"Hedgefire.module\"]", string generated = "[]") =>
        $$"""
        {
          "version": "1.0.0",
          "game_version": "2.602.0.199",
          "mod_folder": "Hedgefire",
          "descriptors": {{descriptors}},
          "files": [{ "path": "{{filePath}}", "size": 3, "sha256": "{{new string('a', 64)}}" }],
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
        Assert.Equal(new PayloadFile("Hedgefire/Data/a.rgd", 3, new string('a', 64)), manifest.Files[0]);
    }

    [Theory]
    [InlineData("../evil.dll")]
    [InlineData("Hedgefire/../../evil.dll")]
    [InlineData("C:/Windows/evil.dll")]
    [InlineData("/evil.dll")]
    [InlineData("RelicCOH.exe")]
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
