namespace Hedgefire.Launcher.Core.Flow;

/// <summary>The bullet points of a release's notes (Markdown), as the What's new card shows them.</summary>
public static class ReleaseNotes
{
    public const int MaxLines = 8;

    public static IReadOnlyList<string> Read(string? file) => file is not null && File.Exists(file) ? Parse(File.ReadAllText(file)) : [];

    /// <summary>Lines starting with "- " or "* ", without emphasis or code marks; headings and prose are left out.</summary>
    public static IReadOnlyList<string> Parse(string? markdown)
    {
        var lines = new List<string>();
        if (string.IsNullOrWhiteSpace(markdown))
        {
            return lines;
        }

        foreach (var raw in markdown.Split('\n'))
        {
            var line = raw.Trim();
            if (!line.StartsWith("- ", StringComparison.Ordinal) && !line.StartsWith("* ", StringComparison.Ordinal))
            {
                continue;
            }

            var text = line[2..].Replace("**", string.Empty, StringComparison.Ordinal).Replace("`", string.Empty, StringComparison.Ordinal).Trim();
            if (text.Length > 0)
            {
                lines.Add(text);
            }

            if (lines.Count == MaxLines)
            {
                break;
            }
        }

        return lines;
    }
}
