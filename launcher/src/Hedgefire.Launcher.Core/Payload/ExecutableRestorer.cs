using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Payload;

public enum RestoreOutcome
{
    /// <summary>The player's own executable is back under its name, and no copy is left beside it.</summary>
    Restored,

    /// <summary>There is nothing to put back: no game folder is known, or no executable was ever kept there.</summary>
    NothingKept,

    /// <summary>The game folder is not the launcher's to change: the kept file is not the game's, or the executable is no longer Hedgefire's.</summary>
    LeftAlone,

    /// <summary>Windows did not let the file be replaced: the game runs, or the folder is protected.</summary>
    Failed,
}

/// <param name="Detail">What was found or done, for the log.</param>
public sealed record RestoreResult(RestoreOutcome Outcome, string Detail);

/// <summary>
/// Puts the player's own game executable back when the launcher is removed (the owner's decision of 2026-12-27): the sync wrote Hedgefire's build
/// over it and kept it as <see cref="GameProcess.OriginalExecutable"/> (<see cref="SyncExecutor"/>). <see cref="ModRemover"/> takes away the rest.
/// </summary>
public static class ExecutableRestorer
{
    /// <summary>Never throws for what a game folder can hold or refuse: nothing may stop the removal of the launcher.</summary>
    public static RestoreResult Restore(string? gameRoot)
    {
        if (string.IsNullOrEmpty(gameRoot))
        {
            return new RestoreResult(RestoreOutcome.NothingKept, "no game folder is known");
        }

        var executable = Path.Combine(gameRoot, GameProcess.Executable);
        var original = Path.Combine(gameRoot, GameProcess.OriginalExecutable);
        try
        {
            if (DevInstall.IsDevInstall(gameRoot))
            {
                return new RestoreResult(RestoreOutcome.LeftAlone, "the kit owns the files of a development install");
            }

            if (!File.Exists(original))
            {
                return new RestoreResult(RestoreOutcome.NothingKept, $"no {GameProcess.OriginalExecutable} in {gameRoot}");
            }

            var kept = GameValidator.ReadVersion(original);
            if (!GameValidator.AcceptedVersions.Contains(kept))
            {
                return new RestoreResult(RestoreOutcome.LeftAlone, $"{GameProcess.OriginalExecutable} is version {kept}, not the game's");
            }

            // Version lookup may return 0.0.0.0 for a locked file. Treat an unreadable file as a failed removal.
            if (File.Exists(executable))
            {
                using var readable = File.OpenRead(executable);
                var current = GameValidator.ReadVersion(executable);
                if (current != GameValidator.HedgefireVersion)
                {
                    return new RestoreResult(RestoreOutcome.LeftAlone, $"{GameProcess.Executable} is version {current}, no longer Hedgefire's");
                }
            }

            if (File.Exists(executable))
            {
                File.SetAttributes(executable, FileAttributes.Normal);
            }

            // One step on one volume: the game folder never lacks an executable.
            File.Move(original, executable, overwrite: true);
            return new RestoreResult(RestoreOutcome.Restored, $"{executable} is the game's own {kept} again");
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            return new RestoreResult(RestoreOutcome.Failed, error.Message);
        }
    }
}
