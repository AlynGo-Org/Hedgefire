namespace Hedgefire.Launcher.Core;

/// <summary>
/// Where the launcher keeps its files (design sections 10.1 to 10.6). Settings live in
/// <see cref="Settings.SettingsStore.DefaultDirectory"/>.
/// </summary>
public static class LauncherPaths
{
    /// <summary>The launcher's own folder, replaced by every update: the executable, launcher-config.json and payload\.</summary>
    public static string AppDirectory => AppContext.BaseDirectory;

    /// <summary>The mod files of this release, laid out as in the game folder, with payload-manifest.json.</summary>
    public static string PayloadDirectory => Path.Combine(AppDirectory, "payload");

    /// <summary>%LocalAppData%\AlynGame\Hedgefire: per-machine data that updates must not replace.</summary>
    public static string LocalDataDirectory =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "AlynGame", "Hedgefire");

    public static string LogDirectory => Path.Combine(LocalDataDirectory, "logs");

    public static string HashCacheFile => Path.Combine(LocalDataDirectory, "hash-cache.json");
}
