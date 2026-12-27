using System.Text;
using System.Text.RegularExpressions;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>
/// Reads the game's folder out of what Windows and the player keep about programs. Every record holds the full path of RelicCOH.exe somewhere in a text:
/// alone, with a suffix, inside a firewall rule or in the bytes of a shortcut.
/// </summary>
public static partial class GameHints
{
    /// <summary>The folder of the first RelicCOH.exe a text names, or null. Names such as %ProgramFiles% are resolved.</summary>
    public static string? FolderIn(string text)
    {
        ArgumentNullException.ThrowIfNull(text);
        var match = ExecutablePath().Match(text.Contains('%', StringComparison.Ordinal) ? Environment.ExpandEnvironmentVariables(text) : text);
        return match.Success ? Path.TrimEndingDirectorySeparator(match.Groups["folder"].Value) : null;
    }

    /// <summary>The same for a shortcut (.lnk), which holds its target as narrow or as wide text, at an odd or an even place.</summary>
    public static string? FolderInShortcut(byte[] data)
    {
        ArgumentNullException.ThrowIfNull(data);
        return FolderIn(Encoding.Unicode.GetString(data))
            ?? (data.Length > 1 ? FolderIn(Encoding.Unicode.GetString(data, 1, data.Length - 1)) : null)
            ?? FolderIn(Encoding.Latin1.GetString(data));
    }

    [GeneratedRegex(@"(?<folder>[A-Za-z]:\\(?:[^\\/:*?""<>|\x00-\x1F]+\\)*)RelicCOH\.exe(?![\\\w])", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant)]
    private static partial Regex ExecutablePath();
}
