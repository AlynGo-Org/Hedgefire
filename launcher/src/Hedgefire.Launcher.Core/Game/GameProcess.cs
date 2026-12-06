using System.Diagnostics;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>Starts Hedgefire's own executable with the mod, or the kit's own Start-Mod.cmd on the development PC.</summary>
public static class GameProcess
{
    /// <summary>
    /// Hedgefire's executable in the game folder: a patched copy of RelicCOH.exe that the release installs
    /// beside the original (version 2.604, the disconnect grace and the lobby's option rows;
    /// docs/game-options.md). The original RelicCOH.exe is never written.
    /// </summary>
    public const string Executable = "HedgefireCOH.exe";

    /// <summary>The processes that are the game: the original executable and Hedgefire's copy.</summary>
    public static readonly IReadOnlyList<string> ProcessNames = ["RelicCOH", "HedgefireCOH"];

    private static readonly string[] ModArguments = ["-mod", "Hedgefire", "-dev"];

    public static IReadOnlyList<string> BuildArguments(bool skipMovies) => skipMovies ? [.. ModArguments, "-nomovies"] : ModArguments;

    public static bool IsRunning()
    {
        var running = false;
        foreach (var name in ProcessNames)
        {
            var processes = Process.GetProcessesByName(name);
            foreach (var process in processes)
            {
                process.Dispose();
            }

            running |= processes.Length > 0;
        }

        return running;
    }

    /// <summary>Hedgefire's executable from the game folder, arguments passed one by one (no shell, no quoting).</summary>
    public static ProcessStartInfo CreateStartInfo(string gameRoot, bool skipMovies)
    {
        var info = new ProcessStartInfo(Path.Combine(gameRoot, Executable)) { WorkingDirectory = gameRoot, UseShellExecute = false };
        foreach (var argument in BuildArguments(skipMovies))
        {
            info.ArgumentList.Add(argument);
        }

        return info;
    }

    /// <summary>On the development PC the kit's launcher rotates the artwork and starts the deployed mod.</summary>
    public static ProcessStartInfo CreateDevKitStartInfo(string gameRoot)
    {
        var kit = Path.Combine(gameRoot, "_Modding");
        var info = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "cmd.exe")) { WorkingDirectory = kit, UseShellExecute = false };
        info.ArgumentList.Add("/c");
        info.ArgumentList.Add(Path.Combine(kit, "Start-Mod.cmd"));
        return info;
    }

    public static void Start(ProcessStartInfo info)
    {
        using var process = Process.Start(info) ?? throw new InvalidOperationException($"Windows did not start {info.FileName}.");
    }
}
