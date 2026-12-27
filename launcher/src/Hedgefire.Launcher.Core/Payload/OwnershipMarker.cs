using System.Text.Json;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// A file in the mod folder saying the launcher installed it. A mod folder without it (copied by
/// hand, for example) is not taken over without asking the player first.
/// </summary>
public static class OwnershipMarker
{
    public const string FileName = "launcher-owned.json";

    private const string DescriptorsKey = "descriptors";

    /// <summary>What the launcher put into the game's root before the marker named it (until 1.0.1).</summary>
    private static readonly string[] FirstDescriptors = ["Hedgefire.module", "HedgefireDLC1.module", "HedgefireDLC2.module", "HedgefireDLC3.module", "HedgefireOps.module"];

    public static bool IsOwned(string modRoot)
    {
        var path = Path.Combine(modRoot, FileName);
        if (!File.Exists(path) || File.GetAttributes(path).HasFlag(FileAttributes.ReparsePoint))
        {
            return false;
        }

        try
        {
            using var marker = JsonDocument.Parse(File.ReadAllText(path));
            return marker.RootElement.TryGetProperty("owner", out var owner) && owner.GetString() == "Hedgefire launcher";
        }
        catch (Exception error) when (error is JsonException or InvalidOperationException)
        {
            return false;
        }
    }

    /// <param name="descriptors">The files in the game's root that belong to it, for the day it is removed.</param>
    public static void Claim(string modRoot, string version, IReadOnlyList<string> descriptors)
    {
        Directory.CreateDirectory(modRoot);
        var marker = new Dictionary<string, object>
        {
            ["owner"] = "Hedgefire launcher",
            ["version"] = version,
            ["claimed_utc"] = DateTime.UtcNow.ToString("O", System.Globalization.CultureInfo.InvariantCulture),
            [DescriptorsKey] = descriptors,
        };
        File.WriteAllText(Path.Combine(modRoot, FileName), JsonSerializer.Serialize(marker));
    }

    /// <summary>The module files the launcher put into the game's root with this mod folder: plain names of our own, whatever the marker says.</summary>
    public static IReadOnlyList<string> Descriptors(string modRoot)
    {
        try
        {
            using var marker = JsonDocument.Parse(File.ReadAllText(Path.Combine(modRoot, FileName)));
            if (!marker.RootElement.TryGetProperty(DescriptorsKey, out var named))
            {
                return FirstDescriptors;
            }

            return [.. named.EnumerateArray().Select(name => name.GetString()).OfType<string>().Where(IsOurs)];
        }
        catch (Exception error) when (error is JsonException or IOException or InvalidOperationException)
        {
            return FirstDescriptors;
        }
    }

    private static bool IsOurs(string name) =>
        name.StartsWith("Hedgefire", StringComparison.OrdinalIgnoreCase) && name.EndsWith(".module", StringComparison.OrdinalIgnoreCase) && name.IndexOfAny(['/', '\\', ':']) < 0;
}
