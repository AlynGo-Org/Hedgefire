using System.Diagnostics;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>The last way to the game: a walk through the drives, the nearest folders first, not deep and not for long.</summary>
public static class DriveSearch
{
    /// <summary>Folders of Windows and of programs' own data: large, and no place for a game.</summary>
    private static readonly HashSet<string> Skipped = new(StringComparer.OrdinalIgnoreCase)
    {
        "Windows", "Windows.old", "WindowsApps", "ProgramData", "AppData", "System Volume Information", "Recovery", "PerfLogs", "MSOCache", "Config.Msi", "node_modules",
    };

    private static readonly EnumerationOptions Folders = new() { IgnoreInaccessible = true, AttributesToSkip = FileAttributes.ReparsePoint | FileAttributes.System };

    /// <summary>Folders with a RelicCOH.exe under the roots, at most <paramref name="depth"/> folders down. Ends without a word when the time is over.</summary>
    public static IEnumerable<string> Find(IEnumerable<string> roots, int depth, TimeSpan limit, CancellationToken cancellationToken)
    {
        var watch = Stopwatch.StartNew();
        var level = roots.ToList();
        for (var down = 0; level.Count > 0; down++)
        {
            var next = new List<string>();
            foreach (var folder in level)
            {
                if (cancellationToken.IsCancellationRequested || watch.Elapsed >= limit)
                {
                    yield break;
                }

                if (File.Exists(Path.Combine(folder, GameProcess.Executable)))
                {
                    yield return folder;
                }

                if (down < depth)
                {
                    next.AddRange(Children(folder));
                }
            }

            level = next;
        }
    }

    private static List<string> Children(string folder)
    {
        try
        {
            return [.. Directory.EnumerateDirectories(folder, "*", Folders).Where(child => Path.GetFileName(child) is { Length: > 0 } name && name[0] is not ('$' or '.') && !Skipped.Contains(name))];
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            return []; // gone, or not ours to read: there is no game to be found here
        }
    }
}
