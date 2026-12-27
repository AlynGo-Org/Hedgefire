using Avalonia;
using Avalonia.Controls;
using Avalonia.Platform;
using Hedgefire.Launcher.Core.Flow;

namespace Hedgefire.Launcher.Views;

/// <summary>The Credits panel over the window: the names of everyone whose work is in the mod.</summary>
public partial class CreditsView : UserControl
{
    private static readonly Uri File = new("avares://Hedgefire/Assets/credits.txt");

    public CreditsView() => InitializeComponent();

    /// <summary>The names are read when the panel first opens; keyboard focus moves into it, as in <see cref="SettingsView"/>.</summary>
    protected override void OnPropertyChanged(AvaloniaPropertyChangedEventArgs change)
    {
        base.OnPropertyChanged(change);
        if (change.Property == IsVisibleProperty && change.GetNewValue<bool>())
        {
            if (CreditsSections.ItemsSource is null)
            {
                using var reader = new StreamReader(AssetLoader.Open(File));
                CreditsSections.ItemsSource = Credits.Parse(reader.ReadToEnd());
            }

            CloseCreditsButton.Focus();
        }
    }
}
