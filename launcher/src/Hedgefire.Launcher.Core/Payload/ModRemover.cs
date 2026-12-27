using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Payload;

public enum RemovalOutcome
{
    /// <summary>Everything the launcher put into the game folder is gone, and the player's own executable is back.</summary>
    Removed,

    /// <summary>There is no game folder, or no mod in it.</summary>
    NothingThere,

    /// <summary>The mod folder is not the launcher's: a development install, or a copy somebody made by hand.</summary>
    LeftAlone,

    /// <summary>Windows did not let everything go: the game runs, or a file is in use.</summary>
    Failed,
}

/// <param name="Detail">What was found or done, for the log.</param>
public sealed record RemovalResult(RemovalOutcome Outcome, string Detail);

/// <summary>
/// Takes away what the launcher put into a game folder: when Windows removes the launcher, and from the old folder when the player chooses another one. Saved games and the
/// profile lie elsewhere and stay.
/// </summary>
public static class ModRemover
{
    /// <summary>Never throws for what a game folder can hold or refuse: nothing may stop the removal of the launcher.</summary>
    public static RemovalResult Remove(string? gameRoot, bool gameRuns)
    {
        if (string.IsNullOrEmpty(gameRoot) || !Directory.Exists(gameRoot))
        {
            return new RemovalResult(RemovalOutcome.NothingThere, "no game folder is known");
        }

        var modRoot = Path.Combine(gameRoot, GameProcess.ModFolder);
        try
        {
            if (!Directory.Exists(modRoot))
            {
                return new RemovalResult(RemovalOutcome.NothingThere, $"no mod in {gameRoot}");
            }

            if (File.GetAttributes(modRoot).HasFlag(FileAttributes.ReparsePoint) || DevInstall.IsDevInstall(gameRoot) || RepositoryGuard.Holds(modRoot))
            {
                return new RemovalResult(RemovalOutcome.LeftAlone, "the kit owns the files of a development install");
            }

            if (!OwnershipMarker.IsOwned(modRoot))
            {
                return new RemovalResult(RemovalOutcome.LeftAlone, $"{modRoot} was not installed by the launcher");
            }

            if (gameRuns)
            {
                return new RemovalResult(RemovalOutcome.Failed, "the game is running");
            }

            var executable = ExecutableRestorer.Restore(gameRoot);
            if (executable.Outcome == RestoreOutcome.Failed)
            {
                return new RemovalResult(RemovalOutcome.Failed, executable.Detail);
            }

            foreach (var descriptor in OwnershipMarker.Descriptors(modRoot))
            {
                Delete(Path.Combine(gameRoot, descriptor));
            }

            DeleteFolder(modRoot);
            return new RemovalResult(RemovalOutcome.Removed, $"{gameRoot} is without the mod; {executable.Detail}");
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            return new RemovalResult(RemovalOutcome.Failed, error.Message);
        }
    }

    /// <summary>The marker goes last: a folder that did not go whole is still known as the launcher's.</summary>
    private static void DeleteFolder(string modRoot)
    {
        var marker = Path.Combine(modRoot, OwnershipMarker.FileName);
        var options = new EnumerationOptions { RecurseSubdirectories = true, AttributesToSkip = FileAttributes.ReparsePoint, IgnoreInaccessible = false };
        foreach (var file in Directory.EnumerateFiles(modRoot, "*", options).Where(file => !file.Equals(marker, StringComparison.OrdinalIgnoreCase)))
        {
            Delete(file);
        }

        Delete(marker);
        Directory.Delete(modRoot, recursive: true);
    }

    private static void Delete(string file)
    {
        if (File.Exists(file))
        {
            File.SetAttributes(file, FileAttributes.Normal);
            File.Delete(file);
        }
    }
}
