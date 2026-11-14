using Microsoft.Win32;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>Finds candidate game folders: the saved one first, then installs found on this PC.</summary>
public static class GameLocator
{
    private static readonly string[] UninstallKeys =
    [
        @"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        @"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
    ];

    private static readonly string[] CommonFolders =
    [
        @"Games\Company Of Heroes - Tales Of Valor",
        @"Games\Company of Heroes",
        @"Program Files (x86)\THQ\Company of Heroes - Tales of Valor",
        @"Program Files (x86)\THQ\Company of Heroes",
        @"Program Files\THQ\Company of Heroes - Tales of Valor",
    ];

    /// <summary>The saved folder first, then the discovered ones; blanks and duplicates (ignoring case and a trailing separator) dropped.</summary>
    public static IReadOnlyList<string> Candidates(string? saved, IEnumerable<string> discovered)
    {
        ArgumentNullException.ThrowIfNull(discovered);
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var result = new List<string>();
        foreach (var path in discovered.Prepend(saved ?? string.Empty))
        {
            if (string.IsNullOrWhiteSpace(path))
            {
                continue;
            }

            var trimmed = Path.TrimEndingDirectorySeparator(path.Trim());
            if (seen.Add(trimmed))
            {
                result.Add(trimmed);
            }
        }

        return result;
    }

    public static string? FindFirstValid(IEnumerable<string> candidates) =>
        candidates.FirstOrDefault(candidate => GameValidator.Validate(candidate).Status == GameValidationStatus.Valid);

    /// <summary>Install folders named in the Windows uninstall registry, then common folders on every fixed drive.</summary>
    public static IEnumerable<string> Discover()
    {
        var found = new List<string>();
        if (OperatingSystem.IsWindows())
        {
            foreach (var hive in new[] { Registry.LocalMachine, Registry.CurrentUser })
            {
                foreach (var keyPath in UninstallKeys)
                {
                    using var key = hive.OpenSubKey(keyPath);
                    if (key is null)
                    {
                        continue;
                    }

                    foreach (var name in key.GetSubKeyNames())
                    {
                        using var entry = key.OpenSubKey(name);
                        if (entry?.GetValue("DisplayName") is string display
                            && display.Contains("Company of Heroes", StringComparison.OrdinalIgnoreCase)
                            && entry.GetValue("InstallLocation") is string location)
                        {
                            found.Add(location);
                        }
                    }
                }
            }
        }

        foreach (var drive in DriveInfo.GetDrives().Where(drive => drive.DriveType == DriveType.Fixed && drive.IsReady))
        {
            found.AddRange(CommonFolders.Select(folder => Path.Combine(drive.RootDirectory.FullName, folder)));
        }

        return found;
    }
}
