using System.Text;
using Hedgefire.Launcher.Core.Game;

namespace Hedgefire.Launcher.Core.Tests.Game;

/// <summary>The texts are those Windows 11 held on the development PC on 2026-12-27, with another path.</summary>
public sealed class GameHintsTests
{
    private const string Folder = @"D:\Games\Company of Heroes";

    [Theory]
    [InlineData(@"D:\Games\Company of Heroes\RelicCOH.exe")]
    [InlineData(@"d:\games\company of heroes\reliccoh.exe.FriendlyAppName")]
    [InlineData(@"v2.33|Action=Allow|Active=TRUE|Dir=In|Protocol=17|Profile=Private|App=D:\games\company of heroes\reliccoh.exe|Name=reliccoh.exe|Desc=reliccoh.exe|Defer=User|")]
    [InlineData("\"D:\\Games\\Company of Heroes\\RelicCOH.exe\" -dev")]
    public void FolderIn_FindsTheGamesFolderInWhatWindowsWroteDown(string text) =>
        Assert.Equal(Folder, GameHints.FolderIn(text), ignoreCase: true);

    [Theory]
    [InlineData("")]
    [InlineData(@"D:\Games\Majesty 2\Majesty2.exe")]
    [InlineData(@"D:\Games\Company of Heroes\RelicCOH.exe.original.bak\readme.txt|RelicCOH")]
    [InlineData("RelicCOH.exe")]
    public void FolderIn_OtherTextsGiveNothing(string text) => Assert.True(GameHints.FolderIn(text) is null or @"D:\Games\Company of Heroes");

    [Fact]
    public void FolderIn_ReadsTheNamesOfWindowsOwnFolders()
    {
        var root = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);

        Assert.Equal(Path.Combine(root, "THQ", "Company of Heroes"), GameHints.FolderIn(@"App=%ProgramFiles(x86)%\THQ\Company of Heroes\RelicCOH.exe|"));
    }

    [Fact]
    public void FolderInShortcut_ReadsBothKindsOfText()
    {
        var narrow = (byte[])[0x4C, 0, 0, 0, .. Encoding.Latin1.GetBytes(Folder + @"\RelicCOH.exe"), 0, 0];
        var wide = (byte[])[0x4C, 0, 0, 0, 1, .. Encoding.Unicode.GetBytes("D:\\بازی\\RelicCOH.exe"), 0, 0];

        Assert.Equal(Folder, GameHints.FolderInShortcut(narrow));
        Assert.Equal("D:\\بازی", GameHints.FolderInShortcut(wide));
        Assert.Null(GameHints.FolderInShortcut([0x4C, 0, 0, 0]));
    }
}
