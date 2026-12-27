using System.Runtime.Versioning;
using System.Security;
using Microsoft.Win32;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>
/// Where Windows writes down the programs it has seen. The game of a friend is often not installed in Windows' sense, so the uninstall list does not know it; but it
/// was started, let through the firewall and shown in the task bar, and each of these left its full path behind.
/// </summary>
[SupportedOSPlatform("windows")]
internal static class WindowsRecords
{
    private const string Flags = @"Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags";
    private const string Uninstall = @"Microsoft\Windows\CurrentVersion\Uninstall";

    /// <summary>The games the Game Bar knows.</summary>
    public static IEnumerable<string> GameBar() =>
        SubKeys(Registry.CurrentUser, @"System\GameConfigStore\Children").Select(key => Value(key.Hive, key.Path, "MatchedExeFullPath")).OfType<string>();

    /// <summary>The programs somebody let through the firewall, which Windows asks for when the game first opens its network.</summary>
    public static IEnumerable<string> Firewall() =>
        Values(Registry.LocalMachine, @"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\FirewallRules").Select(value => value.Text).OfType<string>();

    /// <summary>The programs with a compatibility setting, or that Windows looked at for one: named by the value.</summary>
    public static IEnumerable<string> Compatibility() =>
        Values(Registry.CurrentUser, Flags + @"\Layers").Concat(Values(Registry.LocalMachine, Flags + @"\Layers")).Concat(Values(Registry.CurrentUser, Flags + @"\Compatibility Assistant\Store")).Select(value => value.Name);

    /// <summary>The programs whose names the shell keeps for the task bar.</summary>
    public static IEnumerable<string> ShellNames() =>
        Values(Registry.CurrentUser, @"Software\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache").Select(value => value.Name);

    /// <summary>The installed programs called Company of Heroes: their folder, and the icon that may lie in it.</summary>
    public static IEnumerable<string> UninstallList()
    {
        (RegistryKey Hive, string Path)[] lists = [(Registry.LocalMachine, @"SOFTWARE\WOW6432Node\" + Uninstall), (Registry.LocalMachine, @"SOFTWARE\" + Uninstall), (Registry.CurrentUser, @"SOFTWARE\" + Uninstall)];
        foreach (var key in lists.SelectMany(list => SubKeys(list.Hive, list.Path)))
        {
            if (Value(key.Hive, key.Path, "DisplayName")?.Contains("Company of Heroes", StringComparison.OrdinalIgnoreCase) == true)
            {
                if (Value(key.Hive, key.Path, "InstallLocation") is { Length: > 0 } folder)
                {
                    yield return Path.Combine(folder.Trim('"'), GameProcess.Executable);
                }

                yield return Value(key.Hive, key.Path, "DisplayIcon") ?? string.Empty;
            }
        }
    }

    private static List<(RegistryKey Hive, string Path)> SubKeys(RegistryKey hive, string path) =>
        Open(hive, path, key => key.GetSubKeyNames().Select(name => (hive, path + "\\" + name)).ToList()) ?? [];

    private static List<(string Name, string? Text)> Values(RegistryKey hive, string path) =>
        Open(hive, path, key => key.GetValueNames().Select(name => (name, key.GetValue(name) as string)).ToList()) ?? [];

    private static string? Value(RegistryKey hive, string path, string name) => Open(hive, path, key => key.GetValue(name) as string);

    /// <summary>A record that is missing or closed to us says nothing; it is one of many.</summary>
    private static T? Open<T>(RegistryKey hive, string path, Func<RegistryKey, T?> read)
    {
        try
        {
            using var key = hive.OpenSubKey(path);
            return key is null ? default : read(key);
        }
        catch (Exception error) when (error is SecurityException or UnauthorizedAccessException or IOException)
        {
            return default;
        }
    }
}
