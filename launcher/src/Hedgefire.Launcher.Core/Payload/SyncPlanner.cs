using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Content">What the program becomes; made while planning, so that a file of the game that does not fit is known before anything is written.</param>
public sealed record MadeFile(PatchedFile File, byte[] Content);

/// <param name="Copy">Payload files missing from the game folder or different there.</param>
/// <param name="Make">The programs that are not in the game folder as they should be.</param>
/// <param name="Delete">Files inside the mod folder that the release does not have (relative, '/' separators).</param>
/// <param name="UpToDate">Files already right in the game folder.</param>
public sealed record SyncPlan(IReadOnlyList<PayloadFile> Copy, IReadOnlyList<MadeFile> Make, IReadOnlyList<string> Delete, int UpToDate)
{
    public int Changes => Copy.Count + Make.Count + Delete.Count;
}

/// <summary>Compares a payload with the game folder. Reads only; never looks outside the mod's own files and the two programs it changes.</summary>
public static class SyncPlanner
{
    private static readonly EnumerationOptions ModFolderFiles = new()
    {
        RecurseSubdirectories = true,
        AttributesToSkip = FileAttributes.ReparsePoint,
    };

    /// <summary>Throws <see cref="InvalidDataException"/>, in words for the player, when a program of the game is not one that Hedgefire's changes fit.</summary>
    public static SyncPlan Plan(PayloadManifest manifest, string payloadRoot, string gameRoot, HashCache cache)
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

        var make = new List<MadeFile>();
        foreach (var file in manifest.Patched)
        {
            var content = Make(file, payloadRoot, gameRoot);
            var target = new FileInfo(Resolve(gameRoot, file.Path));
            if (target.Exists && target.Length == content.Length && cache.HashOf(target).Equals(HashCache.Sha256(content), StringComparison.OrdinalIgnoreCase))
            {
                upToDate++;
            }
            else
            {
                make.Add(new MadeFile(file, content));
            }
        }

        var known = new HashSet<string>([.. manifest.Files.Select(file => file.Path), .. manifest.Patched.Select(file => file.Path), .. manifest.Generated], StringComparer.OrdinalIgnoreCase);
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
        return new SyncPlan(copy, make, delete, upToDate);
    }

    /// <summary>What a program becomes, from the player's own file: the kept one where Hedgefire's build has taken its place already.</summary>
    private static byte[] Make(PatchedFile file, string payloadRoot, string gameRoot)
    {
        var patch = GamePatch.Read(Resolve(payloadRoot, file.Patch));
        var kept = file.Kept is null ? null : Path.Combine(gameRoot, file.Kept);
        var source = kept is not null && File.Exists(kept) ? kept : Path.Combine(gameRoot, file.Base);
        if (!File.Exists(source))
        {
            throw new InvalidDataException($"The game folder has no {file.Base}. Install the game and its patch 2.602 again, then try again.");
        }

        try
        {
            return patch.Apply(File.ReadAllBytes(source));
        }
        catch (InvalidDataException error) when (source != kept && kept is not null && GameValidator.ReadVersion(source) == GameValidator.HedgefireVersion)
        {
            throw new InvalidDataException(
                $"{file.Base} in the game folder is Hedgefire's, from a copy made by hand, and the game's own file is not beside it. Put the game's own {file.Base} of version 2.602 there (or {file.Kept} from the PC the copy came from), then try again.",
                error);
        }
    }

    internal static string Resolve(string root, string relative) => Path.Combine(root, relative.Replace('/', Path.DirectorySeparatorChar));
}
