namespace Hedgefire.Launcher.Core.Game;

/// <summary>
/// The development PC keeps the mod kit (a Git repository) inside the game folder. There the kit's
/// own deployment owns the mod files, so the launcher never writes to the game folder.
/// </summary>
public static class DevInstall
{
    public static bool IsDevInstall(string gameRoot) => Directory.Exists(Path.Combine(gameRoot, "_Modding", ".git"));
}
