namespace Hedgefire.Launcher.Core.Tests;

public sealed class LauncherPathsTests
{
    [Theory]
    [InlineData(@"C:\Users\Trader\AppData\Local\AlynGame.Hedgefire\current\", "Hedgefire")]
    [InlineData(@"C:\Users\Trader\AppData\Local\AlynGame.Hedgefire.E2E\current", "Hedgefire.E2E")]
    [InlineData(@"D:\kit\launcher\bin\Release\net10.0\", "Hedgefire")]
    [InlineData(@"C:\", "Hedgefire")]
    public void TheDataFolderGoesWithTheInstalledPackage(string appDirectory, string name) =>
        Assert.Equal(name, LauncherPaths.DataNameOf(appDirectory));
}
