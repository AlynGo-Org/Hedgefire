using System.Text.Json;

namespace Hedgefire.Launcher.Core.Updates;

/// <summary>
/// launcher-config.json beside the executable, written by scripts/release.py: where updates come
/// from, and whether the game starts without its intro movies.
/// </summary>
public sealed record LauncherConfig(string Feed, bool SkipMovies)
{
    public const string FileName = "launcher-config.json";

    private static readonly JsonSerializerOptions Options = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    public static LauncherConfig Load(string directory)
    {
        var path = Path.Combine(directory, FileName);
        if (!File.Exists(path))
        {
            throw new FileNotFoundException($"The launcher's {FileName} is missing; reinstall the launcher.", path);
        }

        LauncherConfig? config;
        try
        {
            config = JsonSerializer.Deserialize<LauncherConfig>(File.ReadAllText(path), Options);
        }
        catch (JsonException error)
        {
            throw new InvalidDataException($"The launcher's {FileName} is not valid: {error.Message}", error);
        }

        if (config is null || string.IsNullOrWhiteSpace(config.Feed))
        {
            throw new InvalidDataException($"The launcher's {FileName} names no update feed.");
        }

        return config;
    }
}
