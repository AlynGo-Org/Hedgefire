using Hedgefire.Launcher.Core.Friends;

namespace Hedgefire.Launcher.Core.Tests.Friends;

/// <summary>What the launcher does to RustDesk's files, and what it leaves alone.</summary>
public sealed class RustDeskTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    private string Peers => Path.Combine(_temp.Path, "RustDesk", "config", "peers");

    private string Peer => Path.Combine(Peers, "123456789.toml");

    private RustDesk Create()
    {
        Directory.CreateDirectory(Peers);
        return new RustDesk(_temp.Path);
    }

    [Fact]
    public void KeepTunnel_WritesTheRow_OnceAndLeavesNoFileBeside()
    {
        var rustDesk = Create();
        File.WriteAllText(Peer, "view_style = 'adaptive'\nport_forwards = []\n");

        Assert.True(rustDesk.KeepTunnel("123456789", 6121));

        Assert.Equal("view_style = 'adaptive'\nport_forwards = [[6121, 'localhost', 6112]]\n", File.ReadAllText(Peer));
        Assert.Equal([Peer], Directory.GetFiles(Peers));

        var written = File.GetLastWriteTimeUtc(Peer);
        Assert.True(rustDesk.KeepTunnel("123456789", 6121));
        Assert.Equal(written, File.GetLastWriteTimeUtc(Peer));
    }

    [Fact]
    public void KeepTunnel_ForAFriendRustDeskNeverMet_StartsTheirFile()
    {
        var rustDesk = Create();

        Assert.True(rustDesk.KeepTunnel("123456789", 6122));

        Assert.Equal("port_forwards = [[6122, 'localhost', 6112]]\n", File.ReadAllText(Peer));
    }

    [Fact]
    public void KeepTunnel_WhenTheFileIsNotUnderstood_TouchesNothingAndSaysSo()
    {
        var rustDesk = Create();
        File.WriteAllText(Peer, "port_forwards = [[");

        Assert.False(rustDesk.KeepTunnel("123456789", 6121));

        Assert.Equal("port_forwards = [[", File.ReadAllText(Peer));
        Assert.Equal([Peer], Directory.GetFiles(Peers));
    }

    [Fact]
    public void KeepTunnel_WhereRustDeskHasNoFolder_MakesNone()
    {
        Assert.False(new RustDesk(_temp.Path).KeepTunnel("123456789", 6121));

        Assert.Empty(Directory.GetFileSystemEntries(_temp.Path));
    }

    [Fact]
    public void KeepTunnel_WhileRustDeskHoldsTheFile_SaysSo()
    {
        var rustDesk = Create();
        File.WriteAllText(Peer, "port_forwards = []\n");
        using var held = new FileStream(Peer, FileMode.Open, FileAccess.Read, FileShare.Read);  // it can be read, but not replaced

        Assert.False(rustDesk.KeepTunnel("123456789", 6121));

        Assert.Equal("port_forwards = []\n", File.ReadAllText(Peer));
        Assert.Equal([Peer], Directory.GetFiles(Peers));
    }

    [Fact]
    public void ForgetTunnel_TakesTheRowOut_AndNeedsNoFile()
    {
        var rustDesk = Create();
        rustDesk.ForgetTunnel("123456789", 6121);
        Assert.Empty(Directory.GetFiles(Peers));

        File.WriteAllText(Peer, "port_forwards = [[6121, 'localhost', 6112], [22025, 'localhost', 22]]\n");
        rustDesk.ForgetTunnel("123456789", 6121);
        Assert.Equal("port_forwards = [[22025, 'localhost', 22]]\n", File.ReadAllText(Peer));
    }

    [Fact]
    public void TheAddress_IsRustDesksOwnForTunnels()
    {
        var info = RustDesk.CreateStartInfo("123456789");
        Assert.Equal("rustdesk://port-forward/123456789", info.FileName);
        Assert.True(info.UseShellExecute);
    }

    [Fact]
    public void RustDesk_DoesNotStandInTheLaunchersFolder()
    {
        // It stays open long after the launcher, and Windows cannot replace a folder that a running program stands in.
        Assert.Equal(Environment.SystemDirectory, RustDesk.CreateStartInfo("123456789").WorkingDirectory);
    }
}
