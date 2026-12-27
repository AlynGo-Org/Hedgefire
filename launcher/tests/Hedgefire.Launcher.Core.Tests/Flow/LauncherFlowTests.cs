using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Payload;
using Hedgefire.Launcher.Core.Tests.Payload;
using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Tests.Flow;

public sealed class LauncherFlowTests : IDisposable
{
    private readonly FlowFixture _fixture = new();

    public void Dispose() => _fixture.Dispose();

    [Fact]
    public async Task Start_NoSavedFolder_LocatesOrAsks()
    {
        _fixture.Discovered.Insert(0, Path.Combine(_fixture.Game, "missing"));
        var flow = _fixture.Create();

        await flow.StartAsync();

        Assert.Equal(GameStatus.Ready, flow.State.Game);
        Assert.Equal(_fixture.Game, flow.State.GameRoot);
        Assert.Equal(_fixture.Game, _fixture.Settings.Load().GameRoot);

        using var nothingFound = new FlowFixture();
        nothingFound.Discovered.Clear();
        var asking = nothingFound.Create();

        await asking.StartAsync();

        Assert.Equal(GameStatus.NotFound, asking.State.Game);
        Assert.Null(asking.State.GameRoot);
    }

    [Fact]
    public async Task Start_LockedSettings_StillFindsTheGame()
    {
        Directory.CreateDirectory(_fixture.SettingsDirectory);
        var settings = Path.Combine(_fixture.SettingsDirectory, "settings.json");
        File.WriteAllText(settings, "{}");
        var flow = _fixture.Create();

        using (File.Open(settings, FileMode.Open, FileAccess.Read, FileShare.None))
        {
            await flow.StartAsync();
        }

        Assert.Equal(GameStatus.Ready, flow.State.Game);
    }

    [Fact]
    public async Task Start_DevInstall_NeverWritesAndReportsMatch()
    {
        _fixture.MakeDevInstall();
        File.Copy(TestGame.Executable, Path.Combine(_fixture.Game, GameProcess.OriginalExecutable));
        _fixture.Install("Hedgefire.module", "[global]");
        File.WriteAllBytes(Path.Combine(_fixture.Game, GameProcess.Executable), TestPatch.Result(FlowFixture.Own));
        _fixture.Install("Hedgefire/Data/a.rgd", "old a");
        _fixture.Install("Hedgefire/Data/b.rgd", "b");
        _fixture.Install("Hedgefire/Data/river.sgb", "excluded from the release");
        var flow = _fixture.Create();

        await flow.StartAsync();

        Assert.Equal(GameStatus.DeveloperInstall, flow.State.Game);
        Assert.Equal("1.0.0", flow.State.PayloadVersion);
        Assert.Equal(1, flow.State.DevDifferences);
        Assert.Equal("old a", _fixture.Read("Hedgefire/Data/a.rgd"));
        Assert.False(OwnershipMarker.IsOwned(_fixture.ModRoot));
    }

    [Fact]
    public async Task Play_DevInstall_PreparesWithoutAWindowThenStartsTheGameItself()
    {
        _fixture.MakeDevInstall();
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.PlayAsync();

        var prepared = Assert.Single(_fixture.Processes.RanHidden);
        Assert.Equal([Path.Combine(_fixture.Game, "Hedgefire", "Source", "scripts", "launch-mod.py"), "--prepare-only"], prepared.ArgumentList);
        Assert.True(prepared.CreateNoWindow);
        var started = Assert.Single(_fixture.Processes.Started);
        Assert.Equal(Path.Combine(_fixture.Game, "RelicCOH.exe"), started.FileName);
        Assert.Equal(["-mod", "Hedgefire", "-dev"], started.ArgumentList);
        Assert.Equal(["prepare", "start", "close"], _fixture.Events);
        Assert.Equal(GameStatus.Running, flow.State.Game);
        Assert.Equal(["Source"], Directory.EnumerateFileSystemEntries(_fixture.ModRoot).Select(Path.GetFileName));
    }

    [Fact]
    public async Task Play_DevInstall_FailedPreparationShowsItsErrorAndStartsNothing()
    {
        _fixture.MakeDevInstall();
        _fixture.Processes.HiddenResult = new ProcessResult(1, "", "Unable to prepare Hedgefire: the staged branding update does not match its source catalog.");
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.PlayAsync();

        Assert.Equal(GameStatus.Error, flow.State.Game);
        Assert.Equal("Unable to prepare Hedgefire: the staged branding update does not match its source catalog.", flow.State.ErrorMessage);
        Assert.Empty(_fixture.Processes.Started);
        Assert.False(_fixture.Closed);
    }

    [Fact]
    public async Task Play_DevInstall_TracebackShowsItsLastLineAndAnEmptyReportItsExitCode()
    {
        _fixture.MakeDevInstall();
        _fixture.Processes.HiddenResult = new ProcessResult(1, "", "Traceback (most recent call last):\r\n  File \"launch-mod.py\", line 7, in <module>\r\nModuleNotFoundError: No module named 'branding'\r\n");
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.PlayAsync();

        Assert.Equal("ModuleNotFoundError: No module named 'branding'", flow.State.ErrorMessage);

        _fixture.Processes.HiddenResult = new ProcessResult(9009, "", "");
        await flow.PlayAsync();

        Assert.Equal(GameStatus.Error, flow.State.Game);
        Assert.Contains("9009", flow.State.ErrorMessage, StringComparison.Ordinal);
        Assert.Empty(_fixture.Processes.Started);
    }

    [Fact]
    public async Task Start_Offline_StaysPlayable()
    {
        _fixture.Updates.CheckFailure = new HttpRequestException("No route to the update server.");
        var flow = _fixture.Create();

        await flow.StartAsync();

        Assert.Equal(UpdateStatus.Failed, flow.State.Update);
        Assert.Equal(GameStatus.Ready, flow.State.Game);

        await flow.PlayAsync();

        Assert.Single(_fixture.Processes.Started);
    }

    [Fact]
    public async Task Play_SyncsRotatesStartsThenCloses()
    {
        _fixture.Install("Hedgefire/Data/a.rgd", "old a");
        OwnershipMarker.Claim(_fixture.ModRoot, "0.9.0");
        _fixture.Install("Hedgefire/Data/stale.rgd", "removed by this release");
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.PlayAsync();

        Assert.Equal("new a", _fixture.Read("Hedgefire/Data/a.rgd"));
        Assert.Equal("b", _fixture.Read("Hedgefire/Data/b.rgd"));
        Assert.False(File.Exists(Path.Combine(_fixture.ModRoot, "Data", "stale.rgd")));
        Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        Assert.Equal(["rotate", "start", "close"], _fixture.Events);
        Assert.Equal([_fixture.ModRoot], _fixture.Artwork.ModRoots);
        Assert.NotNull(_fixture.Settings.Load().LastArtwork);
        Assert.Equal(TestPatch.Result(FlowFixture.Own), File.ReadAllBytes(Path.Combine(_fixture.Game, GameProcess.Executable)));
        Assert.Equal(FlowFixture.Own, File.ReadAllBytes(Path.Combine(_fixture.Game, GameProcess.OriginalExecutable)));
        var started = Assert.Single(_fixture.Processes.Started);
        Assert.Equal(Path.Combine(_fixture.Game, GameProcess.Executable), started.FileName);
        Assert.Equal(["-mod", "Hedgefire", "-dev"], started.ArgumentList);
    }

    [Fact]
    public async Task Play_GameRunning_IsRefused()
    {
        var flow = _fixture.Create();
        await flow.StartAsync();
        _fixture.Processes.GameRunning = true;

        await flow.PlayAsync();

        Assert.Equal(GameStatus.Running, flow.State.Game);
        Assert.Empty(_fixture.Processes.Started);
        Assert.False(Directory.Exists(_fixture.ModRoot));
        Assert.False(_fixture.Closed);
    }

    [Fact]
    public async Task GameExit_ReturnsToReady()
    {
        _fixture.Processes.GameRunning = true;
        var flow = _fixture.Create();
        await flow.StartAsync();
        Assert.Equal(GameStatus.Running, flow.State.Game);

        _fixture.Processes.GameRunning = false;
        flow.RefreshGameRunning();

        Assert.Equal(GameStatus.Ready, flow.State.Game);
    }

    [Fact]
    public async Task Play_WithUpdateOffered_LaunchesInstalled()
    {
        _fixture.Updates.Offer = new UpdateOffer("1.1.0", "- Two new maps", new object());
        var flow = _fixture.Create();
        await flow.StartAsync();
        Assert.Equal(UpdateStatus.Available, flow.State.Update);

        await flow.PlayAsync();

        Assert.Equal(0, _fixture.Updates.DownloadCalls);
        Assert.Single(_fixture.Processes.Started);
        Assert.True(_fixture.Closed);
    }

    [Fact]
    public async Task Update_WhileGameRunning_IsRefused()
    {
        _fixture.Updates.Offer = new UpdateOffer("1.1.0", null, new object());
        var flow = _fixture.Create();
        await flow.StartAsync();
        _fixture.Processes.GameRunning = true;

        await flow.UpdateAsync();

        Assert.Equal(0, _fixture.Updates.DownloadCalls);
        Assert.Equal(0, _fixture.Updates.RestartCalls);
        Assert.Equal(GameStatus.Running, flow.State.Game);
    }

    [Fact]
    public async Task Update_DownloadsThenRestarts()
    {
        _fixture.Updates.Offer = new UpdateOffer("1.1.0", null, new object());
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.UpdateAsync();

        Assert.Equal(1, _fixture.Updates.DownloadCalls);
        Assert.Equal(1, _fixture.Updates.RestartCalls);
        Assert.Equal(UpdateStatus.Installing, flow.State.Update);
    }

    [Fact]
    public async Task Play_FolderNotWritable_OffersElevatedRetry()
    {
        _fixture.Install("Hedgefire/Data/a.rgd", "older a");
        OwnershipMarker.Claim(_fixture.ModRoot, "0.9.0");
        _fixture.Prompts.ElevateAnswer = true;
        var flow = _fixture.Create();
        await flow.StartAsync();

        using (File.Open(Path.Combine(_fixture.ModRoot, "Data", "a.rgd"), FileMode.Open, FileAccess.Read, FileShare.None))
        {
            await flow.PlayAsync();
        }

        Assert.Equal(1, _fixture.Prompts.ElevateQuestions);
        Assert.Equal([(_fixture.Game, false)], _fixture.Elevation.Calls);
        Assert.Single(_fixture.Processes.Started);

        using var declined = new FlowFixture();
        declined.Install("Hedgefire/Data/a.rgd", "older a");
        OwnershipMarker.Claim(declined.ModRoot, "0.9.0");
        var refused = declined.Create();
        await refused.StartAsync();
        using (File.Open(Path.Combine(declined.ModRoot, "Data", "a.rgd"), FileMode.Open, FileAccess.Read, FileShare.None))
        {
            await refused.PlayAsync();
        }

        Assert.Equal(GameStatus.Error, refused.State.Game);
        Assert.Contains("a.rgd", refused.State.ErrorMessage, StringComparison.Ordinal);
        Assert.Empty(declined.Elevation.Calls);
        Assert.Empty(declined.Processes.Started);
    }

    [Fact]
    public async Task Play_UnownedModFolder_AsksBeforeTakeover()
    {
        _fixture.Install("Hedgefire/Data/hand-copied.rgd", "from an older manual install");
        var flow = _fixture.Create();
        await flow.StartAsync();

        await flow.PlayAsync();

        Assert.Equal(1, _fixture.Prompts.TakeoverQuestions);
        Assert.True(File.Exists(Path.Combine(_fixture.ModRoot, "Data", "hand-copied.rgd")));
        Assert.Empty(_fixture.Processes.Started);
        Assert.Equal(GameStatus.Ready, flow.State.Game);

        _fixture.Prompts.TakeoverAnswer = true;
        await flow.PlayAsync();

        Assert.False(File.Exists(Path.Combine(_fixture.ModRoot, "Data", "hand-copied.rgd")));
        Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        Assert.Single(_fixture.Processes.Started);
    }

    [Fact]
    public async Task ChangeGameFolder_PicksTheGameOrExplainsTheVersion()
    {
        var flow = _fixture.Create();
        await flow.StartAsync();
        var other = FakeGame.Create(Path.GetDirectoryName(_fixture.Game)!, executableSource: Environment.ProcessPath, name: "other build");

        await flow.ChangeGameFolderAsync(other);

        Assert.Equal(GameStatus.WrongVersion, flow.State.Game);
        Assert.False(string.IsNullOrEmpty(flow.State.FoundGameVersion));

        await flow.ChangeGameFolderAsync(Path.Combine(_fixture.Game, "WW2"));

        Assert.Equal(GameStatus.Ready, flow.State.Game);
        Assert.Equal(_fixture.Game, flow.State.GameRoot);
        Assert.Equal(_fixture.Game, _fixture.Settings.Load().GameRoot);
    }

    [Fact]
    public async Task Start_ShowsInstalledNotesThenTheOffersNotes()
    {
        _fixture.NotesFile = Path.Combine(_fixture.Payload.PayloadRoot, "release-notes.md");
        File.WriteAllText(_fixture.NotesFile, "# Hedgefire 1.0.0\n\n- Elite mortar section\n* Wider camera zoom\n\nThanks for playing.\n");
        var flow = _fixture.Create();

        await flow.StartAsync();

        Assert.Equal("1.0.0", flow.State.NotesVersion);
        Assert.Equal(["Elite mortar section", "Wider camera zoom"], flow.State.NotesLines);

        using var offered = new FlowFixture();
        offered.Updates.Offer = new UpdateOffer("1.1.0", "## 1.1.0\n- Two new **skirmish** maps\n", new object());
        var withOffer = offered.Create();

        await withOffer.StartAsync();

        Assert.Equal("1.1.0", withOffer.State.NotesVersion);
        Assert.Equal(["Two new skirmish maps"], withOffer.State.NotesLines);
    }

    /// <summary>The build puts the licences beside the launcher, so the link in the credits always has a folder to open.</summary>
    [Fact]
    public void OpenLicences_OpensTheFolderTheLauncherCarries()
    {
        _fixture.Create().OpenLicences();

        var folder = Assert.Single(_fixture.Processes.Opened);
        Assert.Equal(Path.Combine(AppContext.BaseDirectory, "licenses"), folder);
    }

    [Fact]
    public async Task Play_KeepsTheFriendsAddedMeanwhile()
    {
        var flow = _fixture.Create();
        await flow.StartAsync();
        var friend = new GameFriend("One", "111111111", FriendBook.FirstPort, true);
        _fixture.Settings.Update(settings => settings with { Friends = [friend] });

        await flow.PlayAsync();

        var saved = _fixture.Settings.Load();
        Assert.Equal([friend], saved.Friends);
        Assert.NotNull(saved.LastArtwork);
    }
}
