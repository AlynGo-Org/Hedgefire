using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Tests.Updates;

public sealed class VelopackUpdateServiceTests
{
    [Theory]
    [InlineData("https://github.com/AlynGo-Org/Hedgefire/releases/latest/download/", true)]
    [InlineData("https://github.com/AlynGo-Org/Hedgefire", false)]
    [InlineData("http://127.0.0.1:8765/feed/", false)]
    [InlineData(@"D:\feeds\hedgefire", false)]
    public void PublishedFeedUsesTheIndex(string feed, bool expected) =>
        Assert.Equal(expected, VelopackUpdateService.IsPublishedFeed(feed));

    [Theory]
    [InlineData("https://github.com/AlynGo-Org/Hedgefire-Releases", true)]
    [InlineData("https://github.com/AlynGo-Org/Hedgefire-Releases/", true)]
    [InlineData("https://github.com/AlynGo-Org/Hedgefire-Releases/releases/latest/download/", false)]
    [InlineData("http://127.0.0.1:8765/feed/", false)]
    [InlineData(@"D:\feeds\hedgefire", false)]
    public void IsGithubRepository_OnlyForARepositoryAddress(string feed, bool expected)
    {
        Assert.Equal(expected, VelopackUpdateService.IsGithubRepository(feed));
    }
}
