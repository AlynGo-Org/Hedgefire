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
    public void CreateStartInfo_RunsHedgefiresOwnExecutableFromTheGameFolderWithoutAShell()
    {
        var root = @"E:\بازی\Company Of Heroes - Tales Of Valor";

        var info = GameProcess.CreateStartInfo(root, skipMovies: false);

        Assert.Equal(Path.Combine(root, "HedgefireCOH.exe"), info.FileName);
        Assert.Equal(root, info.WorkingDirectory);
        Assert.False(info.UseShellExecute);
        Assert.Equal(["-mod", "Hedgefire", "-dev"], info.ArgumentList);
        Assert.Empty(info.Arguments);
    }

    [Fact]
    public void ProcessNames_SeeTheOriginalGameAndHedgefiresExecutable()
    {
        Assert.Equal(["RelicCOH", "HedgefireCOH"], GameProcess.ProcessNames);
        Assert.Equal("HedgefireCOH.exe", GameProcess.Executable);
    }

    [Fact]
    public void CreateDevKitStartInfo_RunsStartModCmdFromTheKit()
    {
        var root = @"E:\Games\Company Of Heroes - Tales Of Valor";

        var info = GameProcess.CreateDevKitStartInfo(root);

        Assert.Equal(Path.Combine(Environment.SystemDirectory, "cmd.exe"), info.FileName);
        Assert.Equal(["/c", Path.Combine(root, "_Modding", "Start-Mod.cmd")], info.ArgumentList);
        Assert.Equal(Path.Combine(root, "_Modding"), info.WorkingDirectory);
    }
}
