using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class ExecutableRestorerTests : IDisposable
{
    private readonly TempDir _game = new();

    private string Executable => Path.Combine(_game.Path, "RelicCOH.exe");

    private string Original => Path.Combine(_game.Path, "RelicCOH.exe.original");

    public void Dispose() => _game.Dispose();

    /// <summary>A game folder after a sync: Hedgefire's build in place, the player's file kept.</summary>
    private void Install(Version? inPlace = null, Version? kept = null)
    {
        File.Move(TestGame.WithFileVersion(_game.Path, inPlace ?? new Version(2, 604)), Executable);
        File.Move(TestGame.WithFileVersion(_game.Path, kept ?? new Version(2, 602)), Original);
    }

    [Theory]
    [InlineData(602)]
    [InlineData(603)]
    public void ThePlayersOwnFileIsBackAndNoCopyIsLeft(int build)
    {
        Install(kept: new Version(2, build));
        var own = File.ReadAllBytes(Original);

        var result = ExecutableRestorer.Restore(_game.Path);

        Assert.Equal(RestoreOutcome.Restored, result.Outcome);
        Assert.Equal(own, File.ReadAllBytes(Executable));
        Assert.Equal(["RelicCOH.exe"], Directory.GetFiles(_game.Path).Select(Path.GetFileName));
    }

    [Fact]
    public void AReadOnlyExecutableIsReplacedToo()
    {
        Install();
        File.SetAttributes(Executable, FileAttributes.ReadOnly);
        Assert.Equal(RestoreOutcome.Restored, ExecutableRestorer.Restore(_game.Path).Outcome);
    }

    [Fact]
    public void AMissingExecutableIsPutBack()
    {
        Install();
        File.Delete(Executable);
        Assert.Equal(RestoreOutcome.Restored, ExecutableRestorer.Restore(_game.Path).Outcome);
        Assert.True(File.Exists(Executable));
    }

    [Theory]
    [InlineData(602)]
    [InlineData(700)]
    public void AnExecutableThatIsNoLongerHedgefiresStays(int build)
    {
        Install(inPlace: new Version(2, build));
        var before = File.ReadAllBytes(Executable);

        Assert.Equal(RestoreOutcome.LeftAlone, ExecutableRestorer.Restore(_game.Path).Outcome);
        Assert.Equal(before, File.ReadAllBytes(Executable));
        Assert.True(File.Exists(Original));
    }

    [Fact]
    public void AKeptFileThatIsNotTheGamesIsNotPutBack()
    {
        Install(kept: new Version(2, 700));
        Assert.Equal(RestoreOutcome.LeftAlone, ExecutableRestorer.Restore(_game.Path).Outcome);
        Assert.True(File.Exists(Original));
    }

    [Fact]
    public void NothingHappensWhereNothingWasKept()
    {
        File.Move(TestGame.WithFileVersion(_game.Path, new Version(2, 604)), Executable);
        Assert.Equal(RestoreOutcome.NothingKept, ExecutableRestorer.Restore(_game.Path).Outcome);
        Assert.Equal(RestoreOutcome.NothingKept, ExecutableRestorer.Restore(null).Outcome);
        Assert.Equal(RestoreOutcome.NothingKept, ExecutableRestorer.Restore(Path.Combine(_game.Path, "gone")).Outcome);
        Assert.True(File.Exists(Executable));
    }

    [Fact]
    public void ARunningGameKeepsItsFileAndTheRemovalGoesOn()
    {
        Install();
        using (new FileStream(Executable, FileMode.Open, FileAccess.Read, FileShare.Read))
        {
            Assert.Equal(RestoreOutcome.Failed, ExecutableRestorer.Restore(_game.Path).Outcome);
        }

        Assert.True(File.Exists(Executable));
        Assert.True(File.Exists(Original));
    }

    [Fact]
    public void ADevelopmentInstallIsNeverTouched()
    {
        Install();
        Directory.CreateDirectory(Path.Combine(_game.Path, "Hedgefire", "Source", ".git"));
        Assert.Equal(RestoreOutcome.LeftAlone, ExecutableRestorer.Restore(_game.Path).Outcome);
        Assert.True(File.Exists(Original));
    }
}
