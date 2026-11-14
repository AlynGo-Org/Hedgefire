namespace Hedgefire.Launcher.ViewModels;

/// <summary>Asks the player for a folder (the window's system dialog; a fake in tests).</summary>
public interface IFolderPicker
{
    /// <returns>The chosen folder's path, or null when the player cancelled.</returns>
    Task<string?> PickFolderAsync(string title);
}
