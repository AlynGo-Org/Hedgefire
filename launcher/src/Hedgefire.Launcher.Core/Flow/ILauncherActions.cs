namespace Hedgefire.Launcher.Core.Flow;

/// <summary>What the window's buttons ask the launcher to do. Each action publishes its progress as new states.</summary>
public interface ILauncherActions
{
    /// <summary>Sync the mod files, rotate the artwork, start the game and close the launcher.</summary>
    Task PlayAsync();

    /// <summary>Start the published release that the development PC keeps in a game folder of its own.</summary>
    Task PlayReleaseAsync();

    /// <summary>Download and install the offered release, then restart the launcher.</summary>
    Task UpdateAsync();

    /// <summary>Leave the release that is being downloaded for this time; it is offered from then on.</summary>
    void SkipUpdate();

    /// <summary>Ask for a newer release and take it.</summary>
    Task CheckUpdatesAsync();

    /// <summary>Validate and remember a game folder the player picked.</summary>
    Task ChangeGameFolderAsync(string folder);

    void OpenGameFolder();

    void OpenLogs();

    /// <summary>The folder with the licences of what the launcher is built with.</summary>
    void OpenLicences();
}
