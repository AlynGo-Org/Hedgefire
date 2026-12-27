namespace Hedgefire.Launcher.Core.Tests;

/// <summary>The repository these tests are built from.</summary>
internal static class TestKit
{
    public static string Root { get; } = Above(folder => File.Exists(Path.Combine(folder, "launcher", "Hedgefire.Launcher.slnx")))
        ?? throw new InvalidOperationException("The tests do not run from the repository's folders.");

    /// <summary>The nearest folder above the test's own that the condition names.</summary>
    public static string? Above(Func<string, bool> condition)
    {
        var directory = new DirectoryInfo(AppContext.BaseDirectory);
        while (directory is not null && !condition(directory.FullName))
        {
            directory = directory.Parent;
        }

        return directory?.FullName;
    }
}

/// <summary>
/// The installed game above the kit, used read-only as a source of the real executable. Where there is no game (GitHub's machines), a program of Windows
/// with the game's version number stands in for it; what needs the game's own files asks <see cref="IsInstalled"/>.
/// </summary>
internal static class TestGame
{
    private static readonly string? Installed = TestKit.Above(folder => File.Exists(Path.Combine(folder, "RelicCOH.exe")) && File.Exists(Path.Combine(folder, "RelicCoH.module")));

    private static readonly Lazy<string> StandIn = new(MakeStandIn);

    public static bool IsInstalled => Installed is not null;

    public static string Root => Installed ?? throw new InvalidOperationException("This test needs the installed game above the kit.");

    /// <summary>The stock 2.602.0.199 executable: RelicCOH.exe.original when RelicCOH.exe carries a patch
    /// (Hedgefire's build 2.604.0.199 on the development PC, AGENTS.md), otherwise RelicCOH.exe.</summary>
    public static string Executable
    {
        get
        {
            if (!IsInstalled)
            {
                return StandIn.Value;
            }

            var kept = Path.Combine(Root, "RelicCOH.exe.original");
            return File.Exists(kept) ? kept : Path.Combine(Root, "RelicCOH.exe");
        }
    }

    /// <summary>A copy of the stock executable whose fixed file version (the one FileVersionInfo reads) is
    /// <paramref name="version"/>; the build and revision parts stay 0.199.</summary>
    public static string WithFileVersion(string folder, Version version) => WithFileVersion(Executable, folder, version);

    private static string WithFileVersion(string source, string folder, Version version)
    {
        var bytes = File.ReadAllBytes(source);
        // The signature also occurs in the game's own code, which checks it, so look after the resource's key.
        var key = bytes.AsSpan().IndexOf(System.Text.Encoding.Unicode.GetBytes("VS_VERSION_INFO"));
        var at = key < 0 ? -1 : bytes.AsSpan(key).IndexOf(BitConverter.GetBytes(0xFEEF04BDu));
        if (at < 0)
        {
            throw new InvalidOperationException("The executable has no VS_FIXEDFILEINFO.");
        }

        at += key;

        // dwSignature, dwStrucVersion, then dwFileVersionMS = major << 16 | minor and dwFileVersionLS, which stays 0.199.
        BitConverter.TryWriteBytes(bytes.AsSpan(at + 8, 4), (uint)(version.Major << 16 | version.Minor));
        BitConverter.TryWriteBytes(bytes.AsSpan(at + 12, 4), 199u);
        var path = Path.Combine(folder, $"RelicCOH-{version}.exe");
        File.WriteAllBytes(path, bytes);
        return path;
    }

    private static string MakeStandIn()
    {
        var folder = Path.Combine(Path.GetTempPath(), "hedgefire-tests", $"stand-in-{Environment.ProcessId}");
        Directory.CreateDirectory(folder);
        return WithFileVersion(Path.Combine(Environment.SystemDirectory, "notepad.exe"), folder, new Version(2, 602));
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
