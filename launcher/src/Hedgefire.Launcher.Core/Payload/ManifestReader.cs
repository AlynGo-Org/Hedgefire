using System.Text.Json;
using System.Text.RegularExpressions;
using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>Reads payload-manifest.json and refuses any path that could reach outside the mod's own files.</summary>
public static partial class ManifestReader
{
    private static readonly JsonSerializerOptions Options = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower,
        RespectNullableAnnotations = true,
    };

    public static PayloadManifest Read(string path)
    {
        PayloadManifest? manifest;
        try
        {
            manifest = JsonSerializer.Deserialize<PayloadManifest>(File.ReadAllText(path), Options);
        }
        catch (JsonException error)
        {
            throw new InvalidDataException($"The payload manifest {path} is not valid: {error.Message}", error);
        }

        if (manifest is null)
        {
            throw new InvalidDataException($"The payload manifest {path} is empty.");
        }

        Validate(manifest);
        return manifest;
    }

    internal static void Validate(PayloadManifest manifest)
    {
        if (!IsPlainName(manifest.ModFolder))
        {
            throw new InvalidDataException($"Invalid mod folder name: '{manifest.ModFolder}'.");
        }

        foreach (var descriptor in manifest.Descriptors)
        {
            if (!IsPlainName(descriptor) || !descriptor.EndsWith(".module", StringComparison.OrdinalIgnoreCase))
            {
                throw new InvalidDataException($"Invalid module descriptor: '{descriptor}'.");
            }
        }

        foreach (var file in manifest.Files.Where(file => !IsPathIn(file.Path, manifest.ModFolder) && !manifest.Descriptors.Contains(file.Path, StringComparer.OrdinalIgnoreCase)))
        {
            throw new InvalidDataException($"A payload file lies outside the mod's own files: '{file.Path}'.");
        }

        foreach (var extra in manifest.Extras.Where(file => !IsPathIn(file.Path, PayloadManifest.PatchFolder) && !IsPathIn(file.Path, PayloadManifest.PrerequisiteFolder)))
        {
            throw new InvalidDataException($"An extra file of the payload lies in no folder for it: '{extra.Path}'.");
        }

        foreach (var file in manifest.Files.Concat(manifest.Extras).Where(file => file.Size < 0 || !Sha256Pattern().IsMatch(file.Sha256)))
        {
            throw new InvalidDataException($"Invalid size or hash for '{file.Path}'.");
        }

        foreach (var made in manifest.Patched.Where(made => !IsMadeFromTheGame(made, manifest)))
        {
            throw new InvalidDataException($"Nothing of the game may be made into '{made.Path}'.");
        }

        foreach (var generated in manifest.Generated)
        {
            if (!IsPathIn(generated, manifest.ModFolder))
            {
                throw new InvalidDataException($"A generated path lies outside the mod folder: '{generated}'.");
            }
        }
    }

    private static bool IsPlainName(string name) =>
        !string.IsNullOrWhiteSpace(name) && name is not "." and not ".." && name.IndexOfAny(['/', '\\', ':']) < 0;

    /// <summary>The game's own executable, whose place Hedgefire's build takes while the player's stays beside it, or a library of the game that becomes one in the mod folder;
    /// no other program, and never the kept original, is written.</summary>
    private static bool IsMadeFromTheGame(PatchedFile made, PayloadManifest manifest) =>
        manifest.Extras.Any(extra => extra.Path == made.Patch) && IsPathIn(made.Patch, PayloadManifest.PatchFolder)
        && (IsPathIn(made.Path, manifest.ModFolder)
            ? made.Kept is null && IsPlainName(made.Base) && made.Base.EndsWith(".dll", StringComparison.OrdinalIgnoreCase)
            : made is { Path: GameProcess.Executable, Base: GameProcess.Executable, Kept: GameProcess.OriginalExecutable });

    /// <summary>A relative path with '/' separators, inside the folder, without '.', '..' or empty segments.</summary>
    private static bool IsPathIn(string path, string folder)
    {
        if (string.IsNullOrEmpty(path) || path.Contains('\\', StringComparison.Ordinal) || path.Contains(':', StringComparison.Ordinal) || path.StartsWith('/'))
        {
            return false;
        }

        var segments = path.Split('/');
        return segments.Length >= 2
            && segments.All(segment => segment.Length > 0 && segment is not "." and not "..")
            && string.Equals(segments[0], folder, StringComparison.OrdinalIgnoreCase);
    }

    [GeneratedRegex("^[0-9a-f]{64}$")]
    private static partial Regex Sha256Pattern();
}
