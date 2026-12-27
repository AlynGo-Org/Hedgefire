using System.Diagnostics;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Headless;

namespace Hedgefire.Launcher.Core.Flow;

/// <param name="ExitCode">The program's exit code.</param>
/// <param name="Output">What it wrote to standard output, trimmed.</param>
/// <param name="Error">What it wrote to standard error, trimmed.</param>
public sealed record ProcessResult(int ExitCode, string Output, string Error);

/// <summary>Processes on this PC: the running game, starting the game, a preparation run without a window, opening a folder.</summary>
public interface ISystemProcesses
{
    bool IsGameRunning();

    void Start(ProcessStartInfo info);

    /// <summary>Runs a program to its end without a window (<paramref name="info"/> redirects both outputs) and returns what it reported.</summary>
    Task<ProcessResult> RunHiddenAsync(ProcessStartInfo info);

    void OpenFolder(string path);
}

/// <summary>Questions only the player can answer; the window shows them as dialogs.</summary>
public interface ILauncherPrompts
{
    /// <summary>The mod folder exists but the launcher did not install it: may the launcher replace its files?</summary>
    Task<bool> ConfirmTakeoverAsync(string modRoot);

    /// <summary>The game folder is not writable: sync with administrator rights, and let this account write there from now on?</summary>
    Task<bool> ConfirmElevatedSyncAsync(string gameRoot);
}

/// <summary>Runs the headless sync with administrator rights and returns its outcome.</summary>
public interface IElevatedSync
{
    Task<HeadlessOutcome> RunAsync(string gameRoot, bool takeOver);
}

/// <summary>Chooses the next loading and menu art and writes it to the mod folder.</summary>
public interface IArtworkRotator
{
    ArtworkSelection Rotate(string modRoot, ArtworkSelection? previous);
}

/// <param name="PayloadRoot">The release's mod files and payload-manifest.json.</param>
/// <param name="HashCacheFile">Where installed files' hashes are cached between runs.</param>
/// <param name="NotesFile">release-notes.md of the installed release, when there is one.</param>
/// <param name="SkipMovies">Start the game with -nomovies (the intro fallback).</param>
/// <param name="LogDirectory">The folder "Open log folder" opens; defaults to <see cref="LauncherPaths.LogDirectory"/>.</param>
public sealed record LauncherFlowOptions(string PayloadRoot, string HashCacheFile, string? NotesFile, bool SkipMovies, string? LogDirectory = null);

/// <summary>Everything the flow does outside its own files, so tests can replace it.</summary>
/// <param name="FreeRoom">The free bytes on the drive of a path; null when Windows does not say.</param>
public sealed record LauncherPorts(
    ISystemProcesses Processes,
    ILauncherPrompts Prompts,
    IElevatedSync Elevation,
    IArtworkRotator Artwork,
    Func<IEnumerable<string>> DiscoverGames,
    Func<string, long?> FreeRoom,
    Action CloseLauncher);
