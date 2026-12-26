using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Settings;
using Serilog;

namespace Hedgefire.Launcher.Core.Tests.Artwork;

public sealed class WindowArtworkTests : IDisposable
{
    private readonly TempDir _temp = new();
    private readonly ILogger _log = new LoggerConfiguration().CreateLogger();

    public void Dispose() => _temp.Dispose();

    [Fact]
    public void Choose_ShowsAllFour_AndNeverTheOneOfTheStartBefore()
    {
        var random = new Random(20261226);
        var seen = new HashSet<string>();
        string? previous = null;
        for (var start = 0; start < 200; start++)
        {
            var next = WindowArtwork.Choose(previous, random);
            Assert.NotEqual(previous, next);
            seen.Add(next);
            previous = next;
        }

        Assert.Equal(4, WindowArtwork.Names.Count);
        Assert.Equal(WindowArtwork.Names.Order(), seen.Order());
    }

    [Fact]
    public void Choose_AfterAPictureThatIsNoMore_TakesAnyOfThem()
    {
        var random = new Random(1);
        var seen = Enumerable.Range(0, 100).Select(_ => WindowArtwork.Choose("one of an older version", random)).ToHashSet();

        Assert.Equal(WindowArtwork.Names.Order(), seen.Order());
    }

    [Fact]
    public void Draw_RemembersThePicture_AndKeepsTheOtherSettings()
    {
        var store = new SettingsStore(_temp.Path);
        store.Save(new LauncherSettings(@"D:\CoH", new ArtworkSelection('b', 'c')));

        var first = WindowArtwork.Draw(store, new Random(3), _log);
        var second = WindowArtwork.Draw(new SettingsStore(_temp.Path), new Random(3), _log);

        var saved = new SettingsStore(_temp.Path).Load();
        Assert.NotEqual(first, second);
        Assert.Equal(second, saved.LastWindowArtwork);
        Assert.Equal((@"D:\CoH", new ArtworkSelection('b', 'c')), (saved.GameRoot, saved.LastArtwork));
    }

    [Fact]
    public void Draw_WithSettingsThatCannotBeWritten_StillGivesAPicture()
    {
        var file = Path.Combine(_temp.Path, "not-a-folder");
        File.WriteAllText(file, "a file stands where the settings' folder should be");

        var name = WindowArtwork.Draw(new SettingsStore(Path.Combine(file, "Hedgefire")), new Random(5), _log);

        Assert.Contains(name, WindowArtwork.Names);
    }
}
