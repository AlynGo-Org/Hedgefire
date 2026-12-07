using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Payload;

public sealed record SyncProgress(int Done, int Total, string Path);

/// <summary>
/// Carries out a sync plan. Each file is copied to a temporary file beside its target, checked
/// against the manifest's hash and then moved over the target in one step, so an interrupted or
/// failed sync never leaves a half-written file under its real name. Before Hedgefire's build first
/// replaces the game's executable, the player's own file is kept beside it.
/// </summary>
public static class SyncExecutor
{
    public const string TemporarySuffix = ".hedgefire-tmp";

    public static void Apply(SyncPlan plan, string payloadRoot, string gameRoot, IProgress<SyncProgress>? progress, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(plan);
        var total = plan.Copy.Count + plan.Delete.Count;
        var done = 0;
        foreach (var relative in plan.Delete)
        {
            cancellationToken.ThrowIfCancellationRequested();
            Write(relative, () =>
            {
                var path = SyncPlanner.Resolve(gameRoot, relative);
                if (File.Exists(path))
                {
                    File.SetAttributes(path, FileAttributes.Normal);
                    File.Delete(path);
                }
            });
            progress?.Report(new SyncProgress(++done, total, relative));
        }

        foreach (var file in plan.Copy)
        {
            cancellationToken.ThrowIfCancellationRequested();
            if (string.Equals(file.Path, GameProcess.Executable, StringComparison.OrdinalIgnoreCase))
            {
                Write(GameProcess.OriginalExecutable, () => KeepOriginalExecutable(gameRoot));
            }

            Write(file.Path, () => CopyAtomically(SyncPlanner.Resolve(payloadRoot, file.Path), SyncPlanner.Resolve(gameRoot, file.Path), file.Sha256));
            progress?.Report(new SyncProgress(++done, total, file.Path));
        }
    }

    private static void Write(string relativePath, Action action)
    {
        try
        {
            action();
        }
        catch (UnauthorizedAccessException error)
        {
            throw new SyncWriteException(relativePath, error);
        }
        catch (IOException error) when (error is not SyncWriteException)
        {
            throw new SyncWriteException(relativePath, error);
        }
    }

    /// <summary>
    /// Keeps the player's executable as <see cref="GameProcess.OriginalExecutable"/>, once: a kept file is
    /// never written again, and an executable that is not the game's accepted build is neither kept nor
    /// replaced.
    /// </summary>
    private static void KeepOriginalExecutable(string gameRoot)
    {
        var original = Path.Combine(gameRoot, GameProcess.OriginalExecutable);
        if (File.Exists(original))
        {
            return;
        }

        var current = Path.Combine(gameRoot, GameProcess.Executable);
        var version = GameValidator.ReadVersion(current);
        if (!GameValidator.AcceptedVersions.Contains(version))
        {
            throw new InvalidDataException(
                $"{GameProcess.Executable} is version {version}, not the game's {GameValidator.RequiredVersion}; the launcher keeps the game's own file before it writes Hedgefire's, so it leaves this one alone.");
        }

        var temporary = original + TemporarySuffix;
        try
        {
            File.Copy(current, temporary, overwrite: true);
            File.Move(temporary, original);
        }
        finally
        {
            if (File.Exists(temporary))
            {
                File.Delete(temporary);
            }
        }
    }

    private static void CopyAtomically(string source, string target, string sha256)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        var temporary = target + TemporarySuffix;
        try
        {
            File.Copy(source, temporary, overwrite: true);
            if (!string.Equals(HashCache.Sha256(temporary), sha256, StringComparison.OrdinalIgnoreCase))
            {
                throw new InvalidDataException($"The launcher's copy of {Path.GetFileName(source)} is damaged; reinstall or update the launcher.");
            }

            if (File.Exists(target) && File.GetAttributes(target).HasFlag(FileAttributes.ReadOnly))
            {
                File.SetAttributes(target, FileAttributes.Normal);
            }

            File.Move(temporary, target, overwrite: true);
        }
        finally
        {
            if (File.Exists(temporary))
            {
                File.Delete(temporary);
            }
        }
    }
}
