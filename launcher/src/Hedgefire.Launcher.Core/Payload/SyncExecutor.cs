using System.Security.Cryptography;

namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Done">Bytes written so far, each deleted file counted as a small one.</param>
/// <param name="Total">The same for the whole plan.</param>
public sealed record SyncProgress(long Done, long Total, string Path);

/// <summary>
/// Carries out a sync plan. Each file is copied to a temporary file beside its target, checked
/// against the manifest's hash and then moved over the target in one step, so an interrupted or
/// failed sync never leaves a half-written file under its real name. Folders that held nothing but
/// deleted files go with them. The programs made of the player's own come last; before Hedgefire's
/// first takes the place of the game's executable, the player's file is kept beside it.
/// </summary>
public static class SyncExecutor
{
    public const string TemporarySuffix = ".hedgefire-tmp";

    /// <summary>A file is copied in blocks of this size, each of which moves the progress on: one archive is most of a release.</summary>
    internal const int BlockSize = 4 * 1024 * 1024;

    /// <summary>What a deletion counts for in the progress.</summary>
    internal const int DeletionWeight = 64 * 1024;

    public static void Apply(SyncPlan plan, string payloadRoot, string gameRoot, IProgress<SyncProgress>? progress, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(plan);
        if (plan.Delete.Select(relative => relative.Split('/')[0]).Distinct(StringComparer.OrdinalIgnoreCase).FirstOrDefault(folder => RepositoryGuard.Holds(Path.Combine(gameRoot, folder))) is { } guarded)
        {
            throw new InvalidDataException($"{Path.Combine(gameRoot, guarded)} holds a source repository; the launcher deletes nothing there.");
        }

        var total = plan.Copy.Sum(file => file.Size) + plan.Make.Sum(made => (long)made.Content.Length) + ((long)plan.Delete.Count * DeletionWeight);
        var done = 0L;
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
            Advance(DeletionWeight, relative);
        }

        RemoveEmptied(plan.Delete, gameRoot);
        foreach (var file in plan.Copy)
        {
            cancellationToken.ThrowIfCancellationRequested();
            Write(file.Path, () => CopyAtomically(
                SyncPlanner.Resolve(payloadRoot, file.Path),
                SyncPlanner.Resolve(gameRoot, file.Path),
                file.Sha256,
                written => Advance(written, file.Path),
                cancellationToken));
        }

        foreach (var (file, content) in plan.Make)
        {
            cancellationToken.ThrowIfCancellationRequested();
            if (file.Kept is not null)
            {
                Write(file.Kept, () => Keep(Path.Combine(gameRoot, file.Base), Path.Combine(gameRoot, file.Kept)));
            }

            var target = SyncPlanner.Resolve(gameRoot, file.Path);
            Write(file.Path, () => ReplaceAtomically(target, temporary => File.WriteAllBytes(temporary, content)));
            Advance(content.Length, file.Path);
        }

        void Advance(int weight, string path) => progress?.Report(new SyncProgress(done += weight, total, path));
    }

    /// <summary>
    /// Removes the folders the deletions left empty, up to the mod folder: a release in archives leaves
    /// none of the hundreds that a release of loose files made.
    /// </summary>
    private static void RemoveEmptied(IReadOnlyList<string> deleted, string gameRoot)
    {
        foreach (var relative in deleted)
        {
            for (var folder = Parent(relative); folder.Contains('/', StringComparison.Ordinal); folder = Parent(folder))
            {
                var path = SyncPlanner.Resolve(gameRoot, folder);
                if (!Directory.Exists(path))
                {
                    continue; // removed with an earlier file; the folder above it may be empty now
                }

                if (Directory.EnumerateFileSystemEntries(path).Any())
                {
                    break;
                }

                try
                {
                    Directory.Delete(path);
                }
                catch (IOException)
                {
                    break; // open in another program: an empty folder does no harm, a failed update would
                }
            }
        }

        static string Parent(string relative) => relative[..Math.Max(0, relative.LastIndexOf('/'))];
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

    /// <summary>Keeps the player's own file, once: a kept file is never written again. That it is the game's was proved when the plan made ours of it.</summary>
    private static void Keep(string own, string kept)
    {
        if (!File.Exists(kept))
        {
            ReplaceAtomically(kept, temporary => File.Copy(own, temporary, overwrite: true));
        }
    }

    private static void CopyAtomically(string source, string target, string sha256, Action<int> written, CancellationToken cancellationToken) =>
        ReplaceAtomically(target, temporary =>
        {
            if (!string.Equals(Copy(source, temporary, written, cancellationToken), sha256, StringComparison.OrdinalIgnoreCase))
            {
                throw new InvalidDataException($"The launcher's copy of {Path.GetFileName(source)} is damaged; reinstall or update the launcher.");
            }
        });

    /// <summary>Lets a file be written under another name beside its place, and puts it there in one step.</summary>
    private static void ReplaceAtomically(string target, Action<string> write)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        var temporary = target + TemporarySuffix;
        try
        {
            write(temporary);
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

    /// <summary>Copies a file block by block. Returns the SHA-256 of what was written.</summary>
    private static string Copy(string source, string target, Action<int> written, CancellationToken cancellationToken)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        using var from = new FileStream(source, FileMode.Open, FileAccess.Read, FileShare.Read, bufferSize: 0, FileOptions.SequentialScan);
        using var to = new FileStream(target, FileMode.Create, FileAccess.Write, FileShare.None, bufferSize: 0);
        var block = new byte[(int)Math.Clamp(from.Length, 1, BlockSize)];
        for (var read = from.Read(block); read > 0; read = from.Read(block))
        {
            cancellationToken.ThrowIfCancellationRequested();
            to.Write(block, 0, read);
            hash.AppendData(block, 0, read);
            written(read);
        }

        return Convert.ToHexStringLower(hash.GetHashAndReset());
    }
}
