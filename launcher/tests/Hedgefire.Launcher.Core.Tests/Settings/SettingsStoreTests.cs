using Hedgefire.Launcher.Core.Artwork;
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
