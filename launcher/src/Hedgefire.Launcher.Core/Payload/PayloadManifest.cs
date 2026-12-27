namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Path">Relative to the game folder, or to the payload for its extras, with '/' separators.</param>
public sealed record PayloadFile(string Path, long Size, string Sha256);

/// <summary>A program of the game that a release does not carry: the launcher makes it from the player's own file and a patch.</summary>
/// <param name="Path">What is made: the game's executable, or a library in the mod folder.</param>
/// <param name="Base">The player's file in the game root it is made from.</param>
/// <param name="Kept">The name under which the player's file stays beside ours, where ours takes its place; null where it does not.</param>
/// <param name="Patch">The patch, one of the payload's extras.</param>
public sealed record PatchedFile(string Path, string Base, string? Kept, string Patch);

/// <summary>
/// What a release puts in the game folder: the mod folder's files and the module descriptors in the game root, each with its size and SHA-256, and the two programs that
/// are made there. Generated paths (the rotated artwork aliases) are rewritten on every Play and are neither verified nor deleted. Written by scripts/release.py.
/// </summary>
/// <param name="Extras">Files that stay with the launcher: the patches, and the installers it offers.</param>
public sealed record PayloadManifest(
    string Version,
    string GameVersion,
    string ModFolder,
    IReadOnlyList<string> Descriptors,
    IReadOnlyList<PatchedFile> Patched,
    IReadOnlyList<PayloadFile> Files,
    IReadOnlyList<PayloadFile> Extras,
    IReadOnlyList<string> Generated)
{
    /// <summary>The payload's folders whose files stay with the launcher.</summary>
    public const string PatchFolder = "patches";

    public const string PrerequisiteFolder = "prerequisites";
}
