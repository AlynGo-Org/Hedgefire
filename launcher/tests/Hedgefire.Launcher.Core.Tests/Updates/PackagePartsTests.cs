using System.Buffers.Binary;
using System.IO.Compression;
using System.Net;
using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text.Json;
using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Tests.Updates;

public sealed class PackagePartsTests
{
    private static readonly Uri Package = new("https://example.invalid/latest/full.nupkg");

    [Theory]
    [InlineData("ok")]
    [InlineData("bad-body")]
    [InlineData("wrong-range")]
    [InlineData("no-range")]
    [InlineData("wrong-index")]
    [InlineData("cancel")]
    [InlineData("no-match")]
    public async Task ReuseSurvivesRenamesAndOnlyCompletePackagesAreKept(string scenario)
    {
        using var temp = new TempDir();
        using var stop = CancellationTokenSource.CreateLinkedTokenSource(TestContext.Current.CancellationToken);
        string old = Path.Combine(temp.Path, "previous.nupkg"), result = Path.Combine(temp.Path, "next.nupkg");
        byte[] art = new byte[170_000];
        new Random(123).NextBytes(art);
        byte[] source = Zip(("art", scenario == "no-match" ? "missing"u8.ToArray() : art), ("removed", "old"u8.ToArray()));
        await File.WriteAllBytesAsync(old, source, stop.Token);
        byte[] target = Zip(("changed", "new data"u8.ToArray()), ("renamed", art));
        using var server = new PackageHandler(target, scenario, stop);
        using var client = new HttpClient(server);
        var progress = new List<int>();
        Task Rebuild() => PackageParts.RebuildAsync(client, Package, target.Length, Convert.ToHexString(SHA256.HashData(target)),
            old, result, progress.Add, stop.Token);
        if (scenario == "ok")
        {
            await Rebuild();
            Assert.Equal(target, await File.ReadAllBytesAsync(result, stop.Token));
            Assert.Equal(100, progress[^1]);
            Assert.Equal(1, server.RangeCount);
            Assert.Equal(8, server.Transferred);
        }
        else
        {
            if (scenario == "cancel")
            {
                await Assert.ThrowsAnyAsync<OperationCanceledException>(Rebuild);
            }
            else
            {
                await Assert.ThrowsAsync<InvalidDataException>(Rebuild);
            }
            Assert.False(File.Exists(result));
            Assert.DoesNotContain(100, progress);
            Assert.Equal(scenario is "wrong-index" or "no-match" ? 0 : 1, server.RangeCount);
        }
        Assert.Equal(source, await File.ReadAllBytesAsync(old, TestContext.Current.CancellationToken));
    }

    private static byte[] Zip(params (string Name, byte[] Body)[] entries)
    {
        using var buffer = new MemoryStream();
        using (var zip = new ZipArchive(buffer, ZipArchiveMode.Create, leaveOpen: true))
        {
            foreach (var (name, body) in entries)
            {
                using var output = zip.CreateEntry(name, CompressionLevel.NoCompression).Open();
                output.Write(body);
            }
        }
        return buffer.ToArray();
    }

    private sealed class PackageHandler(byte[] target, string scenario, CancellationTokenSource stop) : HttpMessageHandler
    {
        public int RangeCount { get; private set; }
        public long Transferred { get; private set; }

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            if (request.RequestUri!.AbsolutePath.EndsWith(".parts.json", StringComparison.Ordinal))
            {
                var entries = new List<object>();
                int offset = 0;
                while (BinaryPrimitives.ReadUInt32LittleEndian(target.AsSpan(offset)) == 0x04034b50)
                {
                    int count = 30 + BinaryPrimitives.ReadUInt16LittleEndian(target.AsSpan(offset + 26))
                        + BinaryPrimitives.ReadUInt16LittleEndian(target.AsSpan(offset + 28));
                    int size = BinaryPrimitives.ReadInt32LittleEndian(target.AsSpan(offset + 18));
                    byte[] header = target[offset..(offset + count)];
                    offset += count;
                    entries.Add(new { Header = header, Size = size, Sha256 = Convert.ToHexString(SHA256.HashData(target.AsSpan(offset, size))) });
                    offset += size;
                }
                string hash = scenario == "wrong-index" ? "wrong" : Convert.ToHexString(SHA256.HashData(target));
                var index = new { Format = 1, Entries = entries, Tail = target[offset..], Sha256 = hash };
                return Task.FromResult(new HttpResponseMessage { Content = new ByteArrayContent(JsonSerializer.SerializeToUtf8Bytes(index)) });
            }
            Assert.Equal(Package, request.RequestUri);
            var range = Assert.Single(request.Headers.Range!.Ranges);
            int first = (int)range.From!.Value, last = (int)range.To!.Value;
            RangeCount++;
            if (scenario == "cancel")
            {
                stop.Cancel();
                cancellationToken.ThrowIfCancellationRequested();
            }
            byte[] data = target[first..(last + 1)];
            if (scenario == "bad-body") data[0] ^= 1;
            Transferred += data.Length;
            var response = new HttpResponseMessage(scenario == "no-range" ? HttpStatusCode.OK : HttpStatusCode.PartialContent)
            {
                Content = new ByteArrayContent(data),
            };
            response.Content.Headers.ContentRange = new ContentRangeHeaderValue(first, last, target.Length + (scenario == "wrong-range" ? 1 : 0));
            return Task.FromResult(response);
        }
    }
}
