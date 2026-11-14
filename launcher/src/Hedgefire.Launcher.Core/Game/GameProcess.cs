using System.Diagnostics;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>Starts the game with the mod, or the kit's own Start-Mod.cmd on the development PC.</summary>
public static class GameProcess
{
    public const string ProcessName = "RelicCOH";

    private static readonly string[] ModArguments = ["-mod", "Hedgefire", "-dev"];

    public static IReadOnlyList<string> BuildArguments(bool skipMovies) => skipMovies ? [.. ModArguments, "-nomovies"] : ModArguments;

    public static bool IsRunning()
    {
        var processes = Process.GetProcessesByName(ProcessName);
        foreach (var process in processes)
        {
            process.Dispose();
        }

        return processes.Length > 0;
    }

    /// <summary>RelicCOH.exe from the game folder, arguments passed one by one (no shell, no quoting).</summary>
    public static ProcessStartInfo CreateStartInfo(string gameRoot, bool skipMovies)
    {
        var info = new ProcessStartInfo(Path.Combine(gameRoot, GameValidator.Executable)) { WorkingDirectory = gameRoot, UseShellExecute = false };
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
