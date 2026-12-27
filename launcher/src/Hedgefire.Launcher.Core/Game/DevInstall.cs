using System.Text.Json;

namespace Hedgefire.Launcher.Core.Game;

/// <param name="Folder">The game folder that holds nothing but the game and a release.</param>
/// <param name="Version">Which release.</param>
public sealed record ReleaseCopy(string Folder, string Version);

/// <summary>
/// The development PC keeps the mod's repository, the kit, in the mod's own folder: Hedgefire\Source. There the kit's
/// own deployment owns the mod files, so the launcher never writes to the game folder.
/// </summary>
public static class DevInstall
{
    /// <summary>What scripts/release_game.py leaves in a game folder it made.</summary>
    private const string ReleaseMarker = "release-game.json";

    public static string KitOf(string gameRoot) => Path.Combine(gameRoot, GameProcess.ModFolder, "Source");

    public static bool IsDevInstall(string gameRoot) => Directory.Exists(Path.Combine(KitOf(gameRoot), ".git"));

    /// <summary>
    /// The game folder with the published release that the kit keeps in local\play: only equal releases meet in a match, so an evening with friends is played from
    /// there and not from the development copy. Null when there is none.
    /// </summary>
    public static ReleaseCopy? ReleaseIn(string gameRoot)
    {
        var folder = Path.Combine(KitOf(gameRoot), "local", "play");
        var marker = Path.Combine(folder, ReleaseMarker);
        try
        {
            if (!File.Exists(marker) || !File.Exists(Path.Combine(folder, GameProcess.Executable)))
            {
                return null;
            }

            using var made = JsonDocument.Parse(File.ReadAllText(marker));
            return made.RootElement.TryGetProperty("version", out var version) && version.GetString() is { Length: > 0 } name ? new ReleaseCopy(folder, name) : null;
        }
        catch (Exception error) when (error is IOException or JsonException or InvalidOperationException or UnauthorizedAccessException)
        {
            return null;
        }
    }
}
