namespace Hedgefire.Launcher.Core.Headless;

public enum HeadlessCommand
{
    Sync,
    Check,
    Update,

    /// <summary>What every source of the game's folder says on this PC (<see cref="Game.GameLocator.Sources"/>).</summary>
    Find,
}

/// <summary>
/// Hedgefire.exe --headless (sync|check|update) --game-root DIR --result FILE [--take-over], or --headless find --result FILE: the
/// launcher's work without a window, for the release end-to-end test and the elevated sync retry.
/// Writes a JSON report to FILE; exit code 0 on success, 2 when something needs a person, 1 on an
/// error. --take-over: the player already agreed to replace a mod folder the launcher did not install.
/// --grant ACCOUNT: with administrator rights, let this account write in the game folder from now on.
/// </summary>
public sealed record HeadlessArgs(HeadlessCommand Command, string GameRoot, string ResultFile, bool TakeOver = false, string? Grant = null)
{
    private static readonly Dictionary<string, HeadlessCommand> Commands = new(StringComparer.OrdinalIgnoreCase)
    {
        ["sync"] = HeadlessCommand.Sync,
        ["check"] = HeadlessCommand.Check,
        ["update"] = HeadlessCommand.Update,
        ["find"] = HeadlessCommand.Find,
    };

    /// <summary>Null when the arguments do not ask for headless mode (a normal start or a Velopack hook).</summary>
    public static HeadlessArgs? Parse(IReadOnlyList<string> args)
    {
        ArgumentNullException.ThrowIfNull(args);
        var index = IndexOf(args, "--headless");
        if (index < 0)
        {
            return null;
        }

        var name = index + 1 < args.Count ? args[index + 1] : string.Empty;
        if (!Commands.TryGetValue(name, out var command))
        {
            throw new ArgumentException($"Unknown headless command '{name}'; use sync, check, update or find.", nameof(args));
        }

        var root = command == HeadlessCommand.Find ? string.Empty : Value(args, "--game-root");
        return new HeadlessArgs(command, root, Value(args, "--result"), IndexOf(args, "--take-over") >= 0, IndexOf(args, "--grant") >= 0 ? Value(args, "--grant") : null);
    }

    private static int IndexOf(IReadOnlyList<string> args, string name)
    {
        for (var i = 0; i < args.Count; i++)
        {
            if (string.Equals(args[i], name, StringComparison.OrdinalIgnoreCase))
            {
                return i;
            }
        }

        return -1;
    }

    private static string Value(IReadOnlyList<string> args, string name)
    {
        var index = IndexOf(args, name);
        return index >= 0 && index + 1 < args.Count && !args[index + 1].StartsWith("--", StringComparison.Ordinal)
            ? args[index + 1]
            : throw new ArgumentException($"Headless mode needs {name}.", nameof(args));
    }
}
