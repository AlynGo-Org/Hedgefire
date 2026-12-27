namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// The mod's own repository lies in the mod folder on the development PC, and a launcher takes away whatever a release does not know. So no launcher deletes
/// anything in a mod folder that holds a repository, on any PC and whatever else it thinks of the folder.
/// </summary>
public static class RepositoryGuard
{
    private const string Repository = ".git";
    private const int LevelsSearched = 2;

    /// <summary>True when the folder is a repository, or one lies up to two folders below it.</summary>
    public static bool Holds(string folder) => Holds(folder, LevelsSearched);

    private static bool Holds(string folder, int levels) =>
        Path.Exists(Path.Combine(folder, Repository))
        || (levels > 0 && Directory.Exists(folder) && Directory.EnumerateDirectories(folder).Any(child => Holds(child, levels - 1)));
}
