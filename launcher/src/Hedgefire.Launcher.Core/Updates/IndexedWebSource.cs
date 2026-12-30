using System.Text.Json;
using Velopack;
using Velopack.Locators;
using Velopack.Logging;
using Velopack.Sources;

namespace Hedgefire.Launcher.Core.Updates;

/// <summary>Supply the full file Velopack expects, reusing compressed entries from the installed package.</summary>
internal sealed class IndexedWebSource(Uri feed, IVelopackLocator locator, Func<long, Task<bool>>? confirmFull)
    : SimpleWebSource(feed)
{
    private static readonly HttpClient Client = new();

    public override async Task DownloadReleaseEntry(IVelopackLogger logger, VelopackAsset releaseEntry, string localFile,
        Action<int> progress, CancellationToken cancelToken)
    {
        if (releaseEntry.Type != VelopackAssetType.Full)
        {
            await base.DownloadReleaseEntry(logger, releaseEntry, localFile, progress, cancelToken).ConfigureAwait(false);
            return;
        }

        string name = releaseEntry.FileName;
        if (!IsPackage(name) || releaseEntry.Size is <= 0 or > int.MaxValue || releaseEntry.SHA256 is not { Length: 64 })
        {
            throw new InvalidDataException("Invalid package in the update feed.");
        }

        try
        {
            cancelToken.ThrowIfCancellationRequested();
            var cached = locator.GetLatestLocalFullPackage();
            if (cached is null || !IsPackage(cached.FileName) || string.IsNullOrEmpty(locator.PackagesDir))
            {
                throw new InvalidDataException("No cached base package.");
            }
            string path = Path.Combine(locator.PackagesDir, cached.FileName);
            await PackageParts.RebuildAsync(Client, new Uri(BaseUri, Uri.EscapeDataString(name)), releaseEntry.Size,
                releaseEntry.SHA256, path, localFile, progress, cancelToken).ConfigureAwait(false);
            return;
        }
        catch (Exception error) when (error is FileNotFoundException or DirectoryNotFoundException or InvalidDataException
            or EndOfStreamException or JsonException or HttpRequestException or OperationCanceledException)
        {
            cancelToken.ThrowIfCancellationRequested();
            Serilog.Log.Warning(error, "Could not reuse the cached package for {Version}", releaseEntry.Version);
            if (confirmFull is null || !await confirmFull(releaseEntry.Size).ConfigureAwait(false))
            {
                throw new FullDownloadDeclinedException(error);
            }
        }
        cancelToken.ThrowIfCancellationRequested();
        await base.DownloadReleaseEntry(logger, releaseEntry, localFile, progress, cancelToken).ConfigureAwait(false);
    }

    private static bool IsPackage(string? name) =>
        !string.IsNullOrWhiteSpace(name) && name.EndsWith(".nupkg", StringComparison.OrdinalIgnoreCase)
        && name.All(c => char.IsAsciiLetterOrDigit(c) || c is '.' or '_' or '-');
}

internal sealed class FullDownloadDeclinedException(Exception error)
    : Exception("The update requires a full download.", error);
