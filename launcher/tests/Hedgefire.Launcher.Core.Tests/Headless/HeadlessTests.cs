using System.Text.Json;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Payload;
using Hedgefire.Launcher.Core.Tests.Payload;
using Hedgefire.Launcher.Core.Updates;

namespace Hedgefire.Launcher.Core.Tests.Headless;

public sealed class HeadlessTests : IDisposable
{
    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    [Theory]
    [InlineData("sync", HeadlessCommand.Sync)]
    [InlineData("check", HeadlessCommand.Check)]
    [InlineData("update", HeadlessCommand.Update)]
    public void HeadlessArgs_ParsesEachCommand(string command, HeadlessCommand expected)
    {
        var parsed = HeadlessArgs.Parse(["--headless", command, "--game-root", @"D:\Game Folder", "--result", @"D:\out\result.json"]);

        Assert.NotNull(parsed);
        Assert.Equal(expected, parsed.Command);
        Assert.Equal(@"D:\Game Folder", parsed.GameRoot);
        Assert.Equal(@"D:\out\result.json", parsed.ResultFile);
    }

    [Fact]
    public void HeadlessArgs_WithoutHeadless_IsNull()
    {
        Assert.Null(HeadlessArgs.Parse([]));
        Assert.Null(HeadlessArgs.Parse(["--some-velopack-hook"]));
    }

    [Theory]
    [InlineData("--headless", "repair", "--game-root", "D:\\g", "--result", "D:\\r.json")]
    [InlineData("--headless", "sync", "--result", "D:\\r.json")]
    [InlineData("--headless", "sync", "--game-root", "D:\\g")]
    public void HeadlessArgs_RejectsUnknownCommand(params string[] args)
    {
        Assert.Throws<ArgumentException>(() => HeadlessArgs.Parse(args));
    }

    [Fact]
    public void HeadlessArgs_TakeOverFlag_IsParsed()
    {
        var parsed = HeadlessArgs.Parse(["--headless", "sync", "--game-root", @"D:\g", "--result", @"D:\r.json", "--take-over"]);

        Assert.NotNull(parsed);
        Assert.True(parsed.TakeOver);
        Assert.Null(parsed.Grant);
        Assert.Equal("S-1-5-21-1", HeadlessArgs.Parse(["--headless", "sync", "--game-root", @"D:\g", "--result", @"D:\r.json", "--grant", "S-1-5-21-1"])!.Grant);
        Assert.False(HeadlessArgs.Parse(["--headless", "sync", "--game-root", @"D:\g", "--result", @"D:\r.json"])!.TakeOver);
    }

    [Fact]
    public async Task Headless_Find_TellsWhatEverySourceSays()
    {
        var parsed = HeadlessArgs.Parse(["--headless", "find", "--result", Path.Combine(_temp.Path, "result.json")]);

        Assert.NotNull(parsed);
        using var stop = new CancellationTokenSource();
        await stop.CancelAsync(); // the walk through this PC's drives is not for a test
        var outcome = await new HeadlessRunner(_temp.Path, Path.Combine(_temp.Path, "cache.json"), NoUpdatesExpected).RunAsync(parsed, stop.Token);

        Assert.Equal(0, outcome.ExitCode);
        using var report = JsonDocument.Parse(File.ReadAllText(parsed.ResultFile));
        var sources = report.RootElement.GetProperty("sources").EnumerateObject().ToList();
        Assert.Equal("game bar", sources[0].Name);
        Assert.Equal("drives", sources[^1].Name);
        Assert.Equal(JsonValueKind.Array, sources[0].Value.GetProperty("folders").ValueKind);
    }

    [Fact]
    public void TheElevatedSyncIsToldEverythingAndUnderstandsIt()
    {
        var line = ElevatedHeadlessSync.BuildArguments(@"C:\Program Files (x86)\THQ\Company of Heroes\", @"C:\Temp\one two.json", takeOver: true, "S-1-5-21-1");

        Assert.Equal(@"--headless sync --game-root ""C:\Program Files (x86)\THQ\Company of Heroes\\"" --result ""C:\Temp\one two.json"" --take-over --grant S-1-5-21-1", line);
        Assert.DoesNotContain("--grant", ElevatedHeadlessSync.BuildArguments(@"C:\g", @"C:\r.json", takeOver: false, null), StringComparison.Ordinal);
    }

    [Fact]
    public async Task Headless_Sync_InstallsPayloadIntoTheGameFolder()
    {
        using var fixture = new PayloadFixture();
        fixture.Add("Hedgefire.module", "[global]").Add("Hedgefire/Data/a.rgd", "a");
        fixture.WriteManifest();
        var game = FakeGame.Create(_temp.Path);
        var result = Path.Combine(_temp.Path, "result.json");
        var runner = new HeadlessRunner(fixture.PayloadRoot, Path.Combine(_temp.Path, "cache.json"), NoUpdatesExpected);

        var outcome = await runner.RunAsync(new HeadlessArgs(HeadlessCommand.Sync, game, result), TestContext.Current.CancellationToken);

        Assert.Equal(0, outcome.ExitCode);
        Assert.Equal("a", File.ReadAllText(Path.Combine(game, "Hedgefire", "Data", "a.rgd")));
        Assert.True(OwnershipMarker.IsOwned(Path.Combine(game, "Hedgefire")));
        using var report = JsonDocument.Parse(File.ReadAllText(result));
        Assert.Equal("ok", report.RootElement.GetProperty("status").GetString());
        Assert.Equal(2, report.RootElement.GetProperty("copied").GetInt32());
    }

    [Fact]
    public async Task Headless_Sync_RefusesTheDevelopmentPc()
    {
        using var fixture = new PayloadFixture();
        fixture.Add("Hedgefire/Data/a.rgd", "a");
        fixture.WriteManifest();
        var game = FakeGame.Create(_temp.Path);
        Directory.CreateDirectory(Path.Combine(game, "Hedgefire", "Source", ".git"));
        var runner = new HeadlessRunner(fixture.PayloadRoot, Path.Combine(_temp.Path, "cache.json"), NoUpdatesExpected);

        var outcome = await runner.RunAsync(new HeadlessArgs(HeadlessCommand.Sync, game, Path.Combine(_temp.Path, "result.json")), TestContext.Current.CancellationToken);

        Assert.Equal(2, outcome.ExitCode);
        Assert.Equal(["Source"], Directory.EnumerateFileSystemEntries(Path.Combine(game, "Hedgefire")).Select(Path.GetFileName));
    }

    [Fact]
    public async Task Headless_Sync_ReplacesAnUnownedModFolderOnlyWithTakeOver()
    {
        using var fixture = new PayloadFixture();
        fixture.Add("Hedgefire/Data/a.rgd", "a");
        fixture.WriteManifest();
        var game = FakeGame.Create(_temp.Path);
        var handCopied = Path.Combine(game, "Hedgefire", "Data", "hand-copied.rgd");
        Directory.CreateDirectory(Path.GetDirectoryName(handCopied)!);
        File.WriteAllText(handCopied, "copied by hand");
        var runner = new HeadlessRunner(fixture.PayloadRoot, Path.Combine(_temp.Path, "cache.json"), NoUpdatesExpected);
        var result = Path.Combine(_temp.Path, "result.json");

        var refused = await runner.RunAsync(new HeadlessArgs(HeadlessCommand.Sync, game, result), TestContext.Current.CancellationToken);
        var taken = await runner.RunAsync(new HeadlessArgs(HeadlessCommand.Sync, game, result, TakeOver: true), TestContext.Current.CancellationToken);

        Assert.Equal(2, refused.ExitCode);
        Assert.Equal(0, taken.ExitCode);
        Assert.False(File.Exists(handCopied));
        Assert.True(OwnershipMarker.IsOwned(Path.Combine(game, "Hedgefire")));
    }

    [Fact]
    public async Task Headless_Check_WithBrokenConfig_ReportsTheErrorInTheResultFile()
    {
        var result = Path.Combine(_temp.Path, "result.json");
        var runner = new HeadlessRunner(_temp.Path, Path.Combine(_temp.Path, "cache.json"),
            () => throw new FileNotFoundException("The launcher's launcher-config.json is missing; reinstall the launcher."));

        var outcome = await runner.RunAsync(new HeadlessArgs(HeadlessCommand.Check, _temp.Path, result), TestContext.Current.CancellationToken);

        Assert.Equal(1, outcome.ExitCode);
        Assert.Equal("error", outcome.Status);
        Assert.Contains("launcher-config.json", outcome.Message, StringComparison.Ordinal);
        var text = File.ReadAllText(result);
        Assert.Contains("The launcher's launcher-config.json", text, StringComparison.Ordinal);  // readable, not '
        using var report = JsonDocument.Parse(text);
        Assert.Equal("error", report.RootElement.GetProperty("status").GetString());
    }

    /// <summary>A sync never needs the update service; asking for one is a test failure.</summary>
    private static IUpdateService NoUpdatesExpected() => throw new InvalidOperationException("A sync must not create the update service.");
}
