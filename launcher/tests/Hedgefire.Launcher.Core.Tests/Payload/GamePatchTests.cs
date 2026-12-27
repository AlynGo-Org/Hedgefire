using System.Text.Json;
using System.Text.Json.Nodes;
using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

/// <summary>With the files of tests/data/patches, which scripts/game_patch.py is tested with too: both sides mean the same by a patch.</summary>
public sealed class GamePatchTests : IDisposable
{
    private static readonly string Data = Path.Combine(TestKit.Root, "tests", "data", "patches");

    private readonly TempDir _temp = new();

    public void Dispose() => _temp.Dispose();

    private static byte[] Shared(string name) => File.ReadAllBytes(Path.Combine(Data, name));

    private static GamePatch Patch => GamePatch.Read(Path.Combine(Data, "patch.json"));

    private GamePatch Changed(Action<JsonObject> change)
    {
        var patch = JsonNode.Parse(File.ReadAllText(Path.Combine(Data, "patch.json")))!.AsObject();
        change(patch);
        var file = Path.Combine(_temp.Path, "patch.json");
        File.WriteAllText(file, patch.ToJsonString());
        return GamePatch.Read(file);
    }

    [Theory]
    [InlineData("stock.bin")]
    [InlineData("earlier.bin")]
    [InlineData("result.bin")]
    public void TheGamesFileAnEarlierBuildAndOurOwnGiveTheSame(string name) => Assert.Equal(Shared("result.bin"), Patch.Apply(Shared(name)));

    [Fact]
    public void AFileThatDiffersElsewhereIsTakenAndKeepsItsOwnBytes()
    {
        var other = Shared("stock.bin");
        other[1200] ^= 0x55; // code we do not touch
        other[216] ^= 0x55; // the header's checksum

        var made = Patch.Apply(other);

        var expected = Shared("result.bin");
        expected[1200] = other[1200];
        Assert.Equal(expected, made);
    }

    [Fact]
    public void AForeignOrShortFileIsRefusedInWordsForThePlayer()
    {
        var foreign = Assert.Throws<InvalidDataException>(() => Patch.Apply(Shared("foreign.bin")));
        Assert.Contains("Game.exe in the game folder is not the one of Tales of Valor 2.602", foreign.Message, StringComparison.Ordinal);
        Assert.Contains("0x", foreign.Message, StringComparison.Ordinal);

        var tooShort = Assert.Throws<InvalidDataException>(() => Patch.Apply(Shared("stock.bin")[..3000]));
        Assert.Contains("too short", tooShort.Message, StringComparison.Ordinal);
    }

    [Fact]
    public void ADamagedPatchIsTheLaunchersFaultAndSaysSo()
    {
        var unknown = Assert.Throws<InvalidDataException>(() => Changed(patch => patch["format"] = 2));
        Assert.Contains("reinstall or update the launcher", unknown.Message, StringComparison.Ordinal);
        Assert.Throws<InvalidDataException>(() => Changed(patch => patch["result_size"] = 5));
        Assert.Throws<InvalidDataException>(() => Changed(patch => patch.Remove("places")));

        var damaged = Changed(patch => patch["places"]!.AsArray()[^1]!.AsArray()[1] = Convert.ToBase64String([0]));
        Assert.Contains("damaged", Assert.Throws<InvalidDataException>(() => damaged.Apply(Shared("stock.bin"))).Message, StringComparison.Ordinal);
    }

    /// <summary>The patches of the mod itself, on the game installed above the kit.</summary>
    [Theory]
    [InlineData("RelicCOH.json", "RelicCOH.exe")]
    [InlineData("HedgefireMod.json", "WW2Mod.dll")]
    public void TheGamesOwnProgramsBecomeTodaysBuilds(string patch, string program)
    {
        Assert.SkipUnless(TestGame.IsInstalled, "the game is not installed here");
        var read = GamePatch.Read(Path.Combine(TestKit.Root, "mod", "patches", patch));

        var made = read.Apply(File.ReadAllBytes(program == "RelicCOH.exe" ? TestGame.Executable : Path.Combine(TestGame.Root, program)));

        Assert.Equal(read.ResultSha256, PayloadFixture.Sha256(made));
    }
}
