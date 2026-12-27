using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Tests.Game;

public sealed class GameLocatorTests
{
    [Fact]
    public void Candidates_PutsSavedFirstAndDropsDuplicates()
    {
        var candidates = GameLocator.Candidates(
            @"D:\Games\CoH",
            [@"C:\Program Files (x86)\THQ\CoH", @"d:\games\coh\", @"C:\Program Files (x86)\THQ\CoH"]);

        Assert.Equal([@"D:\Games\CoH", @"C:\Program Files (x86)\THQ\CoH"], candidates);
    }

    [Fact]
    public void Candidates_WithoutSaved_ListsDiscoveredAndSkipsBlanks()
    {
        var candidates = GameLocator.Candidates(null, ["", @"E:\Games\Company Of Heroes - Tales Of Valor", "   "]);

        Assert.Equal([@"E:\Games\Company Of Heroes - Tales Of Valor"], candidates);
    }

    [Fact]
    public void FindFirstValid_ReturnsTheFirstValidCandidate()
    {
        using var temp = new TempDir();
        var game = FakeGame.Create(temp.Path);

        var found = GameLocator.FindFirstValid([Path.Combine(temp.Path, "missing"), game]);

        Assert.Equal(game, found);
    }

    [Fact]
    public void FindFirstValid_LooksNoFurtherThanTheFirstGame()
    {
        using var temp = new TempDir();
        var game = FakeGame.Create(temp.Path);
        var asked = 0;

        IEnumerable<string> Discovered()
        {
            asked++;
            yield return game;
            asked++;
            yield return Path.Combine(temp.Path, "a walk through every drive");
        }

        Assert.Equal(game, GameLocator.FindFirstValid(GameLocator.Candidates(null, Discovered())));
        Assert.Equal(1, asked);
    }

    [Fact]
    public void Sources_NameTheRecordsBeforeTheWalk()
    {
        var names = GameLocator.Sources(TestContext.Current.CancellationToken).Select(source => source.Name).ToList();

        Assert.Equal(["game bar", "firewall", "compatibility", "shell names", "uninstall list", "shortcuts", "known folders", "drives"], names);
    }

    [Fact]
    public void FindFirstValid_AFolderOfTheReleaseTestsIsNoGame()
    {
        using var temp = new TempDir();
        var game = FakeGame.Create(temp.Path);
        File.WriteAllText(Path.Combine(game, "release-game.json"), "{}");

        Assert.Null(GameLocator.FindFirstValid(GameLocator.Candidates(null, [game])));
        Assert.Equal(game, GameLocator.FindFirstValid(GameLocator.Candidates(game, [])));  // unless somebody chose it
    }
}
