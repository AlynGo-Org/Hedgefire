using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Hedgefire.Launcher.Core.Artwork;

/// <summary>
/// Builds an English UCS file from the player's installation and the payload's title replacements. A game
/// installed in another language has no English file; its titles stay as they are.
/// </summary>
internal static class TitleLocalization
{
    private const string LocaleFile = "RelicCoH.English.ucs";
    private static readonly Regex UcsRow = new(@"^([0-9]+)\t[^\r\n]*", RegexOptions.Multiline | RegexOptions.CultureInvariant);

    public static void Install(string modRoot)
    {
        var spec = Path.Combine(modRoot, "Branding", "title-strings.json");
        var gameRoot = Path.GetDirectoryName(Path.GetFullPath(modRoot))!;
        var stock = Path.Combine(gameRoot, "CoH", "Engine", "Locale", "English", LocaleFile);
        if (!File.Exists(spec) || !File.Exists(stock))
        {
            return;
        }

        var replacements = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(spec));
        if (replacements is null || replacements.Count == 0 || replacements.Any(pair =>
                pair.Key.Length == 0 || !pair.Key.All(char.IsAsciiDigit) || string.IsNullOrEmpty(pair.Value)
                || pair.Value.IndexOfAny(['\r', '\n', '\t']) >= 0))
        {
            throw new InvalidDataException("Invalid English title replacements.");
        }

        var original = File.ReadAllBytes(stock);
        var bom = Encoding.Unicode.GetPreamble();
        if (!original.AsSpan().StartsWith(bom))
        {
            throw new InvalidDataException("The original English UCS file must use UTF-16LE with a BOM.");
        }

        var text = Encoding.Unicode.GetString(original, bom.Length, original.Length - bom.Length);
        var localized = UcsRow.Replace(text, row =>
        {
            var id = row.Groups[1].Value;
            return replacements.Remove(id, out var value) ? $"{id}\t{value}" : row.Value;
        });
        if (replacements.Count > 0)
        {
            throw new InvalidDataException($"Original English UCS file lacks title IDs: {string.Join(", ", replacements.Keys)}");
        }

        var folder = Path.Combine(modRoot, "Locale", "EnglishBase");
        var target = Path.Combine(folder, LocaleFile);
        var data = bom.Concat(Encoding.Unicode.GetBytes(localized)).ToArray();
        if (File.Exists(target) && File.ReadAllBytes(target).AsSpan().SequenceEqual(data))
        {
            return;
        }

        Directory.CreateDirectory(folder);
        var temporary = target + $".{Guid.NewGuid():N}.tmp";
        try
        {
            File.WriteAllBytes(temporary, data);
            File.Move(temporary, target, overwrite: true);
        }
        finally
        {
            File.Delete(temporary);
        }
    }
}
