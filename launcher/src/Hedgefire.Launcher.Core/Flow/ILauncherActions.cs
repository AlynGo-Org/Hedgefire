namespace Hedgefire.Launcher.Core.Flow;

/// <summary>What the window's buttons ask the launcher to do. Each action publishes its progress as new states.</summary>
public interface ILauncherActions
{
    /// <summary>Sync the mod files, rotate the artwork, start the game and close the launcher.</summary>
    Task PlayAsync();

    /// <summary>Download and install the offered release, then restart the launcher.</summary>
    Task UpdateAsync();

    Task CheckUpdatesAsync();

    /// <summary>Validate and remember a game folder the player picked.</summary>
    Task ChangeGameFolderAsync(string folder);

    void OpenGameFolder();

    void OpenLogs();

    /// <summary>The folder with the licences of what the launcher is built with.</summary>
    void OpenLicences();
}
