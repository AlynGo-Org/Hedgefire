using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class SyncTests : IDisposable
{
    private readonly PayloadFixture _fixture = new();

    public void Dispose() => _fixture.Dispose();

    private static readonly byte[] Library = [.. Enumerable.Range(0, 400).Select(number => (byte)number)];

    private SyncPlan Plan() => SyncPlanner.Plan(_fixture.Manifest(), _fixture.PayloadRoot, _fixture.GameRoot, _fixture.Cache());

    private void Apply(SyncPlan plan) => SyncExecutor.Apply(plan, _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None);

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
        _fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/a.rgd", "a").AddExecutablePatch(Library);
        _fixture.Install("RelicCOH.exe", Library);
        _fixture.Install("Blitzkrieg.module", "another mod");
        _fixture.Install("Blitzkrieg/Data/x.rgd", "another mod's data");

        var plan = Plan();

        Assert.Equal(["Hedgefire.module", "Hedgefire/Data/a.rgd"], plan.Copy.Select(file => file.Path).Order());
        Assert.Equal(["RelicCOH.exe"], plan.Make.Select(made => made.File.Path));
        Assert.Empty(plan.Delete);
    }

    [Theory]
    [InlineData("Hedgefire/.git/HEAD")]
    [InlineData("Hedgefire/Source/.git/HEAD")]
    [InlineData("Hedgefire/Old/Source/.git/HEAD")]
    public void Plan_NothingIsDeletedInAModFolderThatHoldsARepository(string repository)
    {
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        _fixture.Install(repository, "ref: refs/heads/main");
        _fixture.Install("Hedgefire/Source/mod/Hedgefire/Data/a.rgd", "the source of a");
        _fixture.Install("Hedgefire/Data/retired.rgd", "left over");

        var plan = Plan();

        Assert.Empty(plan.Delete);
        Assert.Equal(["Hedgefire/Data/a.rgd"], plan.Copy.Select(file => file.Path));
    }

    [Fact]
    public void Apply_ADeletionBesideARepositoryIsRefusedWhoeverPlannedIt()
    {
        var left = _fixture.Install("Hedgefire/Data/retired.rgd", "left over");
        _fixture.Install("Hedgefire/Source/.git/HEAD", "ref: refs/heads/main");
        var plan = new SyncPlan([], [], ["Hedgefire/Data/retired.rgd"], 0);

        Assert.Throws<InvalidDataException>(() => SyncExecutor.Apply(plan, _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None));
        Assert.True(File.Exists(left));
    }

    [Fact]
    public void Apply_MakesBothProgramsOutOfThePlayersOwnAndKeepsHisExecutable()
    {
        var own = File.ReadAllBytes(TestGame.Executable);
        _fixture.AddExecutablePatch(own).AddModulePatch(Library);
        _fixture.Install("RelicCOH.exe", own);
        _fixture.Install("WW2Mod.dll", Library);

        var plan = Plan();
        Apply(plan);

        Assert.Empty(plan.Copy);
        Assert.Equal(TestPatch.Result(own), _fixture.ReadBytes("RelicCOH.exe"));
        Assert.Equal(own, _fixture.ReadBytes("RelicCOH.exe.original"));
        Assert.Equal(TestPatch.Result(Library), _fixture.ReadBytes("Hedgefire/HedgefireMod.dll"));
        Assert.Equal(Library, _fixture.ReadBytes("WW2Mod.dll"));
        Assert.Empty(Directory.EnumerateFiles(_fixture.GameRoot, "*" + SyncExecutor.TemporarySuffix, SearchOption.AllDirectories));

        var again = Plan();
        Assert.Equal((0, 2), (again.Changes, again.UpToDate));
    }

    [Fact]
    public void Apply_ANewerReleaseMakesItAnewFromTheKeptFile()
    {
        _fixture.AddExecutablePatch(Library);
        _fixture.Install("RelicCOH.exe", "an earlier build of Hedgefire's");
        _fixture.Install("RelicCOH.exe.original", Library);

        Apply(Plan());

        Assert.Equal(TestPatch.Result(Library), _fixture.ReadBytes("RelicCOH.exe"));
        Assert.Equal(Library, _fixture.ReadBytes("RelicCOH.exe.original"));
    }

    [Fact]
    public void Plan_TodaysBuildWithoutTheGamesBesideItIsLeftAsItIs()
    {
        var own = File.ReadAllBytes(TestGame.Executable);
        _fixture.AddExecutablePatch(own);
        _fixture.Install("RelicCOH.exe", TestPatch.Result(own));

        Assert.Equal(0, Plan().Changes);
    }

    [Fact]
    public void Plan_AnotherBuildWithoutTheGamesBesideItIsRefusedWithAWayOut()
    {
        var own = File.ReadAllBytes(TestGame.WithFileVersion(Path.GetDirectoryName(_fixture.GameRoot)!, new Version(2, 604)));
        own[TestPatch.Offset] ^= 0xFF;
        _fixture.Add("Hedgefire.module", "[global]").AddExecutablePatch(File.ReadAllBytes(TestGame.Executable));
        _fixture.Install("RelicCOH.exe", own);

        var error = Assert.Throws<InvalidDataException>(Plan);

        Assert.Contains("RelicCOH.exe.original", error.Message, StringComparison.Ordinal);
        Assert.Equal(["RelicCOH.exe"], Directory.EnumerateFiles(_fixture.GameRoot, "*", SearchOption.AllDirectories).Select(Path.GetFileName));
    }

    [Fact]
    public void Plan_AProgramThatIsNotTheGamesIsRefusedBeforeAnythingIsWritten()
    {
        byte[] foreign = [.. Library];
        foreign[TestPatch.Offset] ^= 0xFF;
        _fixture.Add("Hedgefire.module", "[global]").AddModulePatch(Library);
        _fixture.Install("WW2Mod.dll", foreign);

        Assert.Contains("WW2Mod.dll in the game folder is not the one of Tales of Valor 2.602", Assert.Throws<InvalidDataException>(Plan).Message, StringComparison.Ordinal);

        File.Delete(PayloadFixture.Combine(_fixture.GameRoot, "WW2Mod.dll"));
        Assert.Contains("has no WW2Mod.dll", Assert.Throws<InvalidDataException>(Plan).Message, StringComparison.Ordinal);
    }

    [Fact]
    public void Plan_AMadeProgramIsNoLeftOverAndADamagedOneIsMended()
    {
        _fixture.AddModulePatch(Library);
        _fixture.Install("WW2Mod.dll", Library);
        Apply(Plan());
        _fixture.Install("Hedgefire/HedgefireMod.dll", "damaged by something");

        var plan = Plan();
        Apply(plan);

        Assert.Empty(plan.Delete);
        Assert.Equal(TestPatch.Result(Library), _fixture.ReadBytes("Hedgefire/HedgefireMod.dll"));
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

        var plan = SyncPlanner.Plan(_fixture.Manifest(), _fixture.PayloadRoot, _fixture.GameRoot, cache);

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
    public void Apply_FromLooseFilesToArchives_LeavesNoEmptyFolders()
    {
        _fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Archives/HFData.sga", "archive").Add("Hedgefire/Locale/English/Hedgefire.ucs", "texts");
        _fixture.Generated.Add("Hedgefire/Data/art/ui/menu.rgt");
        _fixture.Install("Hedgefire/Data/art/ui/menu.rgt", "rotated art");
        _fixture.Install("Hedgefire/Data/scar/deep/er/one.scar", "loose");
        _fixture.Install("Hedgefire/Data/scar/two.scar", "loose");
        _fixture.Install("Hedgefire/DataAttrib/attrib/abilities/one.rgd", "loose");
        _fixture.Install("Hedgefire/Locale/English/Hedgefire.ucs", "old texts");
        Directory.CreateDirectory(Path.Combine(_fixture.GameRoot, "Blitzkrieg", "Empty"));

        SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None);

        var folders = Directory.EnumerateDirectories(_fixture.ModRoot, "*", SearchOption.AllDirectories)
            .Select(path => Path.GetRelativePath(_fixture.ModRoot, path).Replace(Path.DirectorySeparatorChar, '/')).Order();
        Assert.Equal(["Archives", "Data", "Data/art", "Data/art/ui", "Locale", "Locale/English"], folders);
        Assert.True(Directory.Exists(Path.Combine(_fixture.GameRoot, "Blitzkrieg", "Empty")));
        Assert.Equal("texts", _fixture.Read("Hedgefire/Locale/English/Hedgefire.ucs"));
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
    public void Apply_ReportsProgressByWhatIsWritten_AlsoInsideALargeFile()
    {
        var archive = new string('x', SyncExecutor.BlockSize + 5);
        _fixture.Add("Hedgefire/Archives/HFArt.sga", archive).Add("Hedgefire/Data/b.rgd", "bbb");
        _fixture.Install("Hedgefire/Data/retired.rgd", "old");
        var reports = new List<SyncProgress>();

        SyncExecutor.Apply(Plan(), _fixture.PayloadRoot, _fixture.GameRoot, new SynchronousProgress<SyncProgress>(reports.Add), CancellationToken.None);

        const int Deleted = SyncExecutor.DeletionWeight;
        const int Block = SyncExecutor.BlockSize;
        Assert.Equal([Deleted, Deleted + Block, Deleted + Block + 5, Deleted + Block + 8], reports.Select(report => report.Done));
        Assert.All(reports, report => Assert.Equal(Deleted + Block + 8, report.Total));
        Assert.Equal(archive, _fixture.Read("Hedgefire/Archives/HFArt.sga"));
    }

    [Fact]
    public void Apply_ADamagedCopyInThePackage_IsRefusedAndLeavesNothing()
    {
        _fixture.Add("Hedgefire/Archives/HFArt.sga", "archive");
        var plan = Plan();
        File.WriteAllText(PayloadFixture.Combine(_fixture.PayloadRoot, "Hedgefire/Archives/HFArt.sga"), "damaged");

        var error = Assert.Throws<InvalidDataException>(() => SyncExecutor.Apply(plan, _fixture.PayloadRoot, _fixture.GameRoot, progress: null, CancellationToken.None));

        Assert.Contains("HFArt.sga is damaged", error.Message, StringComparison.Ordinal);
        Assert.Empty(Directory.EnumerateFiles(_fixture.GameRoot, "*", SearchOption.AllDirectories));
    }

    [Fact]
    public void Sync_WorksUnderPathWithSpacesAndPersianLetters()
    {
        using var fixture = new PayloadFixture("بازی Company Of Heroes - Tales Of Valor");
        fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/scar/hedgefire.scar", "-- scar");

        var plan = SyncPlanner.Plan(fixture.Manifest(), fixture.PayloadRoot, fixture.GameRoot, fixture.Cache());
        SyncExecutor.Apply(plan, fixture.PayloadRoot, fixture.GameRoot, progress: null, CancellationToken.None);

        Assert.Equal("-- scar", fixture.Read("Hedgefire/Data/scar/hedgefire.scar"));
        Assert.Equal(2, SyncPlanner.Plan(fixture.Manifest(), fixture.PayloadRoot, fixture.GameRoot, fixture.Cache()).UpToDate);
    }

    [Fact]
    public void Room_WhatIsReplacedOrDeletedCountsAndTheLargestFileStandsTwice()
    {
        _fixture.Add("Hedgefire/Archives/HFArt.sga", new string('x', 5000)).Add("Hedgefire/Data/b.rgd", new string('y', 300));
        _fixture.Install("Hedgefire/Archives/HFArt.sga", new string('o', 4000));
        _fixture.Install("Hedgefire/Data/retired.rgd", new string('r', 100));
        const long Spare = 100L * 1024 * 1024;

        Assert.Equal(5300 - 4100 + 5000 + Spare, SyncRoom.Needed(Plan(), _fixture.GameRoot));
        Assert.Throws<IOException>(() => SyncRoom.Check(Plan(), _fixture.GameRoot, _ => Spare));
        SyncRoom.Check(Plan(), _fixture.GameRoot, _ => null);
        SyncRoom.Check(Plan(), _fixture.GameRoot, _ => 2 * Spare);

        Apply(Plan());
        SyncRoom.Check(Plan(), _fixture.GameRoot, _ => 0);
        Assert.True(SyncRoom.Free(_fixture.GameRoot) > 0);
        Assert.Null(SyncRoom.Free(@"\\nobody\share"));
    }

    [Fact]
    public void Ownership_ClaimThenIsOwned()
    {
        Assert.False(OwnershipMarker.IsOwned(_fixture.ModRoot));

        OwnershipMarker.Claim(_fixture.ModRoot, "1.0.0", ["Hedgefire.module"]);

        Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        _fixture.Add("Hedgefire/Data/a.rgd", "a");
        Assert.Empty(Plan().Delete);
    }

    private sealed class SynchronousProgress<T>(Action<T> report) : IProgress<T>
    {
        public void Report(T value) => report(value);
    }
}
