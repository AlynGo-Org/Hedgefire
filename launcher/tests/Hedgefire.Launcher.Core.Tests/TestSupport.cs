namespace Hedgefire.Launcher.Core.Tests;

/// <summary>The installed game above the kit, used read-only as a source of the real executable.</summary>
internal static class TestGame
{
    public static string Root { get; } = Find();

    /// <summary>The stock 2.602.0.199 executable: RelicCOH.exe.original when RelicCOH.exe carries a patch
    /// (Hedgefire's build 2.604.0.199 on the development PC, AGENTS.md), otherwise RelicCOH.exe.</summary>
    public static string Executable
    {
        get
        {
            var kept = Path.Combine(Root, "RelicCOH.exe.original");
            return File.Exists(kept) ? kept : Path.Combine(Root, "RelicCOH.exe");
        }
    }

    /// <summary>A copy of the stock executable whose fixed file version (the one FileVersionInfo reads) is
    /// <paramref name="version"/>; the build and revision parts stay 0.199.</summary>
    public static string WithFileVersion(string folder, Version version)
    {
        var bytes = File.ReadAllBytes(Executable);
        // The signature also occurs in the game's own code, which checks it, so look after the resource's key.
        var key = bytes.AsSpan().IndexOf(System.Text.Encoding.Unicode.GetBytes("VS_VERSION_INFO"));
        var at = key < 0 ? -1 : bytes.AsSpan(key).IndexOf(BitConverter.GetBytes(0xFEEF04BDu));
        if (at < 0)
        {
            throw new InvalidOperationException("The executable has no VS_FIXEDFILEINFO.");
        }

        at += key;

        // dwSignature, dwStrucVersion, then dwFileVersionMS = major << 16 | minor.
        BitConverter.TryWriteBytes(bytes.AsSpan(at + 8, 4), (uint)(version.Major << 16 | version.Minor));
        var path = Path.Combine(folder, $"RelicCOH-{version}.exe");
        File.WriteAllBytes(path, bytes);
        return path;
    }

    private static string Find()
    {
        var directory = new DirectoryInfo(AppContext.BaseDirectory);
        while (directory is not null && !File.Exists(Path.Combine(directory.FullName, "RelicCOH.exe")))
        {
            directory = directory.Parent;
        }

        return directory?.FullName
            ?? throw new InvalidOperationException("These tests need the installed game above the kit; RelicCOH.exe was not found.");
    }
}

/// <summary>A temporary folder removed after the test.</summary>
internal sealed class TempDir : IDisposable
{
    public TempDir(string? name = null)
    {
        Path = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "hedgefire-tests", name ?? Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(Path);
    }

    public string Path { get; }

    public void Dispose()
    {
        if (Directory.Exists(Path))
        {
            foreach (var file in Directory.EnumerateFiles(Path, "*", SearchOption.AllDirectories))
            {
                File.SetAttributes(file, FileAttributes.Normal);
            }

            Directory.Delete(Path, recursive: true);
        }
    }
}

/// <summary>A fake game folder: a copied executable and empty stand-ins for the other required files.</summary>
internal static class FakeGame
{
    public static string Create(string parent, string? executableSource = null, bool module = true, bool archive = true, string name = "game")
    {
        var root = Path.Combine(parent, name);
        Directory.CreateDirectory(root);
        File.Copy(executableSource ?? TestGame.Executable, Path.Combine(root, "RelicCOH.exe"));
        if (module)
        {
            File.WriteAllText(Path.Combine(root, "RelicCoH.module"), "[global]\n");
        }

        if (archive)
        {
            var archives = Path.Combine(root, "WW2", "Archives");
            Directory.CreateDirectory(archives);
            File.WriteAllBytes(Path.Combine(archives, "WW2Data.sga"), []);
        }

        return root;
    }
}
