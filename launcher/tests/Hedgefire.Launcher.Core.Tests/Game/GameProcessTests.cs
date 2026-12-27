using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Tests.Game;

public sealed class GameProcessTests
{
    [Fact]
    public void BuildArguments_QuotesNothingAndKeepsOrder()
    {
        Assert.Equal(["-mod", "Hedgefire", "-dev"], GameProcess.BuildArguments(skipMovies: false));
        Assert.Equal(["-mod", "Hedgefire", "-dev", "-nomovies"], GameProcess.BuildArguments(skipMovies: true));
    }

    [Fact]
    public void CreateStartInfo_RunsTheGamesOwnExecutableFromTheGameFolderWithoutAShell()
    {
        var root = @"E:\بازی\Company Of Heroes - Tales Of Valor";

        var info = GameProcess.CreateStartInfo(root, skipMovies: false);

        Assert.Equal(Path.Combine(root, "RelicCOH.exe"), info.FileName);
        Assert.Equal(root, info.WorkingDirectory);
        Assert.False(info.UseShellExecute);
        Assert.Equal(["-mod", "Hedgefire", "-dev"], info.ArgumentList);
        Assert.Empty(info.Arguments);
    }

    [Fact]
    public void Executables_AreTheGamesOwnAndThePlayersKeptOriginal()
    {
        Assert.Equal("RelicCOH.exe", GameProcess.Executable);
        Assert.Equal("RelicCOH.exe.original", GameProcess.OriginalExecutable);
        Assert.Equal(["RelicCOH"], GameProcess.ProcessNames);
    }

    [Fact]
    public void CreateDevKitPrepareInfo_RunsTheKitsPreparationWithoutAWindow()
    {
        var root = @"E:\Games\Company Of Heroes - Tales Of Valor";
        var kit = Path.Combine(root, "Hedgefire", "Source");

        var info = GameProcess.CreateDevKitPrepareInfo(root);

        Assert.Equal("python", info.FileName);
        Assert.Equal([Path.Combine(kit, "scripts", "launch-mod.py"), "--prepare-only"], info.ArgumentList);
        Assert.Equal(kit, info.WorkingDirectory);
        Assert.False(info.UseShellExecute);
        Assert.True(info.CreateNoWindow);
        Assert.True(info.RedirectStandardOutput);
        Assert.True(info.RedirectStandardError);
        Assert.Equal("1", info.Environment["PYTHONUTF8"]);
    }
}
