using Hedgefire.Launcher.Core.Settings;
using Serilog;

namespace Hedgefire.Launcher.Core.Artwork;

/// <summary>
/// The picture behind the launcher's window: one of four, one for each army of the mod, drawn anew at every start and never
/// the one of the start before (owner, 2026-12-26). The names are those of the window's assets, <c>background-NAME.jpg</c>.
/// </summary>
public static class WindowArtwork
{
    public static IReadOnlyList<string> Names { get; } = ["american", "british", "wehrmacht", "panzer-elite"];

    public static string Choose(string? previous, Random random)
    {
        ArgumentNullException.ThrowIfNull(random);
        var options = Names.Where(name => name != previous).ToArray();
        return options[random.Next(options.Length)];
    }

    /// <summary>
    /// Draws the picture of this start and remembers it in the settings. Settings that cannot be read or written cost the
    /// memory of the last picture, never the start.
    /// </summary>
    public static string Draw(SettingsStore settings, Random random, ILogger log)
    {
        ArgumentNullException.ThrowIfNull(settings);
        ArgumentNullException.ThrowIfNull(log);
        var name = Choose(null, random);
        try
        {
            settings.Update(current =>
            {
                name = Choose(current.LastWindowArtwork, random);
                return current with { LastWindowArtwork = name };
            });
            if (settings.LastLoadProblem is { } problem)
            {
                log.Warning("Settings: {Problem}", problem);
            }
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            log.Warning(error, "The window's picture could not be remembered");
        }

        return name;
    }
}
