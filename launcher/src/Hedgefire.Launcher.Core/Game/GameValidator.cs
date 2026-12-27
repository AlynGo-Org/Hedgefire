using System.Diagnostics;

namespace Hedgefire.Launcher.Core.Game;

public enum GameValidationStatus
{
    Valid,
    NotFound,
    WrongVersion,
    MissingFiles,
}

/// <param name="Root">The folder that was checked.</param>
/// <param name="FoundVersion">The version of the executable that tells which game it is: the player's own, kept beside Hedgefire's build once that has taken its place.</param>
/// <param name="Missing">Required files that are absent, relative to the root.</param>
/// <param name="SuggestedRoot">For a folder inside a valid game folder, that game folder.</param>
public sealed record GameValidation(
    GameValidationStatus Status,
    string Root,
    Version? FoundVersion,
    IReadOnlyList<string> Missing,
    string? SuggestedRoot);

/// <summary>Decides whether a folder holds Company of Heroes: Tales of Valor 2.602, the build Hedgefire targets.</summary>
public static class GameValidator
{
    /// <summary>The game's executable, which must exist in a game folder (<see cref="GameProcess.Executable"/>).</summary>
    public const string Executable = GameProcess.Executable;

    /// <summary>The official build Hedgefire targets; the wrong-version message names it.</summary>
    public static readonly Version RequiredVersion = new(2, 602, 0, 199);

    /// <summary>The builds accepted as that game: the official one, and the same build with a longer disconnect timeout, which calls itself 2.603.0.199 and
    /// was handed to friends in 2026-11.</summary>
    public static readonly IReadOnlySet<Version> AcceptedVersions = new HashSet<Version> { RequiredVersion, new(2, 603, 0, 199) };

    /// <summary>What every build of Hedgefire's executable calls itself (config/executable-patch.json).</summary>
    public static readonly Version HedgefireVersion = new(2, 604, 0, 199);

    public static readonly IReadOnlyList<string> RequiredFiles = ["RelicCoH.module", Path.Combine("WW2", "Archives", "WW2Data.sga")];

    private const int ParentLevelsSearched = 3;

    public static GameValidation Validate(string root)
    {
        ArgumentNullException.ThrowIfNull(root);
        var executable = Path.Combine(root, Executable);
        if (!File.Exists(executable))
        {
            return new GameValidation(GameValidationStatus.NotFound, root, null, [], FindEnclosingGame(root));
        }

        // Hedgefire's build alone, without the game's beside it, is a game folder too: whether it can stay is for the sync to say, in words of its own.
        var original = Path.Combine(root, GameProcess.OriginalExecutable);
        var version = ReadVersion(File.Exists(original) ? original : executable);
        if (!AcceptedVersions.Contains(version) && (version != HedgefireVersion || File.Exists(original)))
        {
            return new GameValidation(GameValidationStatus.WrongVersion, root, version, [], null);
        }

        var missing = RequiredFiles.Where(file => !File.Exists(Path.Combine(root, file))).ToList();
        return missing.Count > 0
            ? new GameValidation(GameValidationStatus.MissingFiles, root, version, missing, null)
            : new GameValidation(GameValidationStatus.Valid, root, version, [], null);
    }

    internal static Version ReadVersion(string executable)
    {
        var info = FileVersionInfo.GetVersionInfo(executable);
        return new Version(info.FileMajorPart, info.FileMinorPart, info.FileBuildPart, info.FilePrivatePart);
    }

    private static string? FindEnclosingGame(string root)
    {
        var directory = new DirectoryInfo(Path.TrimEndingDirectorySeparator(root)).Parent;
        for (var level = 0; directory is not null && level < ParentLevelsSearched; level++, directory = directory.Parent)
        {
            if (Validate(directory.FullName).Status == GameValidationStatus.Valid)
            {
                return directory.FullName;
            }
        }

        return null;
    }
}
