using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Tests.Updates;

public sealed class LauncherConfigTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    [Fact]
    public void Config_ReadsFeedAndSkipMovies()
    {
        File.WriteAllText(Path.Combine(_temp.Path, LauncherConfig.FileName),
            """{ "feed": "https://github.com/AlynGo-Org/Hedgefire-Releases/releases/latest/download/", "skip_movies": true }""");

        var config = LauncherConfig.Load(_temp.Path);

        Assert.Equal("https://github.com/AlynGo-Org/Hedgefire-Releases/releases/latest/download/", config.Feed);
        Assert.True(config.SkipMovies);
    }

    [Fact]
    public void Config_MissingFile_IsAnError()
    {
        var error = Assert.Throws<FileNotFoundException>(() => LauncherConfig.Load(_temp.Path));
        Assert.Contains(LauncherConfig.FileName, error.Message, StringComparison.Ordinal);
    }

    [Fact]
    public void Config_WithoutFeed_IsAnError()
    {
        File.WriteAllText(Path.Combine(_temp.Path, LauncherConfig.FileName), """{ "skip_movies": false }""");

        Assert.Throws<InvalidDataException>(() => LauncherConfig.Load(_temp.Path));
    }
}
