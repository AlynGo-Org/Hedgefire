using System.Text.Json;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// A file in the mod folder saying the launcher installed it. A mod folder without it (copied by
/// hand, for example) is not taken over without asking the player first.
/// </summary>
public static class OwnershipMarker
{
    public const string FileName = "launcher-owned.json";

    public static bool IsOwned(string modRoot) => File.Exists(Path.Combine(modRoot, FileName));

    public static void Claim(string modRoot, string version)
    {
        Directory.CreateDirectory(modRoot);
        var marker = new Dictionary<string, string>
        {
            ["owner"] = "Hedgefire launcher",
            ["version"] = version,
            ["claimed_utc"] = DateTime.UtcNow.ToString("O", System.Globalization.CultureInfo.InvariantCulture),
        };
        File.WriteAllText(Path.Combine(modRoot, FileName), JsonSerializer.Serialize(marker));
    }
}
