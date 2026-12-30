using System.ComponentModel;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Payload;
using Hedgefire.Launcher.Core.Settings;
using Hedgefire.Launcher.Core.Updates;
using Serilog;

namespace Hedgefire.Launcher.Core.Flow;

/// <summary>
/// What the launcher does behind its window (design section 10). At its start it finds the game, takes a newer release if there is one and starts anew with it, and brings
/// the game folder up to the release; on Play it looks once more whether anything changed (on the development PC the kit prepares the mod), rotates the artwork, starts the
/// game and closes. Every change is published as a new <see cref="LauncherState"/>; this class shows no text and has no UI dependency.
/// </summary>
public sealed class LauncherFlow : ILauncherActions
{
    private readonly LauncherFlowOptions _options;
    private readonly SettingsStore _settingsStore;
    private readonly Func<IUpdateService> _createUpdates;
    private readonly LauncherPorts _ports;
    private readonly ILogger _log;
    private readonly Lock _gate = new();
    private LauncherState _state = new();
    private LauncherSettings _settings = new(null, null);
    /// <summary>A release lies on this PC packed and unpacked; what is already there of the old one goes only afterwards.</summary>
    private const int CopiesOfAnUpdate = 2;

    private IUpdateService? _updates;
    private UpdateOffer? _offer;
    private CancellationTokenSource? _download;
    private volatile bool _starting;
    private IReadOnlyList<string> _installedNotes = [];

    public LauncherFlow(LauncherFlowOptions options, SettingsStore settings, Func<IUpdateService> createUpdates, LauncherPorts ports, ILogger log)
    {
        _options = options;
        _settingsStore = settings;
        _createUpdates = createUpdates;
        _ports = ports;
        _log = log;
    }

    /// <summary>Raised for every new state, possibly from a worker thread; handlers must not block.</summary>
    public event EventHandler<LauncherState>? StateChanged;

    public LauncherState State
    {
        get
        {
            lock (_gate)
            {
                return _state;
            }
        }
    }

    public async Task StartAsync()
    {
        _settings = LoadSettings();
        _updates = CreateUpdates();
        var installed = _updates is { IsInstalled: true } ? _updates.CurrentVersion : null;
        _installedNotes = ReadInstalledNotes();
        Publish(state => state with
        {
            InstalledVersion = installed,
            NotesVersion = _installedNotes.Count > 0 ? installed : null,
            NotesLines = _installedNotes,
        });
        _log.Information("Hedgefire {Version} starting", installed ?? "development build");

        await Task.WhenAll(Task.Run(() => LocateGame(_settings.GameRoot)), FindUpdateAsync()).ConfigureAwait(false);
        if (!await TakeOfferAsync().ConfigureAwait(false))
        {
            await InstallAsync().ConfigureAwait(false);
        }
    }

    public async Task CheckUpdatesAsync()
    {
        await FindUpdateAsync().ConfigureAwait(false);
        await TakeOfferAsync().ConfigureAwait(false);
    }

    private async Task FindUpdateAsync()
    {
        if (_updates is null)
        {
            Publish(state => state with { Update = UpdateStatus.Failed });
            return;
        }

        if (!_updates.IsInstalled)
        {
            // A build that is not installed cannot update itself; the window shows no update state for it.
            Publish(state => state with { Update = UpdateStatus.UpToDate });
            return;
        }

        Publish(state => state with { Update = UpdateStatus.Checking });
        try
        {
            var offer = await _updates.CheckAsync(CancellationToken.None).ConfigureAwait(false);
            _offer = offer;
            if (offer is null)
            {
                Publish(state => state with
                {
                    Update = UpdateStatus.UpToDate,
                    OfferedVersion = null,
                    NotesVersion = _installedNotes.Count > 0 ? state.InstalledVersion : null,
                    NotesLines = _installedNotes,
                });
                return;
            }

            var notes = ReleaseNotes.Parse(offer.Notes);
            _log.Information("Update {Version} is available", offer.Version);
            Publish(state => state with
            {
                Update = UpdateStatus.Available,
                OfferedVersion = offer.Version,
                NotesVersion = notes.Count > 0 ? offer.Version : state.NotesVersion,
                NotesLines = notes.Count > 0 ? notes : state.NotesLines,
            });
        }
        catch (Exception error)
        {
            // Velopack documents no exception contract, and a failed check must never stop Play:
            // whatever went wrong is logged and the window offers a retry.
            _log.Warning(error, "The update check failed");
            Publish(state => state with { Update = UpdateStatus.Failed });
        }
    }

    /// <summary>Takes the release that was found, by itself. True when the launcher is about to start anew with it.</summary>
    private async Task<bool> TakeOfferAsync()
    {
        if (_offer is not { } offer || State.Update != UpdateStatus.Available)
        {
            return false;
        }

        if (_settings.LastUpdateAttempt?.Version == offer.Version)
        {
            // It was installed once and this is still the old launcher (Velopack starts the old one again when the new one does not go in). By itself once more it would
            // go in circles; the window says so and offers it.
            _log.Warning("Release {Version} was installed on {Tried} and did not stay; it is offered, not taken", offer.Version, _settings.LastUpdateAttempt.TriedUtc);
            Publish(state => state with { Update = UpdateStatus.NotInstalled });
            return false;
        }

        // The player is quicker, or plays already: it stays an offer.
        return !_starting && !_ports.Processes.IsGameRunning() && await InstallUpdateAsync(offer).ConfigureAwait(false);
    }

    public async Task UpdateAsync()
    {
        if (_offer is not { } offer)
        {
            return;
        }

        if (_ports.Processes.IsGameRunning())
        {
            Publish(state => state with { Game = GameStatus.Running });
            return;
        }

        await InstallUpdateAsync(offer).ConfigureAwait(false);
    }

    public void SkipUpdate() => _download?.Cancel();

    /// <summary>Downloads a release and starts anew with it; true when that is under way. Whatever goes wrong, the installed release stays playable.</summary>
    private async Task<bool> InstallUpdateAsync(UpdateOffer offer)
    {
        if (_updates is not { } updates || !HasRoomFor(offer))
        {
            return false;
        }

        using var download = new CancellationTokenSource();
        _download = download;
        Publish(state => state with { Update = UpdateStatus.Downloading, Progress = 0 });
        try
        {
            var progress = new ProgressReporter<int>(percent => Publish(state => state with { Progress = Math.Clamp(percent, 0, 100) / 100.0 }));
            await updates.DownloadAsync(offer, progress, download.Token).ConfigureAwait(false);
            download.Token.ThrowIfCancellationRequested();
            _download = null;
            Publish(state => state with { Update = UpdateStatus.Installing, Progress = null });
            _log.Information("Installing {Version}; the launcher restarts", offer.Version);
            // If the attempt cannot be saved, a failed restart would immediately try the same update again.
            _settings = _settingsStore.Update(settings => settings with { LastUpdateAttempt = new UpdateAttempt(offer.Version, DateTime.UtcNow) });
            updates.ApplyAndRestart(offer);
            return true;
        }
        catch (Exception error) when (download.IsCancellationRequested || error is FullDownloadDeclinedException)
        {
            _log.Information("The player left release {Version} for this time", offer.Version);
            Publish(state => state with { Update = UpdateStatus.Available, Progress = null });
            return false;
        }
        catch (Exception error)
        {
            // As for the check: any failure of the download or install is logged and offered again.
            _log.Error(error, "The update to {Version} failed", offer.Version);
            Publish(state => state with { Update = State.Update == UpdateStatus.Installing ? UpdateStatus.NotInstalled : UpdateStatus.DownloadFailed, Progress = null });
            return false;
        }
        finally
        {
            _download = null;
        }
    }

    private bool HasRoomFor(UpdateOffer offer)
    {
        var needed = offer.Size * CopiesOfAnUpdate;
        if (_ports.FreeRoom(LauncherPaths.AppDirectory) is not { } free || free >= needed)
        {
            return true;
        }

        _log.Warning("Release {Version} needs {Needed} bytes, {Free} are free", offer.Version, needed, free);
        Publish(state => state with { Update = UpdateStatus.NoRoom, UpdateNeeds = needed, UpdateDrive = Path.GetPathRoot(LauncherPaths.AppDirectory) });
        return false;
    }

    public Task PlayAsync() => State.GameRoot is not { } root ? Task.CompletedTask : StartGameAsync(root, async () =>
    {
        if (DevInstall.IsDevInstall(root))
        {
            Publish(state => state with { Game = GameStatus.Syncing, Progress = null, ErrorMessage = null });
            await PrepareDevInstallAsync(root).ConfigureAwait(false);
            return true;
        }

        if (await SyncAsync(root).ConfigureAwait(false) is not { } modRoot)
        {
            return false;
        }

        RotateArtwork(modRoot);
        return true;
    });

    public Task PlayReleaseAsync() => State.GameRoot is not { } root || DevInstall.ReleaseIn(root) is not { } release ? Task.CompletedTask : StartGameAsync(release.Folder, () =>
    {
        RotateArtwork(Path.Combine(release.Folder, GameProcess.ModFolder));
        return Task.FromResult(true);
    });

    /// <summary>Starts the game in a folder once what <paramref name="prepare"/> does is done, and closes the launcher; when that says no, everything stays as it was.</summary>
    private async Task StartGameAsync(string folder, Func<Task<bool>> prepare)
    {
        if (_ports.Processes.IsGameRunning())
        {
            Publish(state => state with { Game = GameStatus.Running });
            return;
        }

        _starting = true;
        try
        {
            await GuardAsync(folder, async () =>
            {
                if (!await prepare().ConfigureAwait(false))
                {
                    Publish(state => state with { Game = GameStatus.Ready, Progress = null });
                    return;
                }

                _ports.Processes.Start(GameProcess.CreateStartInfo(folder, _options.SkipMovies));
                _log.Information("Started the game in {GameRoot}", folder);
                Publish(state => state with { Game = GameStatus.Running, Progress = null });
                _ports.CloseLauncher();
            }).ConfigureAwait(false);
        }
        finally
        {
            _starting = false;
        }
    }

    /// <summary>Brings the game folder up to this release as soon as it is known, so that Play only has to look whether anything changed since.</summary>
    private async Task<bool> InstallAsync()
    {
        if (State is not { Game: GameStatus.Ready, GameRoot: { } root } || _starting || _ports.Processes.IsGameRunning())
        {
            return false;
        }

        var installed = false;
        await GuardAsync(root, async () =>
        {
            installed = await SyncAsync(root).ConfigureAwait(false) is not null;
            Publish(state => state with { Game = GameStatus.Ready, Progress = null });
        }).ConfigureAwait(false);
        return installed;
    }

    /// <summary>What a game folder can hold or refuse ends in the window, in words, and in the log.</summary>
    private async Task GuardAsync(string folder, Func<Task> work)
    {
        try
        {
            await work().ConfigureAwait(false);
        }
        catch (Exception error) when (error is IOException or InvalidDataException or UnauthorizedAccessException or InvalidOperationException or Win32Exception)
        {
            _log.Error(error, "The game folder {GameRoot} could not be made ready", folder);
            Publish(state => state with { Game = GameStatus.Error, ErrorMessage = error.Message, Progress = null });
        }
    }

    public async Task ChangeGameFolderAsync(string folder)
    {
        var validation = GameValidator.Validate(Path.TrimEndingDirectorySeparator(Path.GetFullPath(folder)));
        var root = validation.Status == GameValidationStatus.Valid ? validation.Root : validation.SuggestedRoot;
        if (root is not null)
        {
            var left = _settings.GameRoot;
            var before = State;
            ShowGame(root);
            var installed = await InstallAsync().ConfigureAwait(false);
            if (!installed && State.Game != GameStatus.DeveloperInstall)
            {
                if (State.Game == GameStatus.Ready)
                {
                    Publish(_ => before);
                }

                return;
            }

            if (!Remember(root))
            {
                return;
            }

            if (installed && left is not null && !string.Equals(Path.TrimEndingDirectorySeparator(Path.GetFullPath(left)), root, StringComparison.OrdinalIgnoreCase))
            {
                var removed = await Task.Run(() => ModRemover.Remove(left, _ports.Processes.IsGameRunning())).ConfigureAwait(false);
                _log.Information("The game folder used until now: {Outcome}, {Detail}", removed.Outcome, removed.Detail);
            }
        }
        else if (validation.Status == GameValidationStatus.WrongVersion)
        {
            Publish(state => state with { Game = GameStatus.WrongVersion, GameRoot = validation.Root, FoundGameVersion = validation.FoundVersion?.ToString() });
        }
        else
        {
            Publish(state => state with { Game = GameStatus.NotFound, GameRoot = null });
        }
    }

    public void OpenGameFolder()
    {
        if (State.GameRoot is { } root)
        {
            _ports.Processes.OpenFolder(root);
        }
    }

    public void OpenLogs()
    {
        var logs = _options.LogDirectory ?? LauncherPaths.LogDirectory;
        Directory.CreateDirectory(logs);
        _ports.Processes.OpenFolder(logs);
    }

    public void OpenLicences() => _ports.Processes.OpenFolder(LauncherPaths.LicencesDirectory);

    /// <summary>Called on a timer: a game that closed makes Play available again, a game that started blocks it.</summary>
    public void RefreshGameRunning()
    {
        var state = State;
        var running = _ports.Processes.IsGameRunning();
        if (state.Game == GameStatus.Running && !running && state.GameRoot is { } root)
        {
            ShowGame(root);
        }
        else if (running && state.Game is GameStatus.Ready or GameStatus.DeveloperInstall)
        {
            Publish(current => current with { Game = GameStatus.Running });
        }
    }

    /// <summary>The saved settings; when the file cannot be read (locked, no access) the defaults, so the game is searched for again.</summary>
    private LauncherSettings LoadSettings()
    {
        try
        {
            var settings = _settingsStore.Load();
            if (_settingsStore.LastLoadProblem is { } problem)
            {
                _log.Warning("Settings: {Problem}", problem);
            }

            return settings;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            _log.Warning(error, "The settings could not be read; the defaults are used");
            return new LauncherSettings(null, null);
        }
    }

    private IUpdateService? CreateUpdates()
    {
        try
        {
            return _createUpdates();
        }
        catch (Exception error) when (error is IOException or InvalidDataException)
        {
            _log.Error(error, "The update service could not be set up");
            return null;
        }
    }

    private IReadOnlyList<string> ReadInstalledNotes()
    {
        try
        {
            return ReleaseNotes.Read(_options.NotesFile);
        }
        catch (IOException error)
        {
            _log.Warning(error, "The release notes could not be read");
            return [];
        }
    }

    private void LocateGame(string? saved)
    {
        var root = saved is not null && GameValidator.Validate(saved).Status == GameValidationStatus.Valid
            ? saved
            : GameLocator.FindFirstValid(GameLocator.Candidates(saved, _ports.DiscoverGames()));
        if (root is not null)
        {
            if (!string.Equals(root, saved, StringComparison.OrdinalIgnoreCase))
            {
                Remember(root);
            }

            ShowGame(root);
            return;
        }

        if (saved is not null && GameValidator.Validate(saved) is { Status: GameValidationStatus.WrongVersion } wrong)
        {
            Publish(state => state with { Game = GameStatus.WrongVersion, GameRoot = saved, FoundGameVersion = wrong.FoundVersion?.ToString() });
            return;
        }

        _log.Information("No Company of Heroes: Tales of Valor 2.602 folder was found");
        Publish(state => state with { Game = GameStatus.NotFound, GameRoot = null });
    }

    private void ShowGame(string root)
    {
        if (_ports.Processes.IsGameRunning())
        {
            Publish(state => state with { Game = GameStatus.Running, GameRoot = root, FoundGameVersion = null, ErrorMessage = null });
            return;
        }

        if (DevInstall.IsDevInstall(root))
        {
            var (version, differences) = CompareDevInstall(root);
            Publish(state => state with
            {
                Game = GameStatus.DeveloperInstall,
                GameRoot = root,
                PayloadVersion = version,
                DevDifferences = differences,
                ReleaseCopyVersion = DevInstall.ReleaseIn(root)?.Version,
                FoundGameVersion = null,
                ErrorMessage = null,
            });
            return;
        }

        Publish(state => state with { Game = GameStatus.Ready, GameRoot = root, FoundGameVersion = null, ErrorMessage = null });
    }

    /// <summary>
    /// Developer install: how many release files are missing or different in the deployed mod.
    /// Extra deployed files (those a release excludes) are expected there and do not count.
    /// </summary>
    private (string? Version, int? Differences) CompareDevInstall(string root)
    {
        try
        {
            var manifest = ReadManifest();
            var cache = new HashCache(_options.HashCacheFile);
            var plan = SyncPlanner.Plan(manifest, _options.PayloadRoot, root, cache);
            cache.Save();
            return (manifest.Version, plan.Copy.Count + plan.Make.Count);
        }
        catch (Exception error) when (error is IOException or InvalidDataException or UnauthorizedAccessException)
        {
            _log.Warning(error, "The deployed files could not be compared with the release payload");
            return (null, null);
        }
    }

    /// <summary>
    /// Developer install: the kit's own deployment owns the mod files, so the kit prepares them (a staged
    /// artwork update, the artwork rotation and its check) without a window, and its error, if any, is shown.
    /// </summary>
    private async Task PrepareDevInstallAsync(string root)
    {
        var result = await _ports.Processes.RunHiddenAsync(GameProcess.CreateDevKitPrepareInfo(root)).ConfigureAwait(false);
        if (result.Output.Length > 0)
        {
            _log.Information("The kit's preparation reported: {Output}", result.Output);
        }

        if (result.ExitCode != 0)
        {
            // The whole report goes to the log; the window shows its last line, which names the error.
            _log.Error("The kit's preparation ended with exit code {ExitCode}: {Error}", result.ExitCode, result.Error);
            var last = result.Error.Split('\n', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries).LastOrDefault();
            throw new InvalidOperationException(last ?? $"The kit's preparation ended with exit code {result.ExitCode}.");
        }
    }

    /// <summary>Brings the game folder to the release; returns the mod folder, or null when the player declined.</summary>
    private async Task<string?> SyncAsync(string root)
    {
        Publish(state => state with { Game = GameStatus.Syncing, Progress = 0, ErrorMessage = null });
        var manifest = ReadManifest();
        var modRoot = Path.Combine(root, manifest.ModFolder);
        var takeOver = false;
        if (Directory.Exists(modRoot) && !OwnershipMarker.IsOwned(modRoot) && Directory.EnumerateFileSystemEntries(modRoot).Any())
        {
            if (!await _ports.Prompts.ConfirmTakeoverAsync(modRoot).ConfigureAwait(false))
            {
                _log.Information("The player kept the mod folder the launcher did not install");
                return null;
            }

            takeOver = true;
        }

        var cache = new HashCache(_options.HashCacheFile);
        var plan = await Task.Run(() => SyncPlanner.Plan(manifest, _options.PayloadRoot, root, cache)).ConfigureAwait(false);
        SyncRoom.Check(plan, root, _ports.FreeRoom);
        var progress = new ProgressReporter<SyncProgress>(step => Publish(state => state with { Progress = (double)step.Done / step.Total }));
        try
        {
            await Task.Run(() => SyncExecutor.Apply(plan, _options.PayloadRoot, root, progress, CancellationToken.None)).ConfigureAwait(false);
            if (takeOver || plan.Changes > 0 || !OwnershipMarker.IsOwned(modRoot))
            {
                OwnershipMarker.Claim(modRoot, manifest.Version, manifest.Descriptors);
            }
        }
        catch (SyncWriteException error) when (error.AccessDenied)
        {
            _log.Warning(error, "The game folder is not writable");
            if (!await _ports.Prompts.ConfirmElevatedSyncAsync(root).ConfigureAwait(false))
            {
                throw;
            }

            var outcome = await _ports.Elevation.RunAsync(root, takeOver).ConfigureAwait(false);
            _log.Information("Sync with administrator rights ended {Status}: {Message}", outcome.Status, outcome.Message);
            if (outcome.ExitCode != 0)
            {
                throw new IOException(outcome.Message ?? error.Message, error);
            }
        }

        cache.Save();
        _log.Information("Synced {Version}: {Copied} copied, {Made} made, {Deleted} deleted, {UpToDate} up to date", manifest.Version, plan.Copy.Count, plan.Make.Count, plan.Delete.Count, plan.UpToDate);
        return modRoot;
    }

    private void RotateArtwork(string modRoot)
    {
        try
        {
            var selection = _ports.Artwork.Rotate(modRoot, _settings.LastArtwork);
            _settings = _settingsStore.Update(settings => settings with { LastArtwork = selection });
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or InvalidDataException)
        {
            // The game still starts, showing the art it showed last.
            _log.Warning(error, "The loading and menu art was not rotated");
        }
    }

    private bool Remember(string root) => Save(settings => settings with { GameRoot = root });

    /// <summary>Settings that cannot be written hold for this run only: a game folder is searched for again next time.</summary>
    private bool Save(Func<LauncherSettings, LauncherSettings> change)
    {
        try
        {
            _settings = _settingsStore.Update(change);
            return true;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            _log.Warning(error, "The settings could not be saved");
            return false;
        }
    }

    private PayloadManifest ReadManifest() => ManifestReader.Read(Path.Combine(_options.PayloadRoot, HeadlessRunner.ManifestFile));

    private void Publish(Func<LauncherState, LauncherState> change)
    {
        // Under the lock, so that states reach the window in the order they were made.
        lock (_gate)
        {
            _state = change(_state);
            StateChanged?.Invoke(this, _state);
        }
    }

    /// <summary>Reports synchronously, so no report can arrive after the step that ended the work.</summary>
    private sealed class ProgressReporter<T>(Action<T> report) : IProgress<T>
    {
        public void Report(T value) => report(value);
    }
}
