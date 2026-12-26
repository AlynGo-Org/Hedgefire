using System.Collections.Concurrent;
using System.ComponentModel;
using Hedgefire.Launcher.Core.Settings;
using Serilog;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>How a friend's tunnel stands.</summary>
public enum TunnelState
{
    Closed,

    /// <summary>RustDesk was asked for it a moment ago.</summary>
    Opening,

    /// <summary>
    /// RustDesk was asked and did not open it: its window for this friend was open before, and then it only comes to the
    /// front, without reading its list of tunnels again.
    /// </summary>
    Stuck,

    /// <summary>RustDesk's file did not take the tunnel, so the player has to type it in RustDesk's window.</summary>
    ToType,

    Open,
}

/// <summary>
/// What the Friends panel does behind its window: keeps the list in the launcher's settings, and opens the tunnels of the
/// friends who play (docs/rustdesk-play.md, "The launcher's Friends panel"). It logs no name and no ID.
/// </summary>
public sealed class FriendsDesk(
    SettingsStore settings, IRustDesk rustDesk, ITunnelPorts ports, ILogger log, Func<TimeSpan, Task>? pause = null, TimeProvider? time = null)
{
    /// <summary>Between two friends, so that RustDesk has opened one window before it is asked for the next.</summary>
    private static readonly TimeSpan BetweenFriends = TimeSpan.FromSeconds(1.5);

    /// <summary>RustDesk opens the port as soon as its window is there; a RustDesk that has to start first takes some seconds.</summary>
    private static readonly TimeSpan OpensWithin = TimeSpan.FromSeconds(12);

    private readonly Func<TimeSpan, Task> _pause = pause ?? Task.Delay;
    private readonly TimeProvider _time = time ?? TimeProvider.System;
    private readonly ConcurrentDictionary<int, Asked> _asked = [];  // the window reads it while the tunnels are being opened
    private Task<FriendProblem?>? _opening;

    public IReadOnlyList<GameFriend> Friends { get; private set; } = Read(settings, log);

    public bool IsRustDeskInstalled() => rustDesk.IsInstalled();

    /// <summary>The friends' ports and how the tunnel on each one stands now.</summary>
    public IReadOnlyDictionary<int, TunnelState> Tunnels()
    {
        var open = ports.Listening();
        foreach (var port in open)
        {
            _asked.TryRemove(port, out _);  // when it closes one day, that has nothing to do with this time
        }

        return Friends.ToDictionary(friend => friend.Port, friend => open.Contains(friend.Port) ? TunnelState.Open : StateOfClosed(friend.Port));
    }

    /// <summary>Adds the friend, or says why not.</summary>
    public FriendProblem? Add(string? name, string? id) =>
        FriendBook.Problem(Friends, name, id) ?? Change(friends => FriendBook.Add(friends, name!, id!, ports.Listening()));

    /// <summary>Takes the friend off the list, and the tunnel this launcher put into RustDesk's: the port goes to the next friend.</summary>
    public FriendProblem? Remove(int port)
    {
        var leaving = Friends.FirstOrDefault(friend => friend.Port == port);
        var problem = Change(friends => FriendBook.Remove(friends, port));
        if (problem is null && leaving is not null)
        {
            rustDesk.ForgetTunnel(leaving.RustDeskId, port);
            _asked.TryRemove(port, out _);
        }

        return problem;
    }

    public FriendProblem? SetPlays(int port, bool plays) => Change(friends => FriendBook.SetPlays(friends, port, plays));

    /// <summary>
    /// Opens the tunnel of every ticked friend that is closed, one after another: RustDesk gets the row for it and is asked
    /// to open its window for the friend. Asked again while it is at it, it opens nothing twice.
    /// </summary>
    public Task<FriendProblem?> OpenTunnelsAsync()
    {
        if (_opening is null or { IsCompleted: true })
        {
            _opening = OpenAsync();
        }

        return _opening;
    }

    private async Task<FriendProblem?> OpenAsync()
    {
        var open = ports.Listening();
        var closed = Friends.Where(friend => friend.Plays && !open.Contains(friend.Port)).ToList();
        for (var index = 0; index < closed.Count; index++)
        {
            if (index > 0)
            {
                await _pause(BetweenFriends).ConfigureAwait(false);
            }

            var friend = closed[index];
            try
            {
                var kept = rustDesk.KeepTunnel(friend.RustDeskId, friend.Port);
                rustDesk.OpenTunnels(friend.RustDeskId);
                _asked[friend.Port] = new Asked(_time.GetUtcNow(), kept);
                log.Information("RustDesk was asked for the tunnel on port {Port}; its list {Took} the tunnel", friend.Port, kept ? "has" : "did not take");
            }
            catch (Exception error) when (error is Win32Exception or InvalidOperationException or IOException)
            {
                log.Warning("Windows could not open RustDesk for the tunnel on port {Port}: {Reason}", friend.Port, error.GetType().Name);
                return FriendProblem.RustDeskFailed;
            }
        }

        return null;
    }

    private TunnelState StateOfClosed(int port)
    {
        if (!_asked.TryGetValue(port, out var asked))
        {
            return TunnelState.Closed;
        }

        return !asked.Kept ? TunnelState.ToType : _time.GetUtcNow() - asked.At < OpensWithin ? TunnelState.Opening : TunnelState.Stuck;
    }

    private FriendProblem? Change(Func<IReadOnlyList<GameFriend>, IReadOnlyList<GameFriend>> change)
    {
        try
        {
            Friends = settings.Update(current => current with { Friends = change(current.Friends) }).Friends;
            return null;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            log.Warning(error, "The friends could not be saved in the settings");
            return FriendProblem.NotSaved;
        }
    }

    private static IReadOnlyList<GameFriend> Read(SettingsStore settings, ILogger log)
    {
        try
        {
            return settings.Load().Friends;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            log.Warning(error, "The friends could not be read from the settings");
            return [];
        }
    }

    /// <summary>When RustDesk was last asked for a tunnel, and whether its list had it by then.</summary>
    private readonly record struct Asked(DateTimeOffset At, bool Kept);
}
