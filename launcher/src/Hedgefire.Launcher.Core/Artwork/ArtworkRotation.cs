using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Artwork;

public sealed record ArtworkSelection(char Loading, char Menu);

/// <summary>
/// Chooses one of three loading and one of three menu variants per launch, never the one shown last,
/// and copies the chosen variants to the catalog's alias paths. The same rules as the kit's
/// scripts/branding.py: targets only in three texture folders, sources only from Branding/, every
/// source verified by SHA-256 before anything is written.
/// </summary>
public static class ArtworkRotation
{
    public const string Variants = "abc";

    private static readonly string[] Surfaces = ["loading", "menu"];

    private static readonly string[] AllowedFolders = ["Data/art/ui/textures/textures_fe", "Data/art/ui/textures/hedgefire", "Data/scenarios"];

    private static readonly string[] AllowedExtensions = [".rgt", ".tga"];

    public static ArtworkSelection Choose(ArtworkSelection? previous, Random random)
    {
        ArgumentNullException.ThrowIfNull(random);
        return new ArtworkSelection(Pick(previous?.Loading, random), Pick(previous?.Menu, random));
    }

    /// <summary>Prepares the English titles and writes the selection's variants to their alias paths.</summary>
    public static IReadOnlyList<string> Apply(string modRoot, ArtworkSelection selection)
    {
        ArgumentNullException.ThrowIfNull(selection);
        var plan = Plan(modRoot, ArtworkCatalog.Load(modRoot), selection);
        TitleLocalization.Install(modRoot);
        foreach (var (source, target, _) in plan)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(target)!);
            var temporary = target + SyncExecutor.TemporarySuffix;
            try
            {
                File.Copy(source, temporary, overwrite: true);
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

        return plan.Select(item => item.Relative).ToList();
    }

    private static char Pick(char? previous, Random random)
    {
        var options = Variants.Where(variant => variant != previous).ToArray();
        return options[random.Next(options.Length)];
    }

    private static List<(string Source, string Target, string Relative)> Plan(string modRoot, ArtworkCatalog catalog, ArtworkSelection selection)
    {
        var plan = new List<(string, string, string)>();
        var targets = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var verified = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var surface in Surfaces)
        {
            var variant = surface == "loading" ? selection.Loading : selection.Menu;
            if (!Variants.Contains(variant, StringComparison.Ordinal) || !catalog.Surfaces.TryGetValue(surface, out var spec)
                || !spec.Variants.TryGetValue(variant.ToString(), out var assets))
            {
                throw new InvalidDataException($"The catalog has no {surface} variant '{variant}'.");
            }

            foreach (var target in spec.Targets)
            {
                var folder = target.Path.Contains('/', StringComparison.Ordinal) ? target.Path[..target.Path.LastIndexOf('/')] : string.Empty;
                if (!AllowedFolders.Contains(folder, StringComparer.Ordinal) || !AllowedExtensions.Contains(Path.GetExtension(target.Path), StringComparer.OrdinalIgnoreCase)
                    || target.Path.Contains('\\', StringComparison.Ordinal) || !targets.Add(target.Path))
                {
                    throw new InvalidDataException($"Unexpected artwork target: '{target.Path}'.");
                }

                if (!assets.TryGetValue(target.Asset, out var asset) || !asset.Path.StartsWith("Branding/", StringComparison.Ordinal)
                    || asset.Path.Contains("..", StringComparison.Ordinal) || asset.Path.Contains('\\', StringComparison.Ordinal))
                {
                    throw new InvalidDataException($"Artwork assets must come from the branding catalog: '{target.Asset}'.");
                }

                var source = Path.Combine(modRoot, asset.Path.Replace('/', Path.DirectorySeparatorChar));
                if (verified.Add(source) && !string.Equals(HashCache.Sha256(source), asset.Sha256, StringComparison.OrdinalIgnoreCase))
                {
                    throw new InvalidDataException($"Artwork asset checksum mismatch: {Path.GetFileName(source)}.");
                }

                plan.Add((source, Path.Combine(modRoot, target.Path.Replace('/', Path.DirectorySeparatorChar)), target.Path));
            }
        }

        return plan;
    }
}
