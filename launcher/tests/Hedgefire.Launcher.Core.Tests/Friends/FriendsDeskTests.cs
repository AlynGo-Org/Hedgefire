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
    private readonly HandClock _clock = new();

    public void Dispose() => _temp.Dispose();

    private SettingsStore Settings => new(_temp.Path);

    private FriendsDesk Desk(SettingsStore? settings = null, Func<TimeSpan, Task>? pause = null) =>
        new(settings ?? Settings, _rustDesk, _ports, new LoggerConfiguration().WriteTo.Sink(_log).CreateLogger(), pause ?? (time =>
        {
            _pauses.Add(time);
            return Task.CompletedTask;
        }), _clock);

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
    public async Task OpenTunnels_GivesRustDeskTheTunnel_ThenOpensItsWindow_ForEachTickedAndClosedFriend()
    {
        var desk = Desk();
        desk.Add("Open already", "111111111");
        desk.Add("Two", "222222222");
        desk.Add("Not tonight", "333333333");
        desk.Add("Four", "444444444");
        desk.SetPlays(6123, false);
        _ports.Open.Add(6121);

        Assert.Null(await desk.OpenTunnelsAsync());

        Assert.Equal(["keep 222222222 6122", "open 222222222", "keep 444444444 6124", "open 444444444"], _rustDesk.Told);
        Assert.Single(_pauses);
    }

    [Fact]
    public async Task ATunnelAskedFor_IsOpening_ThenStuck_UntilItOpens()
    {
        var desk = Desk();
        desk.Add("One", "111111111");
        desk.Add("Two", "222222222");
        desk.SetPlays(6122, false);
        Assert.Equal(TunnelState.Closed, desk.Tunnels()[6121]);

        await desk.OpenTunnelsAsync();
        Assert.Equal([TunnelState.Opening, TunnelState.Closed], [desk.Tunnels()[6121], desk.Tunnels()[6122]]);
        _clock.Now += TimeSpan.FromSeconds(11);
        Assert.Equal(TunnelState.Opening, desk.Tunnels()[6121]);
        _clock.Now += TimeSpan.FromSeconds(1);
        Assert.Equal(TunnelState.Stuck, desk.Tunnels()[6121]);

        await desk.OpenTunnelsAsync();
        Assert.Equal(TunnelState.Opening, desk.Tunnels()[6121]);
        _ports.Open.Add(6121);
        Assert.Equal(TunnelState.Open, desk.Tunnels()[6121]);

        _clock.Now += TimeSpan.FromHours(3);
        _ports.Open.Clear();
        Assert.Equal(TunnelState.Closed, desk.Tunnels()[6121]);  // RustDesk was closed after the evening: nothing is in the way
    }

    [Fact]
    public async Task WhenRustDesksFileDoesNotTakeTheTunnel_ItsWindowOpensAndThePlayerHasToTypeIt()
    {
        var desk = Desk();
        desk.Add("Trader", "123456789");
        _rustDesk.TakesTunnels = false;

        Assert.Null(await desk.OpenTunnelsAsync());

        Assert.Contains("open 123456789", _rustDesk.Told);
        Assert.Equal(TunnelState.ToType, desk.Tunnels()[6121]);
        Assert.Contains(_log.Lines, line => line.Contains("did not take", StringComparison.Ordinal));
        Assert.DoesNotContain(_log.Lines, line => line.Contains("Trader", StringComparison.Ordinal) || line.Contains("123456789", StringComparison.Ordinal));
    }

    [Fact]
    public void Remove_TakesTheTunnelOutOfRustDesksListToo()
    {
        var desk = Desk();
        desk.Add("One", "111111111");
        desk.Add("Two", "222222222");

        Assert.Null(desk.Remove(6122));

        Assert.Equal(["forget 222222222 6122"], _rustDesk.Told);
        Assert.Equal([6121], desk.Tunnels().Keys);
    }

    [Fact]
    public void Add_LeavesAPortAlone_WhereAnOldTunnelStillStands()
    {
        // RustDesk goes on listening for a friend who was taken off the list, until its window or RustDesk itself is closed.
        var desk = Desk();
        desk.Add("One", "111111111");
        _ports.Open.Add(6121);
        desk.Remove(6121);

        desk.Add("Two", "222222222");

        Assert.Equal([new GameFriend("Two", "222222222", 6122, true)], desk.Friends);
        Assert.Equal(TunnelState.Closed, desk.Tunnels()[6122]);
    }

    [Fact]
    public void Add_TakesABusyPort_WhenNoOtherIsLeft()
    {
        var desk = Desk();
        _ports.Open.UnionWith(Enumerable.Range(6121, 7));

        Assert.Null(desk.Add("One", "111111111"));

        Assert.Equal([6121], desk.Friends.Select(friend => friend.Port));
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

        Assert.Equal(["keep 111111111 6121", "open 111111111", "keep 222222222 6122", "open 222222222"], _rustDesk.Told);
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
        /// <summary>Everything it was asked to do, in order.</summary>
        public List<string> Told { get; } = [];

        public bool TakesTunnels { get; set; } = true;

        public Exception? Failure { get; set; }

        public bool IsInstalled() => true;

        public bool KeepTunnel(string rustDeskId, int localPort)
        {
            Told.Add($"keep {rustDeskId} {localPort}");
            return TakesTunnels;
        }

        public void ForgetTunnel(string rustDeskId, int localPort) => Told.Add($"forget {rustDeskId} {localPort}");

        public void OpenTunnels(string rustDeskId)
        {
            if (Failure is not null)
            {
                throw Failure;
            }

            Told.Add($"open {rustDeskId}");
        }
    }

    private sealed class FakePorts : ITunnelPorts
    {
        public HashSet<int> Open { get; } = [];

        public IReadOnlySet<int> Listening() => Open;
    }

    private sealed class HandClock : TimeProvider
    {
        public DateTimeOffset Now { get; set; } = new(2026, 12, 26, 20, 0, 0, TimeSpan.Zero);

        public override DateTimeOffset GetUtcNow() => Now;
    }

    private sealed class LogLines : ILogEventSink
    {
        public List<string> Lines { get; } = [];

        public void Emit(LogEvent logEvent) => Lines.Add(logEvent.RenderMessage(System.Globalization.CultureInfo.InvariantCulture) + logEvent.Exception);
    }
}
