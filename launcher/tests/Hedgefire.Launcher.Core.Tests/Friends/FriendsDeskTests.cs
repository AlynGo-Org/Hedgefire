using System.ComponentModel;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Settings;
using Serilog;
using Serilog.Core;
using Serilog.Events;

namespace Hedgefire.Launcher.Core.Tests.Friends;

public sealed class FriendsDeskTests : IDisposable
{
    private readonly TempDir _temp = new();
    private readonly FakeRustDesk _rustDesk = new();
    private readonly FakePorts _ports = new();
    private readonly LogLines _log = new();
    private readonly List<TimeSpan> _pauses = [];

    public void Dispose() => _temp.Dispose();

    private SettingsStore Settings => new(_temp.Path);

    private FriendsDesk Desk(SettingsStore? settings = null, Func<TimeSpan, Task>? pause = null) =>
        new(settings ?? Settings, _rustDesk, _ports, new LoggerConfiguration().WriteTo.Sink(_log).CreateLogger(), pause ?? (time =>
        {
            _pauses.Add(time);
            return Task.CompletedTask;
        }));

    [Fact]
    public void Friends_AreThereAgainAtTheNextStart()
    {
        var desk = Desk();
        Assert.Null(desk.Add("One", "111 111 111"));
        Assert.Null(desk.Add("Two", "222222222"));
        desk.SetPlays(6121, false);

        Assert.Equal([new GameFriend("One", "111111111", 6121, false), new GameFriend("Two", "222222222", 6122, true)], Desk().Friends);
    }

    [Fact]
    public async Task OpenTunnels_OpensEachTickedAndClosedFriendOnce_OneAfterAnother()
    {
        var desk = Desk();
        desk.Add("Open already", "111111111");
        desk.Add("Two", "222222222");
        desk.Add("Not tonight", "333333333");
        desk.Add("Four", "444444444");
        desk.SetPlays(6123, false);
        _ports.Open.Add(6121);

        Assert.Null(await desk.OpenTunnelsAsync());

        Assert.Equal(["222222222", "444444444"], _rustDesk.Opened);
        Assert.Single(_pauses);
    }

    [Fact]
    public async Task OpenTunnels_PressedTwice_OpensNothingTwice()
    {
        var gate = new TaskCompletionSource();
        var desk = Desk(pause: _ => gate.Task);
        desk.Add("One", "111111111");
        desk.Add("Two", "222222222");

        var first = desk.OpenTunnelsAsync();
        var second = desk.OpenTunnelsAsync();
        gate.SetResult();
        await Task.WhenAll(first, second);

        Assert.Equal(["111111111", "222222222"], _rustDesk.Opened);
    }

    [Fact]
    public async Task OpenTunnels_WhenWindowsRefuses_SaysSoAndLogsNoFriend()
    {
        var desk = Desk();
        desk.Add("Trader", "123456789");
        _rustDesk.Failure = new Win32Exception(1155);

        Assert.Equal(FriendProblem.RustDeskFailed, await desk.OpenTunnelsAsync());

        Assert.NotEmpty(_log.Lines);
        Assert.DoesNotContain(_log.Lines, line => line.Contains("Trader", StringComparison.Ordinal) || line.Contains("123456789", StringComparison.Ordinal));
    }

    [Fact]
    public void Add_WhenTheSettingsCannotBeWritten_KeepsTheListAsItWas()
    {
        var settings = Settings;
        Directory.CreateDirectory(settings.FilePath + ".tmp");  // stands where the new file would be written

        var desk = Desk(settings);

        Assert.Equal(FriendProblem.NotSaved, desk.Add("One", "111111111"));
        Assert.Empty(desk.Friends);
    }

    [Fact]
    public void TheAddress_IsRustDesksOwnForTunnels()
    {
        var info = RustDesk.CreateStartInfo("123456789");
        Assert.Equal("rustdesk://port-forward/123456789", info.FileName);
        Assert.True(info.UseShellExecute);
    }

    [Fact]
    public void ListeningPorts_AreReadFromWindows_OnlyThoseOfFriends()
    {
        using var other = new System.Net.Sockets.TcpListener(System.Net.IPAddress.Loopback, 0);
        other.Start();

        var open = new TunnelPorts().Listening();

        Assert.All(open, port => Assert.InRange(port, FriendBook.FirstPort, FriendBook.FirstPort + FriendBook.MostFriends - 1));
        Assert.Equal([6121, 6127], TunnelPorts.OfFriends([
            new(System.Net.IPAddress.Loopback, 6121), new(System.Net.IPAddress.Any, 6127), new(System.Net.IPAddress.Loopback, 6112),
            new(System.Net.IPAddress.Parse("192.0.2.7"), 6122), new(System.Net.IPAddress.Loopback, 6128)]).Order());
    }

    private sealed class FakeRustDesk : IRustDesk
    {
        public List<string> Opened { get; } = [];

        public Exception? Failure { get; set; }

        public bool IsInstalled() => true;

        public void OpenTunnels(string rustDeskId)
        {
            if (Failure is not null)
            {
                throw Failure;
            }

            Opened.Add(rustDeskId);
        }
    }

    private sealed class FakePorts : ITunnelPorts
    {
        public HashSet<int> Open { get; } = [];

        public IReadOnlySet<int> Listening() => Open;
    }

    private sealed class LogLines : ILogEventSink
    {
        public List<string> Lines { get; } = [];

        public void Emit(LogEvent logEvent) => Lines.Add(logEvent.RenderMessage(System.Globalization.CultureInfo.InvariantCulture) + logEvent.Exception);
    }
}
