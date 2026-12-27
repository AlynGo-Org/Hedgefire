using System.Security.Cryptography;
using System.Text.Json;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// SHA-256 of installed files keyed by full path, trusted while a file keeps its size and last-write
/// time, so that a repeated check does not hash hundreds of megabytes again. A cache file that cannot
/// be read only means everything is hashed once more.
/// </summary>
public sealed class HashCache
{
    private static readonly JsonSerializerOptions Options = new() { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    private readonly string _file;
    private readonly Dictionary<string, Entry> _entries;

    public HashCache(string file)
    {
        _file = file;
        _entries = Load(file);
    }

    public string? Get(string fullPath, long size, DateTime writeUtc) =>
        _entries.TryGetValue(fullPath, out var entry) && entry.Size == size && entry.WriteUtc == writeUtc ? entry.Sha256 : null;

    public void Put(string fullPath, long size, DateTime writeUtc, string sha256) => _entries[fullPath] = new Entry(size, writeUtc, sha256);

    /// <summary>The file's hash, from the cache when size and write time still match, else computed and cached.</summary>
    public string HashOf(FileInfo file)
    {
        var cached = Get(file.FullName, file.Length, file.LastWriteTimeUtc);
        if (cached is not null)
        {
            return cached;
        }

        var hash = Sha256(file.FullName);
        Put(file.FullName, file.Length, file.LastWriteTimeUtc, hash);
        return hash;
    }

    public void Save()
    {
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(_file))!);
        var temporary = _file + ".tmp";
        File.WriteAllText(temporary, JsonSerializer.Serialize(_entries, Options));
        File.Move(temporary, _file, overwrite: true);
    }

    public static string Sha256(string path)
    {
        using var stream = File.OpenRead(path);
        return Convert.ToHexStringLower(SHA256.HashData(stream));
    }

    public static string Sha256(byte[] data) => Convert.ToHexStringLower(SHA256.HashData(data));

    private static Dictionary<string, Entry> Load(string file)
    {
        var empty = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        if (!File.Exists(file))
        {
            return empty;
        }

        try
        {
            var loaded = JsonSerializer.Deserialize<Dictionary<string, Entry>>(File.ReadAllText(file), Options);
            return loaded is null ? empty : new Dictionary<string, Entry>(loaded, StringComparer.OrdinalIgnoreCase);
        }
        catch (JsonException)
        {
            // A damaged cache is not an error: the files are hashed again and the cache rewritten.
            return empty;
        }
    }

    private sealed record Entry(long Size, DateTime WriteUtc, string Sha256);
}
