using System.Text.Json;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Friends;

namespace Hedgefire.Launcher.Core.Settings;

/// <param name="GameRoot">The game folder the player chose or the launcher found.</param>
/// <param name="LastArtwork">The game's artwork shown last, so the next launch shows different art.</param>
public sealed record LauncherSettings(string? GameRoot, ArtworkSelection? LastArtwork)
{
    /// <summary>The friends whose RustDesk tunnels the launcher opens, each with a port of its own.</summary>
    public IReadOnlyList<GameFriend> Friends { get; init; } = [];

    /// <summary>The picture the launcher's window showed last, so the next start shows another.</summary>
    public string? LastWindowArtwork { get; init; }

    /// <summary>The release the launcher last began to install over itself. When it starts and is still the old one, that did not work, and it does not try the same
    /// release by itself again.</summary>
    public UpdateAttempt? LastUpdateAttempt { get; init; }
}

/// <param name="Version">The release.</param>
/// <param name="TriedUtc">When it was tried.</param>
public sealed record UpdateAttempt(string Version, DateTime TriedUtc);

/// <summary>
/// The launcher's settings, in %AppData%\AlynGame\Hedgefire\settings.json (outside the Velopack
/// install folder, which updates replace). A damaged file is kept beside it as settings.json.corrupt
/// and the defaults are used; <see cref="LastLoadProblem"/> says why, for the log.
/// </summary>
public sealed class SettingsStore
{
    private static readonly JsonSerializerOptions Options = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower, WriteIndented = true };
    private static readonly LauncherSettings Defaults = new(null, null);
    private readonly string _directory;
    private readonly Lock _gate = new();

    public SettingsStore(string directory)
    {
        _directory = directory;
        FilePath = Path.Combine(directory, "settings.json");
    }

    public static string DefaultDirectory => LauncherPaths.SettingsDirectory;

    public string FilePath { get; }

    public string? LastLoadProblem { get; private set; }

    public LauncherSettings Load()
    {
        LastLoadProblem = null;
        if (!File.Exists(FilePath))
        {
            return Defaults;
        }

        try
        {
            var settings = JsonSerializer.Deserialize<LauncherSettings>(File.ReadAllText(FilePath), Options) ?? Defaults;
            return settings with { Friends = FriendBook.Repair(settings.Friends) };
        }
        catch (JsonException error)
        {
            File.Move(FilePath, FilePath + ".corrupt", overwrite: true);
            LastLoadProblem = $"The settings file was damaged and was kept as {Path.GetFileName(FilePath)}.corrupt: {error.Message}";
            return Defaults;
        }
    }

    /// <summary>
    /// Reads the file, changes a part and writes it: the window's parts each keep their own, and none writes back what
    /// another has changed since. Returns what the file holds now.
    /// </summary>
    public LauncherSettings Update(Func<LauncherSettings, LauncherSettings> change)
    {
        ArgumentNullException.ThrowIfNull(change);
        lock (_gate)
        {
            var settings = change(Load());
            Save(settings);
            return settings;
        }
    }

    public void Save(LauncherSettings settings)
    {
        Directory.CreateDirectory(_directory);
        var temporary = FilePath + ".tmp";
        File.WriteAllText(temporary, JsonSerializer.Serialize(settings, Options));
        File.Move(temporary, FilePath, overwrite: true);
    }
}
