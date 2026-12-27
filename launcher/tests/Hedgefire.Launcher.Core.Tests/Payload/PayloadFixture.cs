using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

/// <summary>A payload folder, a game folder and a manifest describing the payload, in one temporary folder.</summary>
internal sealed class PayloadFixture : IDisposable
{
    private static readonly JsonSerializerOptions ManifestJson = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    private readonly TempDir _temp;
    private readonly List<PayloadFile> _files = [];
    private readonly List<PayloadFile> _extras = [];
    private readonly List<PatchedFile> _patched = [];

    public PayloadFixture(string gameFolderName = "game")
    {
        _temp = new TempDir();
        PayloadRoot = Path.Combine(_temp.Path, "payload");
        GameRoot = Path.Combine(_temp.Path, gameFolderName);
        Directory.CreateDirectory(PayloadRoot);
        Directory.CreateDirectory(GameRoot);
        CachePath = Path.Combine(_temp.Path, "hash-cache.json");
    }

    public string PayloadRoot { get; }

    public string GameRoot { get; }

    public string CachePath { get; }

    public List<string> Generated { get; } = [];

    public string ModRoot => Path.Combine(GameRoot, "Hedgefire");

    public static string Sha256(byte[] data) => Convert.ToHexStringLower(SHA256.HashData(data));

    /// <summary>Adds a file to the payload (and the manifest).</summary>
    public PayloadFixture Add(string relative, string content) => Add(_files, relative, content);

    /// <summary>Adds a file that stays with the launcher.</summary>
    public PayloadFixture AddExtra(string relative, string content) => Add(_extras, relative, content);

    /// <summary>Adds a patch that makes Hedgefire's build out of this executable of the game.</summary>
    public PayloadFixture AddExecutablePatch(byte[] stock)
    {
        _patched.Add(new PatchedFile("RelicCOH.exe", "RelicCOH.exe", "RelicCOH.exe.original", "patches/RelicCOH.json"));
        return AddExtra("patches/RelicCOH.json", TestPatch.For(stock, "RelicCOH.exe", "RelicCOH.exe"));
    }

    /// <summary>Adds a patch that makes the mod's module out of this library of the game.</summary>
    public PayloadFixture AddModulePatch(byte[] stock)
    {
        _patched.Add(new PatchedFile("Hedgefire/HedgefireMod.dll", "WW2Mod.dll", null, "patches/HedgefireMod.json"));
        return AddExtra("patches/HedgefireMod.json", TestPatch.For(stock, "Hedgefire/HedgefireMod.dll", "WW2Mod.dll"));
    }

    private PayloadFixture Add(List<PayloadFile> list, string relative, string content)
    {
        var data = Encoding.UTF8.GetBytes(content);
        var path = Combine(PayloadRoot, relative);
        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path)!);
        File.WriteAllBytes(path, data);
        list.Add(new PayloadFile(relative, data.Length, Sha256(data)));
        return this;
    }

    /// <summary>Writes a file into the game folder.</summary>
    public string Install(string relative, string content) => Install(relative, Encoding.UTF8.GetBytes(content));

    public string Install(string relative, byte[] content)
    {
        var path = Combine(GameRoot, relative);
        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(path)!);
        File.WriteAllBytes(path, content);
        return path;
    }

    public string Read(string relative) => File.ReadAllText(Combine(GameRoot, relative));

    public byte[] ReadBytes(string relative) => File.ReadAllBytes(Combine(GameRoot, relative));

    public bool Exists(string relative) => File.Exists(Combine(GameRoot, relative));

    public PayloadManifest Manifest() =>
        new("1.0.0", "2.602.0.199", "Hedgefire", ["Hedgefire.module"], [.. _patched], [.. _files], [.. _extras], [.. Generated]);

    /// <summary>Writes <see cref="Manifest"/> into the payload folder, where the launcher reads it.</summary>
    public void WriteManifest() =>
        File.WriteAllText(System.IO.Path.Combine(PayloadRoot, HeadlessRunner.ManifestFile), JsonSerializer.Serialize(Manifest(), ManifestJson));

    public HashCache Cache() => new(CachePath);

    public static string Combine(string root, string relative) =>
        System.IO.Path.Combine(root, relative.Replace('/', System.IO.Path.DirectorySeparatorChar));

    public void Dispose() => _temp.Dispose();
}
