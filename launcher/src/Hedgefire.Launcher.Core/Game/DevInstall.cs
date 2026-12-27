namespace Hedgefire.Launcher.Core.Game;

/// <summary>
/// The development PC keeps the mod's repository, the kit, in the mod's own folder: Hedgefire\Source. There the kit's
/// own deployment owns the mod files, so the launcher never writes to the game folder.
/// </summary>
public static class DevInstall
{
    public static string KitOf(string gameRoot) => Path.Combine(gameRoot, "Hedgefire", "Source");

    public static bool IsDevInstall(string gameRoot) => Directory.Exists(Path.Combine(KitOf(gameRoot), ".git"));
}
