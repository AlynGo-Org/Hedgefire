namespace Hedgefire.Launcher.Core.Flow;

public enum UpdateStatus
{
    Checking,
    UpToDate,
    Available,
    Downloading,
    Installing,

    /// <summary>Nobody could be asked whether there is a newer release.</summary>
    Failed,

    DownloadFailed,

    /// <summary>The offered release was installed once before and this is still the old one.</summary>
    NotInstalled,

    /// <summary>The launcher's drive has too little room for the offered release.</summary>
    NoRoom,
}

public enum GameStatus
{
    Locating,
    Ready,
    NotFound,
    WrongVersion,
    DeveloperInstall,
    Syncing,
    Running,
    Error,
}

/// <summary>
/// Everything the launcher window shows, as one immutable snapshot: the flow publishes a new one
/// for every change and the window derives all of its text from it. Text is not stored here, so
/// that every user-facing string stays in the window's resources.
/// </summary>
public sealed record LauncherState
{
    public UpdateStatus Update { get; init; } = UpdateStatus.Checking;

    public GameStatus Game { get; init; } = GameStatus.Locating;

    /// <summary>The installed launcher release; null when it runs without being installed.</summary>
    public string? InstalledVersion { get; init; }

    /// <summary>The release an available update would install.</summary>
    public string? OfferedVersion { get; init; }

    /// <summary>For <see cref="UpdateStatus.NoRoom"/>: the bytes the offered release needs, and the drive they are needed on.</summary>
    public long UpdateNeeds { get; init; }

    public string? UpdateDrive { get; init; }

    /// <summary>Download or sync progress from 0 to 1; null when nothing is in progress.</summary>
    public double? Progress { get; init; }

    public string? GameRoot { get; init; }

    /// <summary>RelicCOH.exe's version when it is not the one Hedgefire needs.</summary>
    public string? FoundGameVersion { get; init; }

    /// <summary>Developer install: the payload version the deployed files were compared with.</summary>
    public string? PayloadVersion { get; init; }

    /// <summary>Developer install: how many deployed files differ from the payload (0 = they match).</summary>
    public int? DevDifferences { get; init; }

    /// <summary>Developer install: the release that can be played from a game folder of its own; null when there is none.</summary>
    public string? ReleaseCopyVersion { get; init; }

    /// <summary>What went wrong, in plain words, for <see cref="GameStatus.Error"/>.</summary>
    public string? ErrorMessage { get; init; }

    /// <summary>The release whose notes are shown; null hides the notes.</summary>
    public string? NotesVersion { get; init; }

    public IReadOnlyList<string> NotesLines { get; init; } = [];
}
