using System.Globalization;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>Whether a drive has the room for what is about to be written, asked before anything is touched.</summary>
public static class SyncRoom
{
    private const long Spare = 100L * 1024 * 1024;
    private const double Gigabyte = 1e9;

    /// <summary>The free room of the drive a path lies on, for this account; null where Windows does not say (a network folder).</summary>
    public static long? Free(string path)
    {
        try
        {
            return Path.GetPathRoot(Path.GetFullPath(path)) is { Length: > 0 } root ? new DriveInfo(root).AvailableFreeSpace : null;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or ArgumentException)
        {
            return null;
        }
    }

    /// <summary>What a sync needs beyond the room it frees: files that are replaced stand twice for a moment, one after another.</summary>
    public static long Needed(SyncPlan plan, string gameRoot)
    {
        ArgumentNullException.ThrowIfNull(plan);
        var written = plan.Copy.Select(file => (file.Path, file.Size)).Concat(plan.Make.Select(made => (made.File.Path, Size: (long)made.Content.Length))).ToList();
        if (written.Count == 0)
        {
            return 0;
        }

        var replaced = written.Select(file => file.Path).Concat(plan.Delete).Select(relative => new FileInfo(SyncPlanner.Resolve(gameRoot, relative))).Where(file => file.Exists).Sum(file => file.Length);
        return Math.Max(0, written.Sum(file => file.Size) - replaced) + written.Max(file => file.Size) + Spare;
    }

    /// <summary>Throws, in words for the player, when the drive of the game folder has too little.</summary>
    public static void Check(SyncPlan plan, string gameRoot, Func<string, long?> free)
    {
        ArgumentNullException.ThrowIfNull(free);
        var needed = Needed(plan, gameRoot);
        if (needed > 0 && free(gameRoot) is { } there && there < needed)
        {
            throw new IOException(string.Create(
                CultureInfo.CurrentCulture,
                $"Hedgefire needs {needed / Gigabyte:0.0} GB on drive {Path.GetPathRoot(gameRoot)}, and {there / Gigabyte:0.0} GB is free. Make room there, then try again."));
        }
    }
}
