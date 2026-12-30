using System.Buffers.Binary;
using System.Net;
using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text.Json;

namespace Hedgefire.Launcher.Core.Updates;

/// <summary>Reassemble the exact published ZIP. No file names from the index are used on disk.</summary>
internal static class PackageParts
{
    private const int MaxIndexBytes = 2 * 1024 * 1024;
    private const int BufferSize = 128 * 1024;
    private sealed record Entry(byte[] Header, int Size, string Sha256);
    private sealed record Index(int Format, string Sha256, Entry[] Entries, byte[] Tail);

    internal static async Task RebuildAsync(HttpClient client, Uri package, long size, string sha256,
        string cached, string destination, Action<int> progress, CancellationToken token)
    {
        token.ThrowIfCancellationRequested();
        await using var old = new FileStream(cached, FileMode.Open, FileAccess.Read, FileShare.Read, BufferSize, FileOptions.Asynchronous);
        var index = await ReadIndexAsync(client, package, size, sha256, token).ConfigureAwait(false);
        var offsets = await FindEntriesAsync(old, index, token).ConfigureAwait(false);
        if (offsets.Count == 0)
        {
            throw new InvalidDataException("This cached package shares no compressed files with the update.");
        }

        var output = new FileStream(destination, FileMode.Create, FileAccess.ReadWrite, FileShare.None, BufferSize, FileOptions.Asynchronous);
        try
        {
            await using (output.ConfigureAwait(false))
            {
                var buffer = new byte[BufferSize];
                foreach (var entry in index.Entries)
                {
                    token.ThrowIfCancellationRequested();
                    await output.WriteAsync(entry.Header, token).ConfigureAwait(false);
                    if (entry.Size > 0)
                    {
                        if (offsets.TryGetValue(entry.Sha256, out var offset))
                        {
                            old.Position = offset;
                            await CopyAsync(old, output, entry.Size, buffer, null, token).ConfigureAwait(false);
                        }
                        else
                        {
                            await FetchAsync(client, package, size, output, entry, buffer, token).ConfigureAwait(false);
                        }
                    }
                    progress((int)(output.Position * 99 / size));
                }
                await output.WriteAsync(index.Tail, token).ConfigureAwait(false);
                output.Position = 0;
                var hash = await SHA256.HashDataAsync(output, token).ConfigureAwait(false);
                if (output.Length != size || !sha256.Equals(Convert.ToHexString(hash), StringComparison.OrdinalIgnoreCase))
                {
                    throw new InvalidDataException("Reconstructed package differs from the release feed.");
                }
            }
        }
        catch
        {
            File.Delete(destination);
            throw;
        }
        progress(100);
    }

    private static async Task<Index> ReadIndexAsync(HttpClient client, Uri package, long size, string sha256, CancellationToken token)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(token);
        deadline.CancelAfter(TimeSpan.FromSeconds(60));
        using var request = new HttpRequestMessage(HttpMethod.Get, new Uri(package.AbsoluteUri + ".parts.json"));
        using var response = await client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, deadline.Token).ConfigureAwait(false);
        response.EnsureSuccessStatusCode();
        await response.Content.LoadIntoBufferAsync(MaxIndexBytes, deadline.Token).ConfigureAwait(false);
        var index = JsonSerializer.Deserialize<Index>(await response.Content.ReadAsByteArrayAsync(token).ConfigureAwait(false));
        if (size is <= 0 or > int.MaxValue || index is not { Format: 1, Entries.Length: > 0, Tail.Length: > 0 }
            || !sha256.Equals(index.Sha256, StringComparison.OrdinalIgnoreCase)
            || index.Entries.Any(e => e is not { Header.Length: >= 30, Size: >= 0, Sha256.Length: 64 })
            || index.Entries.Sum(e => (long)e.Header.Length + e.Size) + index.Tail.Length != size)
        {
            throw new InvalidDataException("The update index does not describe this release.");
        }
        return index;
    }

    // Both Velopack and scripts/update_index.py use consecutive local ZIP headers with 32-bit sizes.
    // Compare the compressed bytes, so renames and timestamps do not force a new art or map download.
    private static async Task<Dictionary<string, long>> FindEntriesAsync(FileStream old, Index index, CancellationToken token)
    {
        var wanted = index.Entries.Select(e => e.Size).ToHashSet();
        var hashes = index.Entries.Select(e => e.Sha256).ToHashSet(StringComparer.OrdinalIgnoreCase);
        var offsets = new Dictionary<string, long>(StringComparer.OrdinalIgnoreCase);
        var header = new byte[30];
        var buffer = new byte[BufferSize];
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        while (old.Position < old.Length)
        {
            token.ThrowIfCancellationRequested();
            await old.ReadExactlyAsync(header, token).ConfigureAwait(false);
            var signature = BinaryPrimitives.ReadUInt32LittleEndian(header);
            if (signature == 0x02014b50) // Central directory
            {
                break;
            }
            if (signature != 0x04034b50 || (header[6] & 9) != 0)
            {
                throw new InvalidDataException("Unsupported cached ZIP layout.");
            }
            int length = BinaryPrimitives.ReadInt32LittleEndian(header.AsSpan(18));
            old.Position += BinaryPrimitives.ReadUInt16LittleEndian(header.AsSpan(26)) + BinaryPrimitives.ReadUInt16LittleEndian(header.AsSpan(28));
            long start = old.Position;
            if (length < 0 || start + length > old.Length)
            {
                throw new InvalidDataException("Invalid compressed size in cached package.");
            }
            if (!wanted.Contains(length) || length == 0)
            {
                old.Position += length;
                continue;
            }
            while (length > 0)
            {
                var block = buffer.AsMemory(0, Math.Min(length, buffer.Length));
                await old.ReadExactlyAsync(block, token).ConfigureAwait(false);
                hash.AppendData(block.Span);
                length -= block.Length;
            }
            string digest = Convert.ToHexString(hash.GetHashAndReset());
            if (hashes.Contains(digest))
            {
                offsets[digest] = start;
            }
        }
        return offsets;
    }

    private static async Task FetchAsync(HttpClient client, Uri package, long total, FileStream output, Entry entry,
        byte[] buffer, CancellationToken token)
    {
        using var request = new HttpRequestMessage(HttpMethod.Get, package);
        long start = output.Position, end = start + entry.Size - 1;
        request.Headers.Range = new RangeHeaderValue(start, end);
        using var response = await client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, token).ConfigureAwait(false);
        var range = response.Content.Headers.ContentRange;
        if (response.StatusCode != HttpStatusCode.PartialContent || range?.Unit != "bytes"
            || range.From != start || range.To != end || range.Length != total
            || (response.Content.Headers.ContentLength is long length && length != entry.Size))
        {
            throw new InvalidDataException("The server did not return the requested package range.");
        }
        await using var body = await response.Content.ReadAsStreamAsync(token).ConfigureAwait(false);
        using var idle = CancellationTokenSource.CreateLinkedTokenSource(token);
        await CopyAsync(body, output, entry.Size, buffer, idle, idle.Token).ConfigureAwait(false);
    }

    private static async Task CopyAsync(Stream source, FileStream destination, int count, byte[] buffer, CancellationTokenSource? idle,
        CancellationToken token)
    {
        while (count > 0)
        {
            idle?.CancelAfter(TimeSpan.FromSeconds(90));
            var block = buffer.AsMemory(0, Math.Min(count, buffer.Length));
            await source.ReadExactlyAsync(block, token).ConfigureAwait(false);
            await destination.WriteAsync(block, token).ConfigureAwait(false);
            count -= block.Length;
        }
    }
}
