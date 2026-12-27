namespace Hedgefire.Launcher.Core.Game;

/// <param name="Name">Which record or place it is, for the log.</param>
/// <param name="Folders">The folders it names; read only when somebody asks.</param>
public sealed record GameSource(string Name, IEnumerable<string> Folders);

/// <summary>Finds the game: the folder used last, then everything on this PC that may know it, the quick and sure ones first.</summary>
public static class GameLocator
{
    /// <summary>release-game.json, which scripts/release_game.py leaves in the game folders it makes for tests: valid games, but nobody's own.</summary>
    private const string TestMarker = "release-game.json";

    private const int WalkDepth = 4;
    private const long LargestShortcut = 64 * 1024;

    private static readonly TimeSpan WalkLimit = TimeSpan.FromSeconds(20);

    private static readonly string[] KnownFolders =
    [
        @"Games\Company Of Heroes - Tales Of Valor",
        @"Games\Company of Heroes",
        @"Company Of Heroes - Tales Of Valor",
        @"Company of Heroes",
        @"Program Files (x86)\THQ\Company of Heroes - Tales of Valor",
        @"Program Files (x86)\THQ\Company of Heroes",
        @"Program Files (x86)\Company of Heroes",
        @"Program Files\THQ\Company of Heroes - Tales of Valor",
    ];

    private static readonly EnumerationOptions Everywhere = new() { IgnoreInaccessible = true, RecurseSubdirectories = true, MaxRecursionDepth = 4 };

    /// <summary>
    /// The saved folder first, then the discovered ones; blanks, duplicates (ignoring case and a trailing separator) and the game folders of the release tests
    /// dropped. Nothing is looked for before it is asked for: the walk through the drives comes last and is seldom needed.
    /// </summary>
    public static IEnumerable<string> Candidates(string? saved, IEnumerable<string> discovered)
    {
        ArgumentNullException.ThrowIfNull(discovered);
        return Iterate(saved, discovered);

        static IEnumerable<string> Iterate(string? saved, IEnumerable<string> discovered)
        {
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            if (!string.IsNullOrWhiteSpace(saved))
            {
                var chosen = Path.TrimEndingDirectorySeparator(saved.Trim());
                seen.Add(chosen);
                yield return chosen;
            }

            foreach (var path in discovered)
            {
                var trimmed = Path.TrimEndingDirectorySeparator(path.Trim());
                if (trimmed.Length > 0 && seen.Add(trimmed) && !File.Exists(Path.Combine(trimmed, TestMarker)))
                {
                    yield return trimmed;
                }
            }
        }
    }

    public static string? FindFirstValid(IEnumerable<string> candidates) =>
        candidates.FirstOrDefault(candidate => GameValidator.Validate(candidate).Status == GameValidationStatus.Valid);

    /// <summary>Every folder the sources name, in their order.</summary>
    public static IEnumerable<string> Discover() => Sources(CancellationToken.None).SelectMany(source => source.Folders);

    /// <summary>What may know the game, in the order it is asked.</summary>
    public static IReadOnlyList<GameSource> Sources(CancellationToken cancellationToken)
    {
        if (!OperatingSystem.IsWindows())
        {
            return [];
        }

        return
        [
            new("game bar", FoldersIn(WindowsRecords.GameBar)),
            new("firewall", FoldersIn(WindowsRecords.Firewall)),
            new("compatibility", FoldersIn(WindowsRecords.Compatibility)),
            new("shell names", FoldersIn(WindowsRecords.ShellNames)),
            new("uninstall list", FoldersIn(WindowsRecords.UninstallList)),
            new("shortcuts", Shortcuts()),
            new("known folders", Drives().SelectMany(drive => KnownFolders.Select(folder => Path.Combine(drive, folder))).Where(Directory.Exists)),
            new("drives", DriveSearch.Find(Drives(), WalkDepth, WalkLimit, cancellationToken)),
        ];
    }

    /// <summary>The folders a record's texts name, read when they are asked for.</summary>
    private static IEnumerable<string> FoldersIn(Func<IEnumerable<string>> texts)
    {
        foreach (var folder in texts().Select(GameHints.FolderIn).OfType<string>().Distinct(StringComparer.OrdinalIgnoreCase))
        {
            yield return folder;
        }
    }

    private static IEnumerable<string> Drives() =>
        DriveInfo.GetDrives().Where(drive => drive.DriveType == DriveType.Fixed && drive.IsReady).Select(drive => drive.RootDirectory.FullName);

    /// <summary>Shortcuts on the desktop, in the Start menu and on the task bar that lead to the game.</summary>
    private static IEnumerable<string> Shortcuts()
    {
        string[] places =
        [
            Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),
            Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory),
            Environment.GetFolderPath(Environment.SpecialFolder.StartMenu),
            Environment.GetFolderPath(Environment.SpecialFolder.CommonStartMenu),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @"Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar"),
        ];
        foreach (var file in places.Where(Directory.Exists).SelectMany(place => new DirectoryInfo(place).EnumerateFiles("*.lnk", Everywhere)))
        {
            string? folder = null;
            try
            {
                folder = file.Length <= LargestShortcut ? GameHints.FolderInShortcut(File.ReadAllBytes(file.FullName)) : null;
            }
            catch (Exception error) when (error is IOException or UnauthorizedAccessException)
            {
                // A shortcut that cannot be read (in use, or only in the cloud) is one hint less.
            }

            if (folder is not null)
            {
                yield return folder;
            }
        }
    }
}
