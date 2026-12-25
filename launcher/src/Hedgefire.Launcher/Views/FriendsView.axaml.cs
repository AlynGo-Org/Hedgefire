using Avalonia;
using Avalonia.Controls;

namespace Hedgefire.Launcher.Views;

/// <summary>The Friends panel over the window: who plays, whose tunnel is open, and the button that opens the rest.</summary>
public partial class FriendsView : UserControl
{
    public FriendsView() => InitializeComponent();

    /// <summary>Opening the panel moves keyboard focus into it, as in <see cref="SettingsView"/>.</summary>
    protected override void OnPropertyChanged(AvaloniaPropertyChangedEventArgs change)
    {
        base.OnPropertyChanged(change);
        if (change.Property == IsVisibleProperty && change.GetNewValue<bool>())
        {
            CloseFriendsButton.Focus();
        }
    }
}
