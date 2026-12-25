namespace Hedgefire.Launcher.Core.Friends;

/// <summary>A friend this PC opens a RustDesk tunnel to, so that the game's LAN match reaches them (docs/rustdesk-play.md).</summary>
/// <param name="Name">What the player calls the friend; only the window shows it.</param>
/// <param name="RustDeskId">The friend's RustDesk ID, as <see cref="FriendBook.TryReadId"/> reads one.</param>
/// <param name="Port">This PC's end of the tunnel; the game knows the friend by it.</param>
/// <param name="Plays">Ticked by the player: "Open tunnels" opens this friend's.</param>
public sealed record GameFriend(string Name, string RustDeskId, int Port, bool Plays)
{
    /// <summary>What a log or a message may show: neither the name nor the ID.</summary>
    public override string ToString() => $"friend on port {Port}";
}

/// <summary>Why a friend was not added, or the tunnels not opened; the window has the words for it.</summary>
public enum FriendProblem
{
    NameMissing,
    IdInvalid,
    IdTaken,
    Full,
    NotSaved,
    RustDeskFailed,
}
