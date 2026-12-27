using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class ModRemoverTests : IDisposable
{
    private readonly PayloadFixture _fixture = new();
    private readonly byte[] _own = File.ReadAllBytes(TestGame.Executable);

    public ModRemoverTests()
    {
        _fixture.Install("RelicCOH.exe", TestGameBuild());
        _fixture.Install("RelicCOH.exe.original", _own);
        _fixture.Install("RelicCoH.module", "the game's");
        _fixture.Install("Blitzkrieg.module", "another mod's");
        _fixture.Install("Hedgefire.module", "ours");
        _fixture.Install("HedgefireOps.module", "ours too");
        _fixture.Install("Hedgefire/Archives/Maps/one.sga", "a map");
        _fixture.Install("Hedgefire/Data/art/ui/menu.rgt", "rotated art");
        File.SetAttributes(PayloadFixture.Combine(_fixture.GameRoot, "Hedgefire/Archives/Maps/one.sga"), FileAttributes.ReadOnly);
        OwnershipMarker.Claim(_fixture.ModRoot, "1.1.0", ["Hedgefire.module", "HedgefireOps.module"]);
    }

    public void Dispose() => _fixture.Dispose();

    private byte[] TestGameBuild() => File.ReadAllBytes(TestGame.WithFileVersion(Path.GetDirectoryName(_fixture.GameRoot)!, new Version(2, 604)));

    private IEnumerable<string> Left() => Directory.EnumerateFileSystemEntries(_fixture.GameRoot).Select(path => Path.GetFileName(path)).Order(StringComparer.Ordinal);

    [Fact]
    public void WhatTheLauncherPutThereIsGoneAndTheGameIsAsItWas()
    {
        var result = ModRemover.Remove(_fixture.GameRoot, gameRuns: false);

        Assert.Equal(RemovalOutcome.Removed, result.Outcome);
        Assert.Equal(["Blitzkrieg.module", "RelicCOH.exe", "RelicCoH.module"], Left());
        Assert.Equal(_own, _fixture.ReadBytes("RelicCOH.exe"));
        Assert.Equal(RemovalOutcome.NothingThere, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
    }

    [Fact]
    public void AMarkerOfTheFirstReleasesNamesNoModulesAndTheKnownOnesGo()
    {
        File.WriteAllText(Path.Combine(_fixture.ModRoot, OwnershipMarker.FileName), """{ "owner": "Hedgefire launcher", "version": "1.0.1" }""");

        ModRemover.Remove(_fixture.GameRoot, gameRuns: false);

        Assert.Equal(["Blitzkrieg.module", "RelicCOH.exe", "RelicCoH.module"], Left());
    }

    [Fact]
    public void AMarkerCannotNameAFileThatIsNotOurs()
    {
        File.WriteAllText(Path.Combine(_fixture.ModRoot, OwnershipMarker.FileName), """{ "descriptors": ["Hedgefire.module", "Blitzkrieg.module", "../Hedgefire.module", "RelicCoH.module", 5] }""");
        Assert.Equal(5, OwnershipMarker.Descriptors(_fixture.ModRoot).Count); // damaged: the known names instead

        File.WriteAllText(Path.Combine(_fixture.ModRoot, OwnershipMarker.FileName), """{ "descriptors": ["Hedgefire.module", "Blitzkrieg.module", "../Hedgefire.module", "RelicCoH.module"] }""");
        Assert.Equal(["Hedgefire.module"], OwnershipMarker.Descriptors(_fixture.ModRoot));
    }

    [Theory]
    [InlineData("Hedgefire/Source/.git/HEAD")]
    [InlineData("Hedgefire/work/.git/HEAD")]
    public void ADevelopmentInstallIsNeverTouched(string repository)
    {
        _fixture.Install(repository, "ref: refs/heads/main");
        var before = Left().ToList();

        Assert.Equal(RemovalOutcome.LeftAlone, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
        Assert.Equal(before, Left());
        Assert.True(_fixture.Exists("Hedgefire/Archives/Maps/one.sga"));
    }

    [Fact]
    public void AnUnrelatedOrDamagedMarkerDoesNotGivePermissionToRemoveAnything()
    {
        foreach (var text in new[] { "{}", "bad json", """{ "owner": "someone else" }""" })
        {
            File.WriteAllText(Path.Combine(_fixture.ModRoot, OwnershipMarker.FileName), text);
            Assert.Equal(RemovalOutcome.LeftAlone, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
            Assert.True(_fixture.Exists("Hedgefire/Archives/Maps/one.sga"));
        }
    }

    [Fact]
    public void ALockedExecutableLeavesOwnershipIntactForARetry()
    {
        using (File.Open(PayloadFixture.Combine(_fixture.GameRoot, "RelicCOH.exe"), FileMode.Open, FileAccess.Read, FileShare.None))
        {
            Assert.Equal(RemovalOutcome.Failed, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
            Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        }

        Assert.Equal(RemovalOutcome.Removed, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
        Assert.Equal(_own, _fixture.ReadBytes("RelicCOH.exe"));
    }

    [Fact]
    public void ACopySomebodyMadeByHandStays()
    {
        File.Delete(Path.Combine(_fixture.ModRoot, OwnershipMarker.FileName));

        Assert.Equal(RemovalOutcome.LeftAlone, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
        Assert.True(_fixture.Exists("Hedgefire.module"));
        Assert.True(_fixture.Exists("RelicCOH.exe.original"));
    }

    [Fact]
    public void WhileTheGameRunsNothingGoesAndAFileInUseKeepsTheMarker()
    {
        Assert.Equal(RemovalOutcome.Failed, ModRemover.Remove(_fixture.GameRoot, gameRuns: true).Outcome);
        Assert.True(_fixture.Exists("Hedgefire.module"));

        using (File.Open(PayloadFixture.Combine(_fixture.GameRoot, "Hedgefire/Data/art/ui/menu.rgt"), FileMode.Open, FileAccess.Read, FileShare.None))
        {
            Assert.Equal(RemovalOutcome.Failed, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
        }

        Assert.True(OwnershipMarker.IsOwned(_fixture.ModRoot));
        Assert.Equal(RemovalOutcome.Removed, ModRemover.Remove(_fixture.GameRoot, gameRuns: false).Outcome);
    }

    [Fact]
    public void NoFolderIsNoError()
    {
        Assert.Equal(RemovalOutcome.NothingThere, ModRemover.Remove(null, gameRuns: false).Outcome);
        Assert.Equal(RemovalOutcome.NothingThere, ModRemover.Remove(Path.Combine(_fixture.GameRoot, "gone"), gameRuns: false).Outcome);
    }
}
