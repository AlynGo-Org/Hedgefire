using Hedgefire.Launcher.Core.Flow;

namespace Hedgefire.Launcher.Core.Tests.Flow;

public sealed class CreditsTests
{
    [Fact]
    public void Parse_AGroupIsAHeadingAndItsLines()
    {
        var sections = Credits.Parse("The game\r\nCompany of Heroes\r\n\r\n\r\nMaps\r\n One: a maker \r\nTwo: another\r\n");

        Assert.Equal(["The game", "Maps"], sections.Select(section => section.Heading));
        Assert.Equal(["One: a maker", "Two: another"], sections[1].Lines);
    }

    [Fact]
    public void Parse_AnEmptyFileHasNoGroups() => Assert.Empty(Credits.Parse("\n\n"));

    /// <summary>The file the mod carries: the Blitzkrieg team, the makers of the four maps, and what the launcher is built with.</summary>
    [Fact]
    public void TheModsFile_NamesThoseWhoseWorkIsInIt()
    {
        var sections = Credits.Parse(File.ReadAllText(Path.Combine(TestGame.Root, "_Modding", "workspace", "Hedgefire", "Credits.txt")));

        Assert.All(sections, section => Assert.NotEmpty(section.Lines));
        var all = string.Join('\n', sections.SelectMany(section => section.Lines));
        foreach (var name in new[] { "Relic Entertainment", "Xalibur", "MarKr", "Loran Korn", "dogger321", "Chi3f", "Wolves-69", "salvadorc17", "Avalonia", "Velopack", "Bebas Neue", "Inter" })
        {
            Assert.Contains(name, all, StringComparison.Ordinal);
        }
    }
}
