using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Tests.Game;

public sealed class DriveSearchTests : IDisposable
{
    private static readonly TimeSpan Plenty = TimeSpan.FromSeconds(30);

    private readonly TempDir _drive = new();

    public void Dispose() => _drive.Dispose();

    private string Game(params string[] folders)
    {
        var folder = Path.Combine([_drive.Path, .. folders]);
        Directory.CreateDirectory(folder);
        File.WriteAllText(Path.Combine(folder, "RelicCOH.exe"), "a game");
        return folder;
    }

    private List<string> Find(int depth = 4, TimeSpan? limit = null, CancellationToken? cancellationToken = null) =>
        [.. DriveSearch.Find([_drive.Path], depth, limit ?? Plenty, cancellationToken ?? TestContext.Current.CancellationToken)];

    [Fact]
    public void Find_TheNearestFoldersFirst()
    {
        var deep = Game("Old", "Backup", "Games", "CoH");
        var near = Game("Spiele", "Company of Heroes");

        Assert.Equal([near, deep], Find());
    }

    [Fact]
    public void Find_NoDeeperThanAsked()
    {
        Game("one", "two", "three", "four", "CoH");

        Assert.Empty(Find());
        Assert.Single(Find(depth: 5));
    }

    [Theory]
    [InlineData("Windows")]
    [InlineData("$Recycle.Bin")]
    [InlineData("ProgramData")]
    [InlineData("AppData")]
    [InlineData(".git")]
    public void Find_StaysOutOfFoldersThatHoldNoGames(string folder)
    {
        Game(folder, "CoH");

        Assert.Empty(Find());
    }

    [Fact]
    public void Find_StopsWhenItsTimeIsOverOrNobodyWaits()
    {
        Game("Games", "CoH");
        using var cancelled = new CancellationTokenSource();
        cancelled.Cancel();

        Assert.Empty(Find(limit: TimeSpan.Zero));
        Assert.Empty(Find(cancellationToken: cancelled.Token));
    }

    [Fact]
    public void Find_AMissingDriveIsNoError() =>
        Assert.Empty(DriveSearch.Find([Path.Combine(_drive.Path, "nothing")], 4, Plenty, TestContext.Current.CancellationToken));
}
