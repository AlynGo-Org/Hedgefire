using System.Text.Json;

namespace Hedgefire.Launcher.Core.Artwork;

/// <summary>
/// The branding catalog the kit's exporter writes (workspace/Hedgefire/Branding/catalog.json, read by
/// scripts/branding.py on the development PC): per surface, the variant assets and the alias paths
/// the selected variant is copied to.
/// </summary>
internal sealed record ArtworkCatalog(int Version, int LayoutRevision, string Brand, Dictionary<string, CatalogSurface> Surfaces)
{
    public const string RelativePath = "Branding/catalog.json";

    private static readonly JsonSerializerOptions Options = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    public static ArtworkCatalog Load(string modRoot)
    {
        var path = Path.Combine(modRoot, RelativePath.Replace('/', Path.DirectorySeparatorChar));
        ArtworkCatalog? catalog;
        try
        {
            catalog = JsonSerializer.Deserialize<ArtworkCatalog>(File.ReadAllText(path), Options);
        }
        catch (JsonException error)
        {
            throw new InvalidDataException($"The branding catalog is not valid: {error.Message}", error);
        }

        if (catalog is null || catalog.Version != 1 || catalog.Brand != "Hedgefire" || catalog.Surfaces is null)
        {
            throw new InvalidDataException("Unsupported branding catalog.");
        }

        return catalog;
    }
}

internal sealed record CatalogSurface(Dictionary<string, Dictionary<string, CatalogAsset>> Variants, List<CatalogTarget> Targets);

internal sealed record CatalogAsset(string Path, string Sha256, int Width, int Height);

internal sealed record CatalogTarget(string Path, string Asset);
