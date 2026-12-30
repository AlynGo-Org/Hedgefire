using Velopack;
using Velopack.Locators;
using Velopack.Sources;

namespace Hedgefire.Launcher.Core.Updates;

/// <summary>
/// Velopack updates from the configured feed: a GitHub repository URL uses the GitHub source; any
/// other URL or a folder is read as a static feed (releases.win.json and the packages beside it).
/// </summary>
public sealed class VelopackUpdateService : IUpdateService
{
    private readonly UpdateManager _manager;
    private readonly bool _indexed;

    public VelopackUpdateService(LauncherConfig config, Func<long, Task<bool>>? confirmFull = null)
    {
        ArgumentNullException.ThrowIfNull(config);
        if (IsPublishedFeed(config.Feed))
        {
            _indexed = true;
            _manager = new UpdateManager(new IndexedWebSource(new Uri(config.Feed), VelopackLocator.Current, confirmFull));
            return;
        }
        _manager = IsGithubRepository(config.Feed)
            ? new UpdateManager(new GithubSource(config.Feed, accessToken: null, prerelease: false))
            : new UpdateManager(config.Feed);
    }

    internal VelopackUpdateService(Uri feed, IVelopackLocator locator, Func<long, Task<bool>>? confirmFull)
    {
        _indexed = true;
        _manager = new UpdateManager(new IndexedWebSource(feed, locator, confirmFull), null, locator);
    }

    public string? CurrentVersion => _manager.CurrentVersion?.ToString();

    public bool IsInstalled => _manager.IsInstalled;

    public async Task<UpdateOffer?> CheckAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        var info = await _manager.CheckForUpdatesAsync().ConfigureAwait(false);
        // The latest GitHub feed contains one delta, made against its immediate predecessor.
        // Never apply that patch to a skipped base. Ask the indexed source for the target directly.
        if (_indexed && info is not null && !IsNextPatch(CurrentVersion, info.TargetFullRelease.Version.ToString()))
        {
            info = new UpdateInfo(info.TargetFullRelease, info.IsDowngrade, null, null);
        }
        return info is null ? null : new UpdateOffer(info.TargetFullRelease.Version.ToString(), info.TargetFullRelease.NotesMarkdown, info.TargetFullRelease.Size, info);
    }

    public Task DownloadAsync(UpdateOffer offer, IProgress<int> progress, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(progress);
        return _manager.DownloadUpdatesAsync(Info(offer), progress.Report, cancellationToken);
    }

    public void ApplyAndRestart(UpdateOffer offer) => _manager.ApplyUpdatesAndRestart(Info(offer).TargetFullRelease);

    /// <summary>
    /// Headless: the updater applies the release once this process has exited, silently and without
    /// starting the launcher again, so no dialog or window ever opens.
    /// </summary>
    public void ApplyAndExit(UpdateOffer offer) =>
        _manager.WaitExitThenApplyUpdates(Info(offer).TargetFullRelease, silent: true, restart: false);

    internal static bool IsGithubRepository(string feed) =>
        Uri.TryCreate(feed, UriKind.Absolute, out var uri)
        && uri.Host.Equals("github.com", StringComparison.OrdinalIgnoreCase)
        && uri.AbsolutePath.Trim('/').Split('/').Length == 2;

    internal static bool IsPublishedFeed(string feed) =>
        Uri.TryCreate(feed, UriKind.Absolute, out var uri) && uri.Scheme == Uri.UriSchemeHttps
        && uri.Host.Equals("github.com", StringComparison.OrdinalIgnoreCase)
        && uri.AbsolutePath.EndsWith("/releases/latest/download/", StringComparison.OrdinalIgnoreCase);

    private static bool IsNextPatch(string? current, string target) =>
        Version.TryParse(current, out var a) && Version.TryParse(target, out var b)
        && b.Major == a.Major && b.Minor == a.Minor && b.Build == a.Build + 1;

    private static UpdateInfo Info(UpdateOffer offer)
    {
        ArgumentNullException.ThrowIfNull(offer);
        return offer.Handle as UpdateInfo ?? throw new ArgumentException("The offer did not come from this update service.", nameof(offer));
    }
}
