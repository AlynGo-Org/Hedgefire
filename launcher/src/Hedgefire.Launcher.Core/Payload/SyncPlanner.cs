namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Copy">Payload files missing from the game folder or different there.</param>
/// <param name="Delete">Files inside the mod folder that the release does not have (relative, '/' separators).</param>
/// <param name="UpToDate">Payload files already identical in the game folder.</param>
public sealed record SyncPlan(IReadOnlyList<PayloadFile> Copy, IReadOnlyList<string> Delete, int UpToDate);

/// <summary>Compares a payload manifest with the game folder. Reads only; never looks outside the mod's own files.</summary>
public static class SyncPlanner
{
    private static readonly EnumerationOptions ModFolderFiles = new()
    {
        RecurseSubdirectories = true,
        AttributesToSkip = FileAttributes.ReparsePoint,
    };

    public static SyncPlan Plan(PayloadManifest manifest, string gameRoot, HashCache cache)
    {
        ArgumentNullException.ThrowIfNull(manifest);
        ArgumentNullException.ThrowIfNull(cache);
        var copy = new List<PayloadFile>();
        var upToDate = 0;
        foreach (var file in manifest.Files)
        {
            var target = new FileInfo(Resolve(gameRoot, file.Path));
            if (target.Exists && target.Length == file.Size && string.Equals(cache.HashOf(target), file.Sha256, StringComparison.OrdinalIgnoreCase))
            {
                upToDate++;
            }
            else
            {
                copy.Add(file);
            }
        }

        var known = new HashSet<string>(manifest.Files.Select(file => file.Path).Concat(manifest.Generated), StringComparer.OrdinalIgnoreCase);
        var marker = manifest.ModFolder + "/" + OwnershipMarker.FileName;
        var delete = new List<string>();
        var modRoot = Path.Combine(gameRoot, manifest.ModFolder);
        if (Directory.Exists(modRoot) && !RepositoryGuard.Holds(modRoot))
        {
            foreach (var path in Directory.EnumerateFiles(modRoot, "*", ModFolderFiles))
            {
                var relative = Path.GetRelativePath(gameRoot, path).Replace(Path.DirectorySeparatorChar, '/');
                if (!relative.Equals(marker, StringComparison.OrdinalIgnoreCase) && !known.Contains(relative))
                {
                    delete.Add(relative);
                }
            }
        }

        delete.Sort(StringComparer.Ordinal);
        return new SyncPlan(copy, delete, upToDate);
    }

    internal static string Resolve(string root, string relative) => Path.Combine(root, relative.Replace('/', Path.DirectorySeparatorChar));
}
