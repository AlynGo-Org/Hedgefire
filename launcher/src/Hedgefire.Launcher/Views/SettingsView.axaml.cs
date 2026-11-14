using Avalonia;
using Avalonia.Controls;

namespace Hedgefire.Launcher.Views;

/// <summary>The settings panel over the window: game folder, updates and about.</summary>
public partial class SettingsView : UserControl
{
    public SettingsView() => InitializeComponent();

    /// <summary>Opening the panel moves keyboard focus into it, so Tab, Enter and Escape act on the panel.</summary>
    protected override void OnPropertyChanged(AvaloniaPropertyChangedEventArgs change)
    {
        base.OnPropertyChanged(change);
        if (change.Property == IsVisibleProperty && change.GetNewValue<bool>())
        {
            CloseSettingsButton.Focus();
        }
    }
}
