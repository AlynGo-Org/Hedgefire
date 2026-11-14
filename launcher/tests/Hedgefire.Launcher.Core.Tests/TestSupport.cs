namespace Hedgefire.Launcher.Core.Tests;

/// <summary>The installed game above the kit, used read-only as a source of the real executable.</summary>
internal static class TestGame
{
    public static string Root { get; } = Find();

    public static string Executable => Path.Combine(Root, "RelicCOH.exe");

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
