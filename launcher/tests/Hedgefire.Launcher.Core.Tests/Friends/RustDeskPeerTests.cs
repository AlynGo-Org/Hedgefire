using Hedgefire.Launcher.Core.Friends;

namespace Hedgefire.Launcher.Core.Tests.Friends;

/// <summary>RustDesk's own file for a friend, as its version 1.5.5 writes it; the values are made up.</summary>
public sealed class RustDeskPeerTests
{
    private const string Before = """
        password = [
            48,
            49,
        ]
        view_style = 'adaptive'

        """;

    private const string After = """

        direct_failures = 0
        keyboard_mode = 'map'

        [options]
        codec-preference = 'auto'
        port_forwards = 'a key of the same name in a table is not the list'

        [info]
        username = 'Trader'
        platform = 'Windows'
        """;

    private const string GameRow = "[6121, 'localhost', 6112]";

    private static string File(string rows) => $"{Before}port_forwards = {rows}{After}";

    [Fact]
    public void AnEmptyList_GetsTheGamesTunnel_AndNothingElseChanges() =>
        Assert.Equal(File($"[{GameRow}]"), RustDeskPeer.WithTunnel(File("[]"), 6121));

    [Fact]
    public void OtherTunnels_Stay()
    {
        const string Support = """
            [
                [
                22025,
                'localhost',
                22,
            ],
                [
                13389,
                '192.0.2.7',
                3389,
            ],
            ]
            """;

        Assert.Equal(File($"[[22025, 'localhost', 22], [13389, '192.0.2.7', 3389], {GameRow}]"), RustDeskPeer.WithTunnel(File(Support), 6121));
    }

    [Theory]
    [InlineData("[[6121, 'localhost', 6112]]")]
    [InlineData("[[\n    6121,\n    'localhost',\n    6112,\n]]")]
    [InlineData("[[22025, 'localhost', 22], [6121, '', 6112]]")]
    [InlineData("[[6121, '127.0.0.1', 6112]]")]
    public void ATunnelThatIsThere_IsLeftAsItIs(string rows) => Assert.Null(RustDeskPeer.WithTunnel(File(rows), 6121));

    [Theory]
    [InlineData("[[6121, 'localhost', 6121]]")]
    [InlineData("[[6121, '192.0.2.7', 6112]]")]
    public void AWrongRowOnTheFriendsPort_IsPutRight(string rows) => Assert.Equal(File($"[{GameRow}]"), RustDeskPeer.WithTunnel(File(rows), 6121));

    [Fact]
    public void AFileWithoutTheList_GetsItBeforeTheFirstTable()
    {
        Assert.Equal($"port_forwards = [{GameRow}]\n{Before}{After}", RustDeskPeer.WithTunnel(Before + After, 6121));
        Assert.Equal($"port_forwards = [{GameRow}]\n", RustDeskPeer.WithTunnel(string.Empty, 6121));
    }

    [Theory]
    [InlineData("port_forwards = [[6121")]
    [InlineData("port_forwards = []\nview_style = ")]
    [InlineData("port_forwards = 'none'")]
    [InlineData("port_forwards = [[6121, 'localhost']]")]
    public void AFileThatIsNotUnderstood_IsRefused(string text) =>
        Assert.Throws<InvalidDataException>(() => RustDeskPeer.WithTunnel(text, 6121));

    [Fact]
    public void WithoutTunnel_TakesOutTheGamesRowOnly()
    {
        Assert.Equal(File("[[22025, 'localhost', 22]]"), RustDeskPeer.WithoutTunnel(File($"[[22025, 'localhost', 22], {GameRow}]"), 6121));
        Assert.Equal(File("[]"), RustDeskPeer.WithoutTunnel(File($"[{GameRow}]"), 6121));
        Assert.Null(RustDeskPeer.WithoutTunnel(File("[[6121, 'localhost', 22]]"), 6121));  // the player's own, on the same port
        Assert.Null(RustDeskPeer.WithoutTunnel(Before + After, 6121));
    }
}
