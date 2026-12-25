using System.Globalization;
using Tomlyn.Parsing;
using Tomlyn.Syntax;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>
/// RustDesk's own file for one friend (its source, 1.5.5: PeerConfig). Among much else it lists the tunnels that RustDesk
/// opens by itself with its tunnelling window for that friend, each as local port, host and remote port. Only that list is
/// changed here, and in it only the tunnel to the friend's game; the rest of the text stays as RustDesk wrote it.
/// </summary>
internal static class RustDeskPeer
{
    private const string List = "port_forwards";
    private const string FarEnd = "localhost";

    /// <summary>The text with the game's tunnel on this local port; null when it is there already.</summary>
    /// <exception cref="InvalidDataException">The text is not what RustDesk writes; nobody should write over it.</exception>
    public static string? WithTunnel(string text, int localPort)
    {
        var list = Read(text);
        return list.Tunnels.Any(tunnel => tunnel.IsGames(localPort))
            ? null
            : list.Rewrite([.. list.Tunnels.Where(tunnel => tunnel.LocalPort != localPort), new Tunnel(localPort, FarEnd, FriendBook.GamePort)]);
    }

    /// <summary>The text without the game's tunnel on this local port; null when it is not there.</summary>
    /// <exception cref="InvalidDataException">The text is not what RustDesk writes; nobody should write over it.</exception>
    public static string? WithoutTunnel(string text, int localPort)
    {
        var list = Read(text);
        return list.Tunnels.Any(tunnel => tunnel.IsGames(localPort)) ? list.Rewrite(list.Tunnels.Where(tunnel => !tunnel.IsGames(localPort))) : null;
    }

    private static TunnelList Read(string text)
    {
        var document = SyntaxParser.Parse(text);
        if (document.HasErrors)
        {
            throw new InvalidDataException("RustDesk's file is not valid TOML.");
        }

        var entry = document.KeyValues.FirstOrDefault(entry => entry.Key?.ToString().Trim() == List);
        if (entry is null)
        {
            return new TunnelList(text, null, []);
        }

        return entry.Value is ArraySyntax rows
            ? new TunnelList(text, rows.Span, [.. rows.Items.Select(row => ReadTunnel(row.Value))])
            : throw new InvalidDataException("RustDesk's list of tunnels is no list.");
    }

    private static Tunnel ReadTunnel(ValueSyntax? row)
    {
        ValueSyntax?[] parts = row is ArraySyntax array ? [.. array.Items.Select(part => part.Value)] : [];
        return parts is [IntegerValueSyntax local, StringValueSyntax host, IntegerValueSyntax remote]
            && host.Value is { } name && !name.Any(character => character == '\'' || char.IsControl(character))
            ? new Tunnel(local.Value, name, remote.Value)
            : throw new InvalidDataException("A row of RustDesk's list of tunnels is not local port, host and remote port.");
    }

    private sealed record Tunnel(long LocalPort, string Host, long RemotePort)
    {
        /// <summary>Whether it leads to the friend's game: RustDesk takes an empty host for the friend's own PC.</summary>
        public bool IsGames(int localPort) => LocalPort == localPort && RemotePort == FriendBook.GamePort && Host is "" or FarEnd or "127.0.0.1" or "::1";

        public override string ToString() => string.Create(CultureInfo.InvariantCulture, $"[{LocalPort}, '{Host}', {RemotePort}]");
    }

    /// <summary>The tunnels in a text, and where their list stands in it; nowhere when RustDesk has not written one yet.</summary>
    private sealed record TunnelList(string Text, SourceSpan? Place, IReadOnlyList<Tunnel> Tunnels)
    {
        public string Rewrite(IEnumerable<Tunnel> tunnels)
        {
            var list = $"[{string.Join(", ", tunnels)}]";
            return Place is { } place
                ? string.Concat(Text.AsSpan(0, place.Offset), list, Text.AsSpan(place.Offset + place.Length))
                : $"{List} = {list}\n{Text}";  // before the first table, where a key belongs to the file itself
        }
    }
}
