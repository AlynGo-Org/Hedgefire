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
}
