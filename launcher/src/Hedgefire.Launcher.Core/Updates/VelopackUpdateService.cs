using Velopack;
using Velopack.Sources;

namespace Hedgefire.Launcher.Core.Updates;

/// <summary>
/// Velopack updates from the configured feed: a GitHub repository URL uses the GitHub source; any
/// other URL or a folder is read as a static feed (releases.win.json and the packages beside it).
/// </summary>
public sealed class VelopackUpdateService : IUpdateService
{
    private readonly UpdateManager _manager;

    public VelopackUpdateService(LauncherConfig config)
    {
        ArgumentNullException.ThrowIfNull(config);
        _manager = IsGithubRepository(config.Feed)
            ? new UpdateManager(new GithubSource(config.Feed, accessToken: null, prerelease: false))
            : new UpdateManager(config.Feed);
    }

    public string? CurrentVersion => _manager.CurrentVersion?.ToString();

    public bool IsInstalled => _manager.IsInstalled;

    public async Task<UpdateOffer?> CheckAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        var info = await _manager.CheckForUpdatesAsync().ConfigureAwait(false);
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

    private static UpdateInfo Info(UpdateOffer offer)
    {
        ArgumentNullException.ThrowIfNull(offer);
        return offer.Handle as UpdateInfo ?? throw new ArgumentException("The offer did not come from this update service.", nameof(offer));
    }
}
