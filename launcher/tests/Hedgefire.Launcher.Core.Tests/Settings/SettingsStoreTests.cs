using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Settings;

namespace Hedgefire.Launcher.Core.Tests.Settings;

public sealed class SettingsStoreTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    [Fact]
    public void Settings_RoundTrip()
    {
        var store = new SettingsStore(Path.Combine(_temp.Path, "AlynGame", "Hedgefire"));
        var settings = new LauncherSettings(@"E:\Games\Company Of Heroes - Tales Of Valor", new ArtworkSelection('b', 'a'));

        store.Save(settings);

        Assert.Equal(settings, new SettingsStore(Path.Combine(_temp.Path, "AlynGame", "Hedgefire")).Load());
    }

    [Fact]
    public void Settings_Missing_ReturnsDefaults()
    {
        Assert.Equal(new LauncherSettings(null, null), new SettingsStore(_temp.Path).Load());
    }

    [Fact]
    public void Settings_FromBeforeFriends_LoadWithNone()
    {
        var store = new SettingsStore(_temp.Path);
        File.WriteAllText(store.FilePath, """{ "game_root": "D:\\Games\\CoH", "last_artwork": { "loading": "a", "menu": "b" } }""");

        var settings = store.Load();

        Assert.Equal(new LauncherSettings(@"D:\Games\CoH", new ArtworkSelection('a', 'b')), settings);
        Assert.Empty(settings.Friends);
    }

    [Fact]
    public void Settings_EditedByHand_KeepTheRest()
    {
        var store = new SettingsStore(_temp.Path);
        File.WriteAllText(store.FilePath, """{ "game_root": "D:\\CoH", "friends": [ { "name": "One", "rust_desk_id": "111 111 111", "port": 99999, "plays": true }, null ] }""");

        var settings = store.Load();

        Assert.Equal(@"D:\CoH", settings.GameRoot);
        Assert.Equal([new GameFriend("One", "111111111", FriendBook.FirstPort, true)], settings.Friends);
    }

    [Fact]
    public void Update_ChangesItsOwnPart_AndKeepsWhatOthersWrote()
    {
        var store = new SettingsStore(_temp.Path);
        var friend = new GameFriend("One", "111111111", 6121, true);
        store.Update(settings => settings with { GameRoot = @"D:\CoH" });
        store.Update(settings => settings with { Friends = [friend] });

        var last = store.Update(settings => settings with { LastArtwork = new ArtworkSelection('c', 'a') });

        Assert.Equal((@"D:\CoH", new ArtworkSelection('c', 'a')), (last.GameRoot, last.LastArtwork));
        Assert.Equal([friend], new SettingsStore(_temp.Path).Load().Friends);
    }

    [Fact]
    public void Settings_CorruptFile_IsKeptAsBackupAndDefaultsReturned()
    {
        var store = new SettingsStore(_temp.Path);
        File.WriteAllText(store.FilePath, "{ this is not json");

        var settings = store.Load();

        Assert.Equal(new LauncherSettings(null, null), settings);
        Assert.Equal("{ this is not json", File.ReadAllText(store.FilePath + ".corrupt"));
        Assert.False(File.Exists(store.FilePath));
    }
}
