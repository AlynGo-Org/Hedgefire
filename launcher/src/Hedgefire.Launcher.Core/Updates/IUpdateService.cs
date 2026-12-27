namespace Hedgefire.Launcher.Core.Updates;

/// <param name="Version">The offered release.</param>
/// <param name="Notes">Its release notes (Markdown), when the release has them.</param>
/// <param name="Size">The bytes of its whole package, which lies on this PC once it is downloaded, also when only the differences were.</param>
/// <param name="Handle">The update system's own object for this offer.</param>
public sealed record UpdateOffer(string Version, string? Notes, long Size, object Handle);

/// <summary>The launcher's self-update: the release carries the launcher and the mod files together.</summary>
public interface IUpdateService
{
    /// <summary>The installed release, or null when the launcher runs without being installed.</summary>
    string? CurrentVersion { get; }

    bool IsInstalled { get; }

    Task<UpdateOffer?> CheckAsync(CancellationToken cancellationToken);

    Task DownloadAsync(UpdateOffer offer, IProgress<int> progress, CancellationToken cancellationToken);

    /// <summary>Installs the downloaded release and starts the launcher again.</summary>
    void ApplyAndRestart(UpdateOffer offer);

    /// <summary>Headless mode: the downloaded release is installed, silently and without a restart, once this process exits.</summary>
    void ApplyAndExit(UpdateOffer offer);
}
