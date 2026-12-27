using System.Diagnostics;

namespace Hedgefire.Launcher.Core.Game;

/// <summary>Starts the game's own executable with the mod; on the development PC the kit prepares the mod first, without a window.</summary>
public static class GameProcess
{
    /// <summary>
    /// The game's own executable in the game folder, which every module starts from. A release writes
    /// Hedgefire's build of it there (version 2.604: the disconnect grace and the lobby's option rows;
    /// docs/game-options.md), after keeping the player's file as <see cref="OriginalExecutable"/>.
    /// </summary>
    public const string Executable = "RelicCOH.exe";

    /// <summary>The player's own executable, kept beside Hedgefire's build before it is first written, and never written again.</summary>
    public const string OriginalExecutable = "RelicCOH.exe.original";

    /// <summary>The process that is the game, whichever build of <see cref="Executable"/> runs.</summary>
    public static readonly IReadOnlyList<string> ProcessNames = ["RelicCOH"];

    /// <summary>The mod's folder in the game folder, which is also its name on the game's command line.</summary>
    public const string ModFolder = "Hedgefire";

    private static readonly string[] ModArguments = ["-mod", ModFolder, "-dev"];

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

    /// <summary>The game's executable from the game folder, arguments passed one by one (no shell, no quoting).</summary>
    public static ProcessStartInfo CreateStartInfo(string gameRoot, bool skipMovies)
    {
        var info = new ProcessStartInfo(Path.Combine(gameRoot, Executable)) { WorkingDirectory = gameRoot, UseShellExecute = false };

        // The game draws in the screen's own pixels; without this Windows enlarges its picture on a scaled display, and what lies at the edge of the screen is cut off.
        info.Environment["__COMPAT_LAYER"] = "HIGHDPIAWARE";
        foreach (var argument in BuildArguments(skipMovies))
        {
            info.ArgumentList.Add(argument);
        }

        return info;
    }

    /// <summary>
    /// On the development PC: the kit's preparation (a staged artwork update, the artwork rotation and its
    /// check; scripts/launch-mod.py), run by the kit's Python without a window. The launcher reads what it
    /// reports and then starts the game itself.
    /// </summary>
    public static ProcessStartInfo CreateDevKitPrepareInfo(string gameRoot)
    {
        var kit = DevInstall.KitOf(gameRoot);
        var info = new ProcessStartInfo("python")
        {
            WorkingDirectory = kit,
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
        };
        info.ArgumentList.Add(Path.Combine(kit, "scripts", "launch-mod.py"));
        info.ArgumentList.Add("--prepare-only");

        // Python writes its reports in UTF-8, whatever the console's code page would be.
        info.Environment["PYTHONUTF8"] = "1";
        info.StandardOutputEncoding = System.Text.Encoding.UTF8;
        info.StandardErrorEncoding = System.Text.Encoding.UTF8;
        return info;
    }

    public static void Start(ProcessStartInfo info)
    {
        using var process = Process.Start(info) ?? throw new InvalidOperationException($"Windows did not start {info.FileName}.");
    }
}
