using System.ComponentModel;
using System.Diagnostics;
using System.Text.Json;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Flow;

/// <summary>The real processes of this PC.</summary>
public sealed class SystemProcesses : ISystemProcesses
{
    public bool IsGameRunning() => GameProcess.IsRunning();

    public void Start(ProcessStartInfo info) => GameProcess.Start(info);

    public async Task<ProcessResult> RunHiddenAsync(ProcessStartInfo info)
    {
        using var process = Process.Start(info) ?? throw new InvalidOperationException($"Windows did not start {info.FileName}.");

        // Both pipes are read while the program runs, so a full pipe never stalls it.
        var output = process.StandardOutput.ReadToEndAsync();
        var error = process.StandardError.ReadToEndAsync();
        await process.WaitForExitAsync().ConfigureAwait(false);
        return new ProcessResult(process.ExitCode, (await output.ConfigureAwait(false)).Trim(), (await error.ConfigureAwait(false)).Trim());
    }

    public void OpenFolder(string path)
    {
        using var explorer = Process.Start(new ProcessStartInfo(path) { UseShellExecute = true });
    }
}

/// <summary>The catalog-driven rotation of the kit (see <see cref="ArtworkRotation"/>).</summary>
public sealed class CatalogArtworkRotator(Random random) : IArtworkRotator
{
    public ArtworkSelection Rotate(string modRoot, ArtworkSelection? previous)
    {
        var selection = ArtworkRotation.Choose(previous, random);
        ArtworkRotation.Apply(modRoot, selection);
        return selection;
    }
}

/// <summary>
/// Runs this launcher again as administrator for one headless sync (design section 10.2), which also lets this
/// account write in the game folder from then on, waits for it and reads its report. Declining the Windows prompt is an outcome, not an error.
/// </summary>
public sealed class ElevatedHeadlessSync(string executable) : IElevatedSync
{
    private const int ErrorCancelled = 1223;

    public async Task<HeadlessOutcome> RunAsync(string gameRoot, bool takeOver)
    {
        var result = Path.Combine(Path.GetTempPath(), $"hedgefire-sync-{Guid.NewGuid():N}.json");
        var info = new ProcessStartInfo(executable, BuildArguments(gameRoot, result, takeOver, OperatingSystem.IsWindows() ? FolderRights.CurrentAccount() : null))
        {
            UseShellExecute = true,
            Verb = "runas",
            WindowStyle = ProcessWindowStyle.Hidden,
        };
        try
        {
            using var process = Process.Start(info) ?? throw new InvalidOperationException("Windows did not start the sync with administrator rights.");
            await process.WaitForExitAsync().ConfigureAwait(false);
            return ReadOutcome(result, process.ExitCode);
        }
        catch (Win32Exception error) when (error.NativeErrorCode == ErrorCancelled)
        {
            return new HeadlessOutcome(2, "needs_action", "Administrator rights were not granted, so the game folder could not be updated.");
        }
        finally
        {
            if (File.Exists(result))
            {
                File.Delete(result);
            }
        }
    }

    /// <summary>A command line for the shell (which takes one string): every path quoted, a trailing backslash doubled.</summary>
    /// <param name="account">Who may write in the game folder from then on.</param>
    internal static string BuildArguments(string gameRoot, string resultFile, bool takeOver, string? account) =>
        $"--headless sync --game-root {Quote(gameRoot)} --result {Quote(resultFile)}" + (takeOver ? " --take-over" : string.Empty) + (account is null ? string.Empty : $" --grant {account}");

    private static string Quote(string value) => "\"" + (value.EndsWith('\\') ? value + "\\" : value) + "\"";

    private static HeadlessOutcome ReadOutcome(string resultFile, int exitCode)
    {
        if (!File.Exists(resultFile))
        {
            return new HeadlessOutcome(exitCode == 0 ? 1 : exitCode, "error", "The sync with administrator rights left no report; see the log folder.");
        }

        try
        {
            using var report = JsonDocument.Parse(File.ReadAllText(resultFile));
            var status = report.RootElement.TryGetProperty("status", out var value) ? value.GetString() ?? "error" : "error";
            var message = report.RootElement.TryGetProperty("message", out var text) ? text.GetString() : null;
            return new HeadlessOutcome(exitCode, status, message);
        }
        catch (JsonException error)
        {
            return new HeadlessOutcome(1, "error", $"The report of the sync with administrator rights is damaged: {error.Message}");
        }
    }
}
