namespace Hedgefire.Launcher.Core.Payload;

/// <param name="Path">Relative to the game folder, with '/' separators.</param>
public sealed record PayloadFile(string Path, long Size, string Sha256);

/// <summary>
/// What a release puts in the game folder: the mod folder's files, and in the game root the module
/// descriptors and Hedgefire's executable, each with its size and SHA-256. Generated paths (the
/// rotated artwork aliases) are rewritten on every Play and are neither verified nor deleted.
/// Written by scripts/release.py.
/// </summary>
/// <param name="Executable">Hedgefire's executable in the game root (Game.GameProcess.Executable), the one
/// root file besides the descriptors that a release may write.</param>
public sealed record PayloadManifest(
    string Version,
    string GameVersion,
    string ModFolder,
    IReadOnlyList<string> Descriptors,
    string Executable,
    IReadOnlyList<PayloadFile> Files,
    IReadOnlyList<string> Generated);
