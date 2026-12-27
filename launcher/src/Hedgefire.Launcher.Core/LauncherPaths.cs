namespace Hedgefire.Launcher.Core;

/// <summary>
/// Where the launcher keeps its files (design sections 10.1 to 10.6).
/// </summary>
public static class LauncherPaths
{
    private const string Publisher = "AlynGame";

    /// <summary>The folder under AlynGame that holds this launcher's settings and data.</summary>
    public static string DataName { get; } = DataNameOf(AppDirectory);

    /// <summary>The launcher's own folder, replaced by every update: the executable, launcher-config.json and payload\.</summary>
    public static string AppDirectory => AppContext.BaseDirectory;

    /// <summary>The mod files of this release, laid out as in the game folder, with payload-manifest.json.</summary>
    public static string PayloadDirectory => Path.Combine(AppDirectory, "payload");

    /// <summary>The licences of the fonts and packages the launcher is built with.</summary>
    public static string LicencesDirectory => Path.Combine(AppDirectory, "licenses");

    /// <summary>%LocalAppData%\AlynGame\Hedgefire: per-machine data that updates must not replace.</summary>
    public static string LocalDataDirectory =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), Publisher, DataName);

    /// <summary>%AppData%\AlynGame\Hedgefire: the player's settings.</summary>
    public static string SettingsDirectory =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), Publisher, DataName);

    public static string LogDirectory => Path.Combine(LocalDataDirectory, "logs");

    public static string HashCacheFile => Path.Combine(LocalDataDirectory, "hash-cache.json");

    /// <summary>
    /// "Hedgefire" for the package AlynGame.Hedgefire, installed in a folder of that name, and for a launcher that was never installed. A test package
    /// (tests/scripts/release_e2e.py, AlynGame.Hedgefire.E2E) so has data of its own and never touches the player's.
    /// </summary>
    internal static string DataNameOf(string appDirectory)
    {
        var package = Path.GetFileName(Path.GetDirectoryName(Path.TrimEndingDirectorySeparator(appDirectory)) ?? string.Empty);
        return package.StartsWith(Publisher + ".", StringComparison.Ordinal) ? package[(Publisher.Length + 1)..] : "Hedgefire";
    }
}
