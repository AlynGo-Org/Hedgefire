namespace Hedgefire.Launcher.Core.Flow;

/// <summary>One group of names: what they did, and the lines that name them.</summary>
public sealed record CreditsSection(string Heading, IReadOnlyList<string> Lines);

/// <summary>
/// Everyone whose work is in Hedgefire, as Credits.txt of the mod folder names them; the launcher holds a
/// copy of the same file. Empty lines stand between the groups, and the first line of each is its heading.
/// </summary>
public static class Credits
{
    public static IReadOnlyList<CreditsSection> Parse(string text)
    {
        ArgumentNullException.ThrowIfNull(text);
        var sections = new List<CreditsSection>();
        var group = new List<string>();
        foreach (var line in text.Split('\n').Select(line => line.Trim()).Append(string.Empty))
        {
            if (line.Length > 0)
            {
                group.Add(line);
            }
            else if (group.Count > 0)
            {
                sections.Add(new CreditsSection(group[0], group[1..]));
                group.Clear();
            }
        }

        return sections;
    }
}
