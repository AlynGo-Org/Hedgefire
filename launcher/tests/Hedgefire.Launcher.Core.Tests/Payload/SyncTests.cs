using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class SyncTests : IDisposable
{
    private readonly PayloadFixture _fixture = new();

    public void Dispose() => _fixture.Dispose();

    private SyncPlan Plan() => SyncPlanner.Plan(_fixture.Manifest(), _fixture.GameRoot, _fixture.Cache());

    [Fact]
    public void Plan_MissingAndChangedFilesAreCopied()
    {
        _fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/a.rgd", "new a").Add("Hedgefire/Data/b.rgd", "same b");
        _fixture.Install("Hedgefire/Data/a.rgd", "old a");
        _fixture.Install("Hedgefire/Data/b.rgd", "same b");

        var plan = Plan();

        Assert.Equal(["Hedgefire.module", "Hedgefire/Data/a.rgd"], plan.Copy.Select(file => file.Path).Order());
        Assert.Equal(1, plan.UpToDate);
        Assert.Empty(plan.Delete);
    }

    [Fact]
    public void Plan_ExtraFileInModFolderIsDeleted()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("Hedgefire/Data/retired.rgd", "left over from an older release");

        Assert.Equal(["Hedgefire/Data/retired.rgd"], Plan().Delete);
    }

    [Fact]
    public void Plan_GeneratedAliasesAreNeitherCopiedNorDeleted()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        _fixture.Generated.Add("Hedgefire/Data/art/ui/textures/textures_fe/bkg_mainmenu.rgt");
        _fixture.Install("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("Hedgefire/Data/art/ui/textures/textures_fe/bkg_mainmenu.rgt", "rotated art");

        var plan = Plan();

        Assert.Empty(plan.Copy);
        Assert.Empty(plan.Delete);
    }

    [Fact]
    public void Plan_NeverTouchesFilesOutsideModFolderDescriptorsAndExecutable()
    {
        _fixture.Add("Hedgefire.module", "[global]").Add("RelicCOH.exe", "Hedgefire's build").Add("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("RelicCOH.exe", "the game");
        _fixture.Install("Blitzkrieg.module", "another mod");
        _fixture.Install("Blitzkrieg/Data/x.rgd", "another mod's data");

        var plan = Plan();

        Assert.All(plan.Copy, file => Assert.True(file.Path is "Hedgefire.module" or "RelicCOH.exe" || file.Path.StartsWith("Hedgefire/", StringComparison.Ordinal)));
        Assert.Empty(plan.Delete);
    }

    [Fact]
    public void Apply_KeepsThePlayersExecutableBeforeWritingHedgefiresBuild()
    {
        _fixture.Add("RelicCOH.exe", "Hedgefire's build");
        var players = File.ReadAllBytes(TestGame.Executable);
        File.WriteAllBytes(PayloadFixture.Combine(_fixture.GameRoot, "RelicCOH.exe"), players);

        var plan = Plan();
        SyncExecutor.Apply(plan, _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None);

        Assert.Equal(["RelicCOH.exe"], plan.Copy.Select(file => file.Path));
        Assert.Equal("Hedgefire's build", _fixture.Read("RelicCOH.exe"));
        Assert.Equal(players, File.ReadAllBytes(PayloadFixture.Combine(_fixture.GameRoot, "RelicCOH.exe.original")));
        Assert.False(_fixture.Exists("RelicCOH.exe.original" + SyncExecutor.TemporarySuffix));
    }

    [Fact]
    public void Apply_NeverWritesAKeptOriginalAgain()
    {
        _fixture.Add("RelicCOH.exe", "Hedgefire's new build");
        _fixture.Install("RelicCOH.exe", "Hedgefire's old build");
        _fixture.Install("RelicCOH.exe.original", "the player's file");

        SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None);

        Assert.Equal("Hedgefire's new build", _fixture.Read("RelicCOH.exe"));
        Assert.Equal("the player's file", _fixture.Read("RelicCOH.exe.original"));
    }

    [Fact]
    public void Apply_RefusesToReplaceAnExecutableThatIsNotTheGames()
    {
        _fixture.Add("Hedgefire.module", "[global]").Add("RelicCOH.exe", "Hedgefire's build");
        var other = File.ReadAllBytes(TestGame.WithFileVersion(Path.GetDirectoryName(_fixture.GameRoot)!, new Version(2, 700, 0, 199)));
        File.WriteAllBytes(PayloadFixture.Combine(_fixture.GameRoot, "RelicCOH.exe"), other);

        var error = Assert.Throws<InvalidDataException>(() => SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None));

        Assert.Contains("2.700.0.199", error.Message, StringComparison.Ordinal);
        Assert.Equal(other, File.ReadAllBytes(PayloadFixture.Combine(_fixture.GameRoot, "RelicCOH.exe")));
        Assert.False(_fixture.Exists("RelicCOH.exe.original"));
    }

    [Fact]
    public void Plan_RemovesStaleTemporaryFiles()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("Hedgefire/Data/a.rgd", "a");
        _fixture.Install("Hedgefire/Data/a.rgd" + SyncExecutor.TemporarySuffix, "half written");

        var plan = Plan();

        Assert.Equal(["Hedgefire/Data/a.rgd" + SyncExecutor.TemporarySuffix], plan.Delete);
        Assert.Equal(1, plan.UpToDate);
    }

    [Fact]
    public void Plan_UsesCacheWhenSizeAndTimeMatch()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "aaaa");
        var installed = _fixture.Install("Hedgefire/Data/a.rgd", "bbbb");
        var info = new FileInfo(installed);
        var cache = _fixture.Cache();
        cache.Put(installed, info.Length, info.LastWriteTimeUtc, _fixture.Manifest().Files[0].Sha256);

        var plan = SyncPlanner.Plan(_fixture.Manifest(), _fixture.GameRoot, cache);

        Assert.Empty(plan.Copy);
        Assert.Equal(1, plan.UpToDate);
    }

    [Fact]
    public void Apply_ReplacesAtomically()
    {
        _fixture.Add("Hedgefire.module", "[global] new").Add("Hedgefire/Data/a.rgd", "new a");
        _fixture.Install("Hedgefire.module", "[global] old");
        _fixture.Install("Hedgefire/Data/retired.rgd", "old");

        SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None);

        Assert.Equal("[global] new", _fixture.Read("Hedgefire.module"));
        Assert.Equal("new a", _fixture.Read("Hedgefire/Data/a.rgd"));
        Assert.False(_fixture.Exists("Hedgefire/Data/retired.rgd"));
        Assert.Empty(Directory.EnumerateFiles(_fixture.GameRoot, "*" + SyncExecutor.TemporarySuffix, SearchOption.AllDirectories));
        Assert.Empty(Plan().Copy);
    }

    [Fact]
    public void Apply_LockedTarget_FailsWithoutPartialFile()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "new a");
        var target = _fixture.Install("Hedgefire/Data/a.rgd", "old a");
        var plan = Plan();

        using (new FileStream(target, FileMode.Open, FileAccess.Read, FileShare.None))
        {
            var error = Assert.Throws<SyncWriteException>(() => SyncExecutor.Apply(plan, _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None));
            Assert.Equal("Hedgefire/Data/a.rgd", error.RelativePath);
        }

        Assert.Equal("old a", File.ReadAllText(target));
        Assert.Empty(Directory.EnumerateFiles(_fixture.GameRoot, "*" + SyncExecutor.TemporarySuffix, SearchOption.AllDirectories));
    }

    [Fact]
    public void Apply_ReportsProgressPerFile()
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "a").Add("Hedgefire/Data/b.rgd", "b");
        var reports = new List<SyncProgress>();

        SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, new SynchronousProgress<SyncProgress>(reports.Add), CancellationToken.None);

        Assert.Equal([1, 2], reports.Select(report => report.Done));
        Assert.All(reports, report => Assert.Equal(2, report.Total));
    }

    [Fact]
    public void Sync_WorksUnderPathWithSpacesAndPersianLetters()
    {
        using var fixture = new PayloadFixture("بازی Company Of Heroes - Tales Of Valor");
        fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/scar/hedgefire.scar", "-- scar");

        var plan = SyncPlanner.Plan(fixture.Manifest(), fixture.GameRoot, fixture.Cache());
        SyncExecutor.Apply(plan, fixture.PayloadRoot, fixture.GameRoot, progress: null, CancellationToken.None);

        Assert.Equal("-- scar", fixture.Read("Hedgefire/Data/scar/hedgefire.scar"));
        Assert.Equal(2, SyncPlanner.Plan(fixture.Manifest(), fixture.GameRoot, fixture.Cache()).UpToDate);
    }

    [Fact]
    public void Ownership_ClaimThenIsOwned()
    {
        Assert.False(OwnershipMarker.IsOwned(_fixture.ModRoot));

        OwnershipMarker.Claim(_fixture.ModRoot, "1.0.0");

        Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        Assert.Empty(Plan().Delete);
    }

    private sealed class SynchronousProgress<T>(Action<T> report) : IProgress<T>
    {
        public void Report(T value) => report(value);
    }
}
