using System.Diagnostics;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Settings;
using Hedgefire.Launcher.Core.Tests.Payload;
using Hedgefire.Launcher.Core.Updates;
using Serilog;

namespace Hedgefire.Launcher.Core.Tests.Flow;

/// <summary>A launcher flow over a temporary payload and fake game folder, with every outside effect faked.</summary>
internal sealed class FlowFixture : IDisposable
{
    private readonly TempDir _temp = new();

    public FlowFixture()
    {
        Payload.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/a.rgd", "new a").Add("Hedgefire/Data/b.rgd", "b").AddExecutablePatch(Own);
        Payload.WriteManifest();
        Game = FakeGame.Create(_temp.Path);
        SettingsDirectory = Path.Combine(_temp.Path, "settings");
        Discovered.Add(Game);
        Processes = new FakeProcesses(Events);
        Artwork = new FakeArtwork(Events);
    }

    /// <summary>The player's own executable.</summary>
    public static byte[] Own { get; } = File.ReadAllBytes(TestGame.Executable);

    public PayloadFixture Payload { get; } = new();

    public string Game { get; }

    public string ModRoot => Path.Combine(Game, "Hedgefire");

    public string SettingsDirectory { get; }

    public SettingsStore Settings => new(SettingsDirectory);

    public List<string> Discovered { get; } = [];

    public List<string> Events { get; } = [];

    public FakeUpdates Updates { get; } = new();

    public FakeProcesses Processes { get; }

    public FakePrompts Prompts { get; } = new();

    public FakeElevation Elevation { get; } = new();

    public FakeArtwork Artwork { get; }

    public bool Closed { get; private set; }

    /// <summary>The free bytes on the launcher's and on the game's drive; null: Windows does not say.</summary>
    public long? LauncherRoom { get; set; }

    public long? GameRoom { get; set; }

    public string? NotesFile { get; set; }

    public LauncherFlow Create()
    {
        var flow = new LauncherFlow(
            new LauncherFlowOptions(Payload.PayloadRoot, Path.Combine(_temp.Path, "hash-cache.json"), NotesFile, SkipMovies: false),
            Settings,
            () => Updates,
            new LauncherPorts(Processes, Prompts, Elevation, Artwork, () => Discovered, path => path == LauncherPaths.AppDirectory ? LauncherRoom : GameRoom, () =>
            {
                Events.Add("close");
                Closed = true;
            }),
            new LoggerConfiguration().CreateLogger());
        return flow;
    }

    public void MakeDevInstall() => Directory.CreateDirectory(Path.Combine(DevInstall.KitOf(Game), ".git"));

    public string Install(string relative, string content)
    {
        var path = PayloadFixture.Combine(Game, relative);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.WriteAllText(path, content);
        return path;
    }

    public string Read(string relative) => File.ReadAllText(PayloadFixture.Combine(Game, relative));

    public void Dispose()
    {
        Payload.Dispose();
        _temp.Dispose();
    }
}

internal sealed class FakeUpdates : IUpdateService
{
    public string? CurrentVersion { get; set; } = "1.0.0";

    public bool IsInstalled { get; set; } = true;

    public UpdateOffer? Offer { get; set; }

    public Exception? CheckFailure { get; set; }

    public Exception? DownloadFailure { get; set; }

    /// <summary>Holds every download until the test lets it go on, or the player leaves it.</summary>
    public bool Hold { get; set; }

    public TaskCompletionSource Downloading { get; } = new(TaskCreationOptions.RunContinuationsAsynchronously);

    public int DownloadCalls { get; private set; }

    public int RestartCalls { get; private set; }

    public Task<UpdateOffer?> CheckAsync(CancellationToken cancellationToken) =>
        CheckFailure is null ? Task.FromResult(Offer) : Task.FromException<UpdateOffer?>(CheckFailure);

    public async Task DownloadAsync(UpdateOffer offer, IProgress<int> progress, CancellationToken cancellationToken)
    {
        DownloadCalls++;
        progress.Report(40);
        Downloading.TrySetResult();
        if (Hold)
        {
            await Task.Delay(Timeout.Infinite, cancellationToken);
        }

        if (DownloadFailure is not null)
        {
            throw DownloadFailure;
        }

        progress.Report(100);
    }

    public void ApplyAndRestart(UpdateOffer offer) => RestartCalls++;

    public void ApplyAndExit(UpdateOffer offer) => throw new InvalidOperationException("The window never exits to apply.");
}

internal sealed class FakeProcesses(List<string> events) : ISystemProcesses
{
    public bool GameRunning { get; set; }

    public List<ProcessStartInfo> Started { get; } = [];

    public List<ProcessStartInfo> RanHidden { get; } = [];

    public ProcessResult HiddenResult { get; set; } = new(0, "Preparation complete. The game was not started.", "");

    public List<string> Opened { get; } = [];

    public bool IsGameRunning() => GameRunning;

    public void Start(ProcessStartInfo info)
    {
        events.Add("start");
        Started.Add(info);
    }

    public Task<ProcessResult> RunHiddenAsync(ProcessStartInfo info)
    {
        events.Add("prepare");
        RanHidden.Add(info);
        return Task.FromResult(HiddenResult);
    }

    public void OpenFolder(string path) => Opened.Add(path);
}

internal sealed class FakePrompts : ILauncherPrompts
{
    public bool TakeoverAnswer { get; set; }

    public bool ElevateAnswer { get; set; }

    public int TakeoverQuestions { get; private set; }

    public int ElevateQuestions { get; private set; }

    public Task<bool> ConfirmTakeoverAsync(string modRoot)
    {
        TakeoverQuestions++;
        return Task.FromResult(TakeoverAnswer);
    }

    public Task<bool> ConfirmElevatedSyncAsync(string gameRoot)
    {
        ElevateQuestions++;
        return Task.FromResult(ElevateAnswer);
    }
}

internal sealed class FakeElevation : IElevatedSync
{
    public HeadlessOutcome Outcome { get; set; } = new(0, "ok", null);

    public List<(string GameRoot, bool TakeOver)> Calls { get; } = [];

    public Task<HeadlessOutcome> RunAsync(string gameRoot, bool takeOver)
    {
        Calls.Add((gameRoot, takeOver));
        return Task.FromResult(Outcome);
    }
}

internal sealed class FakeArtwork(List<string> events) : IArtworkRotator
{
    public List<string> ModRoots { get; } = [];

    public ArtworkSelection Rotate(string modRoot, ArtworkSelection? previous)
    {
        events.Add("rotate");
        ModRoots.Add(modRoot);
        return new ArtworkSelection(previous?.Loading == 'a' ? 'b' : 'a', 'c');
    }
}
