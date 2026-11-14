using System.Text.Json;
using Hedgefire.Launcher.Core.Artwork;

namespace Hedgefire.Launcher.Core.Settings;

/// <param name="GameRoot">The game folder the player chose or the launcher found.</param>
/// <param name="LastArtwork">The artwork shown last, so the next launch shows different art.</param>
public sealed record LauncherSettings(string? GameRoot, ArtworkSelection? LastArtwork);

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

    public SettingsStore(string directory)
    {
        _directory = directory;
        FilePath = Path.Combine(directory, "settings.json");
    }

    public static string DefaultDirectory =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "AlynGame", "Hedgefire");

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
            return JsonSerializer.Deserialize<LauncherSettings>(File.ReadAllText(FilePath), Options) ?? Defaults;
        }
        catch (JsonException error)
        {
            File.Move(FilePath, FilePath + ".corrupt", overwrite: true);
            LastLoadProblem = $"The settings file was damaged and was kept as {Path.GetFileName(FilePath)}.corrupt: {error.Message}";
            return Defaults;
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
