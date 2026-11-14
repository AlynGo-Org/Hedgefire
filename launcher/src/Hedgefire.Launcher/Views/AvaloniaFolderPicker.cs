using Avalonia.Controls;
using Avalonia.Platform.Storage;
using Hedgefire.Launcher.ViewModels;

namespace Hedgefire.Launcher.Views;

/// <summary>The system folder dialog of the launcher window.</summary>
internal sealed class AvaloniaFolderPicker(TopLevel topLevel) : IFolderPicker
{
    public async Task<string?> PickFolderAsync(string title)
    {
        var folders = await topLevel.StorageProvider
            .OpenFolderPickerAsync(new FolderPickerOpenOptions { Title = title, AllowMultiple = false })
            .ConfigureAwait(true);
        return folders.Count > 0 ? folders[0].TryGetLocalPath() : null;
    }
}
