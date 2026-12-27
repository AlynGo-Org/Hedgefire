using System.IO.Compression;
using System.IO.Hashing;
using System.Text.Json;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// What Hedgefire changes in one of the game's two programs, without the program: for every place the checksums of what may stand there and the bytes that come there,
/// then what is appended. scripts/game_patch.py writes it, and both sides are tested with the same files (tests/data/patches). Every place is compared before anything is
/// made of the file, so another program or another version of the game is refused; a file that differs elsewhere is taken, for the game's executable is not the same
/// bit for bit on every PC.
/// </summary>
public sealed class GamePatch
{
    private const int KnownFormat = 1;

    private readonly string _target;
    private readonly string _base;
    private readonly int _keep;
    private readonly int _resultSize;
    private readonly HashSet<string> _knownBases;
    private readonly List<Place> _places;
    private readonly byte[] _append;

    private GamePatch(JsonElement patch)
    {
        var format = patch.GetProperty("format").GetInt32();
        if (format != KnownFormat)
        {
            throw new FormatException($"a patch of format {format} is not known to this launcher");
        }

        _target = Text(patch, "target");
        _base = Text(patch, "base");
        _keep = patch.GetProperty("keep").GetInt32();
        _resultSize = patch.GetProperty("result_size").GetInt32();
        ResultSha256 = Text(patch, "result_sha256");
        _knownBases = patch.GetProperty("known_bases").EnumerateArray().Select(hash => hash.GetString() ?? string.Empty).ToHashSet(StringComparer.OrdinalIgnoreCase);
        _places = [.. patch.GetProperty("places").EnumerateArray().Select(place => new Place(place[0].GetInt32(), place[1].GetBytesFromBase64(), [.. place[2].EnumerateArray().Select(crc => crc.GetUInt32())]))];
        _append = Unpack(patch.GetProperty("append").GetBytesFromBase64());
        if (_keep < 0 || _places.Any(place => place.Offset < 0 || place.Offset + place.Ours.Length > _keep) || _keep + _append.Length != _resultSize)
        {
            throw new FormatException("its places do not fit its size");
        }
    }

    /// <summary>The SHA-256 of what comes out of the game's file as it was published.</summary>
    public string ResultSha256 { get; }

    /// <summary>Reads a patch; throws <see cref="InvalidDataException"/> when the launcher's own copy of it is damaged.</summary>
    public static GamePatch Read(string file)
    {
        try
        {
            using var document = JsonDocument.Parse(File.ReadAllText(file));
            return new GamePatch(document.RootElement);
        }
        catch (Exception error) when (error is JsonException or FormatException or InvalidOperationException or KeyNotFoundException or IndexOutOfRangeException)
        {
            throw new InvalidDataException($"The launcher's {Path.GetFileName(file)} is damaged ({error.Message}); reinstall or update the launcher.", error);
        }
    }

    /// <summary>What comes of the player's file; one that is the result already comes back as it is. Throws <see cref="InvalidDataException"/>, naming the place, for any other.</summary>
    public byte[] Apply(byte[] data)
    {
        ArgumentNullException.ThrowIfNull(data);
        var hash = HashCache.Sha256(data);
        if (hash.Equals(ResultSha256, StringComparison.OrdinalIgnoreCase))
        {
            return data;
        }

        if (data.Length < _keep)
        {
            throw NotTheGames("it is too short");
        }

        var made = new byte[_resultSize];
        data.AsSpan(0, _keep).CopyTo(made);
        foreach (var place in _places)
        {
            if (place.Accepted.Count > 0 && !place.Accepted.Contains(Crc32.HashToUInt32(data.AsSpan(place.Offset, place.Ours.Length))))
            {
                throw NotTheGames($"it differs at 0x{place.Offset:X}");
            }

            place.Ours.CopyTo(made, place.Offset);
        }

        _append.CopyTo(made, _keep);
        return _knownBases.Contains(hash) && !HashCache.Sha256(made).Equals(ResultSha256, StringComparison.OrdinalIgnoreCase)
            ? throw new InvalidDataException($"The launcher's changes to {_target} are damaged; reinstall or update the launcher.")
            : made;
    }

    private InvalidDataException NotTheGames(string why) =>
        new($"{_base} in the game folder is not the one of Tales of Valor 2.602 ({why}), so Hedgefire cannot use it. Put the game's own {_base} back, or install the game and its patch 2.602 again, then try again.");

    private static string Text(JsonElement patch, string name) => patch.GetProperty(name).GetString() ?? throw new FormatException($"it has no {name}");

    private static byte[] Unpack(byte[] packed)
    {
        using var source = new ZLibStream(new MemoryStream(packed), CompressionMode.Decompress);
        using var data = new MemoryStream();
        source.CopyTo(data);
        return data.ToArray();
    }

    /// <param name="Offset">Where in the file.</param>
    /// <param name="Ours">The bytes that come there.</param>
    /// <param name="Accepted">CRC-32 of what may stand there; none where the file's own is of no account (the header's checksum, the signature's entry).</param>
    private sealed record Place(int Offset, byte[] Ours, IReadOnlyList<uint> Accepted);
}
