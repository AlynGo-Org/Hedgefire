namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Path">Relative to the game folder, with '/' separators.</param>
public sealed record PayloadFile(string Path, long Size, string Sha256);

/// <summary>
/// What a release puts in the game folder: the mod folder's files and the module descriptors in the
/// game root, each with its size and SHA-256. Generated paths (the rotated artwork aliases) are
/// rewritten on every Play and are neither verified nor deleted. Written by scripts/release.py.
/// </summary>
public sealed record PayloadManifest(
    string Version,
    string GameVersion,
    string ModFolder,
    IReadOnlyList<string> Descriptors,
    IReadOnlyList<PayloadFile> Files,
    IReadOnlyList<string> Generated);
