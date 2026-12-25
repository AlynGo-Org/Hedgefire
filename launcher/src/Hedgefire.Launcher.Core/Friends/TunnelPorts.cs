using System.Net;
using System.Net.NetworkInformation;

namespace Hedgefire.Launcher.Core.Friends;

public interface ITunnelPorts
{
    /// <summary>The friends' ports something listens on now: their tunnels are open.</summary>
    IReadOnlySet<int> Listening();
}

/// <summary>Windows' own list of listening ports; no tunnel is touched to find out.</summary>
public sealed class TunnelPorts : ITunnelPorts
{
    public IReadOnlySet<int> Listening() => OfFriends(IPGlobalProperties.GetIPGlobalProperties().GetActiveTcpListeners());

    internal static IReadOnlySet<int> OfFriends(IEnumerable<IPEndPoint> listeners) =>
        listeners
            .Where(end => end.Port is >= FriendBook.FirstPort and < FriendBook.FirstPort + FriendBook.MostFriends
                && (IPAddress.IsLoopback(end.Address) || end.Address.Equals(IPAddress.Any)))
            .Select(end => end.Port)
            .ToHashSet();
}
