using System.ComponentModel;
using Hedgefire.Launcher.Core.Settings;
using Serilog;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>
/// What the Friends panel does behind its window: keeps the list in the launcher's settings, and opens the tunnels of the
/// friends who play (docs/rustdesk-play.md, "The launcher's Friends panel"). It logs no name and no ID.
/// </summary>
public sealed class FriendsDesk(SettingsStore settings, IRustDesk rustDesk, ITunnelPorts ports, ILogger log, Func<TimeSpan, Task>? pause = null)
{
    /// <summary>Between two friends, so that RustDesk has opened one window before it is asked for the next.</summary>
    private static readonly TimeSpan BetweenFriends = TimeSpan.FromSeconds(1.5);

    private readonly Func<TimeSpan, Task> _pause = pause ?? Task.Delay;
    private Task<FriendProblem?>? _opening;

    public IReadOnlyList<GameFriend> Friends { get; private set; } = Read(settings, log);

    public bool IsRustDeskInstalled() => rustDesk.IsInstalled();

    public IReadOnlySet<int> OpenPorts() => ports.Listening();

    /// <summary>Adds the friend, or says why not.</summary>
    public FriendProblem? Add(string? name, string? id) =>
        FriendBook.Problem(Friends, name, id) ?? Change(friends => FriendBook.Add(friends, name!, id!));

    public FriendProblem? Remove(int port) => Change(friends => FriendBook.Remove(friends, port));

    public FriendProblem? SetPlays(int port, bool plays) => Change(friends => FriendBook.SetPlays(friends, port, plays));

    /// <summary>
    /// Opens RustDesk's window for every ticked friend whose tunnel is closed, one after another. Asked again while it is
    /// at it, it opens nothing twice.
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

            try
            {
                rustDesk.OpenTunnels(closed[index].RustDeskId);
                log.Information("RustDesk was asked for the tunnel on port {Port}", closed[index].Port);
            }
            catch (Exception error) when (error is Win32Exception or InvalidOperationException or IOException)
            {
                log.Warning("Windows could not open RustDesk for the tunnel on port {Port}: {Reason}", closed[index].Port, error.GetType().Name);
                return FriendProblem.RustDeskFailed;
            }
        }

        return null;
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
}
