using System.IO.Compression;
using System.IO.Hashing;
using System.Text;
using System.Text.Json;

namespace Hedgefire.Launcher.Core.Tests.Payload;

/// <summary>A small patch in the form scripts/game_patch.py writes: one place near the end of a file's header, and something appended.</summary>
internal static class TestPatch
{
    /// <summary>Where the patch changes the file: inside what every Windows program begins with ("This program cannot be run in DOS mode").</summary>
    public const int Offset = 0x50;

    public static byte[] Appended { get; } = Encoding.ASCII.GetBytes("Hedgefire's own section");

    public static byte[] Ours { get; } = "Hedgefire"u8.ToArray();

    /// <summary>What the patch of <see cref="For"/> makes of the file.</summary>
    public static byte[] Result(byte[] stock)
    {
        byte[] made = [.. stock, .. Appended];
        Ours.CopyTo(made, Offset);
        // The uninstaller only restores a game when the installed program is still our build.
        if (TestGame.VersionOffset(stock) is var at && at >= 0)
        {
            BitConverter.TryWriteBytes(made.AsSpan(at, 4), (2u << 16) | 604u);
        }

        return made;
    }

    public static string For(byte[] stock, string target, string @base)
    {
        using var packed = new MemoryStream();
        using (var stream = new ZLibStream(packed, CompressionLevel.Optimal, leaveOpen: true))
        {
            stream.Write(Appended);
        }

        var result = Result(stock);
        object[] Place(int start, int count) =>
            [start, Convert.ToBase64String(result, start, count), new[] { Crc32.HashToUInt32(stock.AsSpan(start, count)) }];
        var places = new List<object[]> { Place(Offset, Ours.Length) };
        if (TestGame.VersionOffset(stock) is var at && at >= 0)
        {
            places.Add(Place(at, 4));
        }

        return JsonSerializer.Serialize(new Dictionary<string, object>
        {
            ["format"] = 1,
            ["target"] = target,
            ["base"] = @base,
            ["keep"] = stock.Length,
            ["result_size"] = result.Length,
            ["result_sha256"] = PayloadFixture.Sha256(result),
            ["known_bases"] = new[] { PayloadFixture.Sha256(stock) },
            ["places"] = places,
            ["append"] = Convert.ToBase64String(packed.ToArray()),
        });
    }
}
