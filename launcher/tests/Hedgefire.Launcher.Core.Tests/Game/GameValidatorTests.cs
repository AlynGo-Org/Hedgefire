using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Tests.Game;

public sealed class GameValidatorTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    [Fact]
    public void Validate_RealLayout_IsValid()
    {
        var root = FakeGame.Create(_temp.Path);

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.Valid, result.Status);
        Assert.Equal(new Version(2, 602, 0, 199), result.FoundVersion);
        Assert.Empty(result.Missing);
    }

    [Fact]
    public void Validate_WrongVersion_ReportsFoundVersion()
    {
        var notepad = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), "System32", "notepad.exe");
        var root = FakeGame.Create(_temp.Path, executableSource: notepad);

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.WrongVersion, result.Status);
        Assert.NotNull(result.FoundVersion);
        Assert.NotEqual(GameValidator.RequiredVersion, result.FoundVersion);
    }

    [Fact]
    public void Validate_DisconnectTimeoutBuild_IsValid()
    {
        var patched = TestGame.WithFileVersion(_temp.Path, new Version(2, 603, 0, 199));
        var root = FakeGame.Create(_temp.Path, executableSource: patched);

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.Valid, result.Status);
        Assert.Equal(new Version(2, 603, 0, 199), result.FoundVersion);
    }

    /// <summary>A copy made by hand can have left it so. It is the game's folder; whether that build can stay is for the sync to say (SyncTests).</summary>
    [Fact]
    public void Validate_HedgefiresBuildWithoutTheKeptOriginal_IsTheGamesFolder()
    {
        var other = TestGame.WithFileVersion(_temp.Path, new Version(2, 604, 0, 199));
        var root = FakeGame.Create(_temp.Path, executableSource: other);

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.Valid, result.Status);
        Assert.Equal(new Version(2, 604, 0, 199), result.FoundVersion);
    }

    [Fact]
    public void Validate_HedgefiresBuildBesideTheKeptOriginal_JudgesTheOriginal()
    {
        var root = FakeGame.Create(_temp.Path, executableSource: TestGame.WithFileVersion(_temp.Path, new Version(2, 604, 0, 199)));
        File.Copy(TestGame.Executable, Path.Combine(root, "RelicCOH.exe.original"));

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.Valid, result.Status);
        Assert.Equal(new Version(2, 602, 0, 199), result.FoundVersion);
    }

    [Fact]
    public void Validate_KeptOriginalOfAnotherBuild_IsWrongVersion()
    {
        var root = FakeGame.Create(_temp.Path);
        File.Copy(TestGame.WithFileVersion(_temp.Path, new Version(2, 700, 0, 199)), Path.Combine(root, "RelicCOH.exe.original"));

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.WrongVersion, result.Status);
        Assert.Equal(new Version(2, 700, 0, 199), result.FoundVersion);
    }

    [Fact]
    public void Validate_MissingArchive_ListsIt()
    {
        var root = FakeGame.Create(_temp.Path, archive: false);

        var result = GameValidator.Validate(root);

        Assert.Equal(GameValidationStatus.MissingFiles, result.Status);
        Assert.Equal([Path.Combine("WW2", "Archives", "WW2Data.sga")], result.Missing);
    }

    [Fact]
    public void Validate_Subfolder_IsNotFoundWithHint()
    {
        var root = FakeGame.Create(_temp.Path);
        var subfolder = Directory.CreateDirectory(Path.Combine(root, "WW2", "Archives")).FullName;

        var result = GameValidator.Validate(subfolder);

        Assert.Equal(GameValidationStatus.NotFound, result.Status);
        Assert.Equal(root, result.SuggestedRoot);
    }

    [Fact]
    public void Validate_MissingFolder_IsNotFoundWithoutHint()
    {
        var result = GameValidator.Validate(Path.Combine(_temp.Path, "no-such-folder"));

        Assert.Equal(GameValidationStatus.NotFound, result.Status);
        Assert.Null(result.SuggestedRoot);
    }

    [Fact]
    public void DevInstall_DetectsKit()
    {
        var root = FakeGame.Create(_temp.Path);
        Assert.False(DevInstall.IsDevInstall(root));

        Directory.CreateDirectory(Path.Combine(root, "Hedgefire", "Source", ".git"));

        Assert.True(DevInstall.IsDevInstall(root));
    }
}
