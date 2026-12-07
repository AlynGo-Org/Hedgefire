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

        // Only the game's own executable, which the sync replaces with Hedgefire's build after keeping the
        // player's file; no other program, and never the kept original, is written.
        if (!string.Equals(manifest.Executable, GameProcess.Executable, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidDataException($"Invalid executable: '{manifest.Executable}'.");
        }

        foreach (var file in manifest.Files)
        {
            if (!IsModPath(file.Path, manifest.ModFolder) && !manifest.Descriptors.Contains(file.Path, StringComparer.OrdinalIgnoreCase)
                && !string.Equals(file.Path, manifest.Executable, StringComparison.OrdinalIgnoreCase))
            {
                throw new InvalidDataException($"A payload file lies outside the mod's own files: '{file.Path}'.");
            }

            if (file.Size < 0 || !Sha256Pattern().IsMatch(file.Sha256))
            {
                throw new InvalidDataException($"Invalid size or hash for '{file.Path}'.");
            }
        }

        foreach (var generated in manifest.Generated)
        {
            if (!IsModPath(generated, manifest.ModFolder))
            {
                throw new InvalidDataException($"A generated path lies outside the mod folder: '{generated}'.");
            }
        }
    }

    private static bool IsPlainName(string name) =>
        !string.IsNullOrWhiteSpace(name) && name is not "." and not ".." && name.IndexOfAny(['/', '\\', ':']) < 0;

    /// <summary>A relative path with '/' separators, inside the mod folder, without '.', '..' or empty segments.</summary>
    private static bool IsModPath(string path, string modFolder)
    {
        if (string.IsNullOrEmpty(path) || path.Contains('\\', StringComparison.Ordinal) || path.Contains(':', StringComparison.Ordinal) || path.StartsWith('/'))
        {
            return false;
        }

        var segments = path.Split('/');
        return segments.Length >= 2
            && segments.All(segment => segment.Length > 0 && segment is not "." and not "..")
            && string.Equals(segments[0], modFolder, StringComparison.OrdinalIgnoreCase);
    }

    [GeneratedRegex("^[0-9a-f]{64}$")]
    private static partial Regex Sha256Pattern();
}
