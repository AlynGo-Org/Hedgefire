using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>
/// The rules of the list of friends: who may be on it, and the port each one's tunnel has on this PC. The game dials these
/// ports and no others (net/links.c), so there is room for seven.
/// </summary>
public static partial class FriendBook
{
    public const int FirstPort = 6121;
    public const int MostFriends = 7;

    /// <summary>The port a friend's game waits on: the far end of every tunnel.</summary>
    public const int GamePort = 6112;

    /// <summary>
    /// Reads a RustDesk ID as people paste and type it: with spaces, with the digits of any script, with the invisible
    /// marks of right-to-left text. What is left must be a number as RustDesk gives them, or a name its owner chose
    /// there; nothing else ever reaches the address that opens RustDesk.
    /// </summary>
    public static bool TryReadId(string? text, out string id)
    {
        var read = new StringBuilder();
        foreach (var character in (text ?? string.Empty).Trim())
        {
            var digit = CharUnicodeInfo.GetDecimalDigitValue(character);
            if (digit >= 0)
            {
                read.Append(digit);
            }
            else if (!char.IsWhiteSpace(character) && CharUnicodeInfo.GetUnicodeCategory(character) != UnicodeCategory.Format)
            {
                read.Append(character);
            }
        }

        var number = read.ToString();
        id = NumberPattern().IsMatch(number) ? number : ChosenPattern().IsMatch(text?.Trim() ?? string.Empty) ? text!.Trim() : string.Empty;
        return id.Length > 0;
    }

    /// <summary>What stands in the way of adding this friend; null when nothing does.</summary>
    public static FriendProblem? Problem(IReadOnlyList<GameFriend> friends, string? name, string? id)
    {
        ArgumentNullException.ThrowIfNull(friends);
        if (friends.Count >= MostFriends)
        {
            return FriendProblem.Full;
        }

        if (string.IsNullOrWhiteSpace(name))
        {
            return FriendProblem.NameMissing;
        }

        if (!TryReadId(id, out var read))
        {
            return FriendProblem.IdInvalid;
        }

        return friends.Any(friend => friend.RustDeskId.Equals(read, StringComparison.OrdinalIgnoreCase)) ? FriendProblem.IdTaken : null;
    }

    /// <summary>
    /// The list with a new friend on the first free port, in the order of the ports. One that something listens on
    /// (<paramref name="busy"/>) is taken last: an old tunnel may still stand there, and it leads to somebody else.
    /// </summary>
    public static IReadOnlyList<GameFriend> Add(IReadOnlyList<GameFriend> friends, string name, string id, IReadOnlySet<int>? busy = null)
    {
        if (Problem(friends, name, id) is { } problem || !TryReadId(id, out var read))
        {
            throw new ArgumentException($"This friend cannot be added: {Problem(friends, name, id)}.", nameof(id));
        }

        var port = Enumerable.Range(FirstPort, MostFriends).Except(friends.Select(friend => friend.Port)).OrderBy(port => busy?.Contains(port) ?? false).First();
        return InOrder([.. friends, new GameFriend(name.Trim(), read, port, Plays: true)]);
    }

    public static IReadOnlyList<GameFriend> Remove(IReadOnlyList<GameFriend> friends, int port) => [.. friends.Where(friend => friend.Port != port)];

    public static IReadOnlyList<GameFriend> SetPlays(IReadOnlyList<GameFriend> friends, int port, bool plays) =>
        [.. friends.Select(friend => friend.Port == port ? friend with { Plays = plays } : friend)];

    /// <summary>
    /// The friends of a settings file, whoever wrote it: an entry without a name or a readable ID, or with the ID of one
    /// before it, is left out, and a friend whose port is not a tunnel's, or is another friend's, gets a free one.
    /// </summary>
    public static IReadOnlyList<GameFriend> Repair(IReadOnlyList<GameFriend?>? friends)
    {
        var readable = (friends ?? [])
            .Where(friend => friend is not null && !string.IsNullOrWhiteSpace(friend.Name) && TryReadId(friend.RustDeskId, out _))
            .Select(friend => friend! with { RustDeskId = TryReadId(friend!.RustDeskId, out var id) ? id : string.Empty })
            .DistinctBy(friend => friend.RustDeskId, StringComparer.OrdinalIgnoreCase)
            .Take(MostFriends)
            .ToList();
        if (readable.Count == 0)
        {
            return [];
        }

        var taken = new HashSet<int>();
        var keepsItsPort = readable.ConvertAll(friend => friend.Port is >= FirstPort and < FirstPort + MostFriends && taken.Add(friend.Port));
        return [.. readable.Zip(keepsItsPort, (friend, keeps) => keeps ? friend : friend with { Port = TakeFreePort(taken) })];
    }

    private static int TakeFreePort(HashSet<int> taken) => Enumerable.Range(FirstPort, MostFriends).First(taken.Add);

    private static IReadOnlyList<GameFriend> InOrder(IEnumerable<GameFriend> friends) => [.. friends.OrderBy(friend => friend.Port)];

    [GeneratedRegex("^[0-9]{6,16}$", RegexOptions.CultureInvariant)]
    private static partial Regex NumberPattern();

    /// <summary>RustDesk's own rule for an ID its owner chooses.</summary>
    [GeneratedRegex("^[A-Za-z][A-Za-z0-9_-]{5,15}$", RegexOptions.CultureInvariant)]
    private static partial Regex ChosenPattern();
}
