using System.Text.Encodings.Web;
using System.Text.Json;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Payload;
using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Headless;

/// <param name="ExitCode">0 success, 2 something needs a person, 1 an error.</param>
/// <param name="Status">"ok", "needs_action" or "error", as written to the result file.</param>
/// <param name="Message">Why the command did not succeed, or a note; null when there is nothing to say.</param>
public sealed record HeadlessOutcome(int ExitCode, string Status, string? Message);

/// <summary>
/// Runs one headless command and writes its JSON report (see <see cref="HeadlessArgs"/>). The update
/// service is created only by the commands that need it, so a sync works without
/// launcher-config.json and a broken config is reported in the result file like any other failure.
/// </summary>
public sealed class HeadlessRunner(string payloadRoot, string hashCacheFile, Func<IUpdateService> createUpdates)
{
    public const string ManifestFile = "payload-manifest.json";

    // The report is a local file read by scripts and people, never embedded in HTML: keep paths and
    // apostrophes readable instead of \uXXXX escapes.
    private static readonly JsonSerializerOptions ReportOptions = new() { WriteIndented = true, Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

    public async Task<HeadlessOutcome> RunAsync(HeadlessArgs args, CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(args);
        var report = new Dictionary<string, object?> { ["command"] = args.Command.ToString().ToLowerInvariant() };
        int code;
        try
        {
            code = args.Command switch
            {
                HeadlessCommand.Sync => Sync(args.GameRoot, args.TakeOver, report),
                HeadlessCommand.Check => await CheckAsync(createUpdates(), report, cancellationToken).ConfigureAwait(false),
                HeadlessCommand.Update => await UpdateAsync(createUpdates(), args.ResultFile, report, cancellationToken).ConfigureAwait(false),
                _ => throw new ArgumentOutOfRangeException(nameof(args)),
            };
        }
        catch (Exception error) when (error is IOException or InvalidDataException or UnauthorizedAccessException
            or InvalidOperationException or HttpRequestException or TaskCanceledException)
        {
            report["status"] = "error";
            report["message"] = error.Message;
            code = 1;
        }

        WriteReport(args.ResultFile, report);
        return new HeadlessOutcome(code, (string)report["status"]!, report.GetValueOrDefault("message") as string);
    }

    private int Sync(string gameRoot, bool takeOver, Dictionary<string, object?> report)
    {
        var validation = GameValidator.Validate(gameRoot);
        if (validation.Status != GameValidationStatus.Valid)
        {
            return NeedsAction(report, $"Not a usable game folder: {validation.Status}.");
        }

        if (DevInstall.IsDevInstall(gameRoot))
        {
            return NeedsAction(report, "Developer install: the kit's own deployment owns the mod files here.");
        }

        var manifest = ManifestReader.Read(Path.Combine(payloadRoot, ManifestFile));
        var modRoot = Path.Combine(gameRoot, manifest.ModFolder);
        if (!takeOver && Directory.Exists(modRoot) && !OwnershipMarker.IsOwned(modRoot) && Directory.EnumerateFileSystemEntries(modRoot).Any())
        {
            return NeedsAction(report, "The mod folder exists but the launcher did not install it.");
        }

        var cache = new HashCache(hashCacheFile);
        var plan = SyncPlanner.Plan(manifest, gameRoot, cache);
        SyncExecutor.Apply(plan, payloadRoot, gameRoot, progress: null, CancellationToken.None);
        OwnershipMarker.Claim(modRoot, manifest.Version);
        cache.Save();
        report["status"] = "ok";
        report["version"] = manifest.Version;
        report["copied"] = plan.Copy.Count;
        report["deleted"] = plan.Delete.Count;
        report["up_to_date"] = plan.UpToDate;
        return 0;
    }

    private static async Task<int> CheckAsync(IUpdateService updates, Dictionary<string, object?> report, CancellationToken cancellationToken)
    {
        if (!updates.IsInstalled)
        {
            return NeedsAction(report, "The launcher is not installed, so it cannot update itself.");
        }

        var offer = await updates.CheckAsync(cancellationToken).ConfigureAwait(false);
        report["status"] = "ok";
        report["current_version"] = updates.CurrentVersion;
        report["offered_version"] = offer?.Version;
        return 0;
    }

    private static async Task<int> UpdateAsync(IUpdateService updates, string resultFile, Dictionary<string, object?> report, CancellationToken cancellationToken)
    {
        if (!updates.IsInstalled)
        {
            return NeedsAction(report, "The launcher is not installed, so it cannot update itself.");
        }

        report["current_version"] = updates.CurrentVersion;
        var offer = await updates.CheckAsync(cancellationToken).ConfigureAwait(false);
        report["status"] = "ok";
        if (offer is null)
        {
            report["message"] = "Up to date.";
            return 0;
        }

        await updates.DownloadAsync(offer, new Progress<int>(), cancellationToken).ConfigureAwait(false);
        report["applied_version"] = offer.Version;
        WriteReport(resultFile, report);  // the process exits while the update is applied
        updates.ApplyAndExit(offer);
        return 0;
    }

    private static int NeedsAction(Dictionary<string, object?> report, string message)
    {
        report["status"] = "needs_action";
        report["message"] = message;
        return 2;
    }

    private static void WriteReport(string file, Dictionary<string, object?> report)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(file))!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, ReportOptions));
    }
}
