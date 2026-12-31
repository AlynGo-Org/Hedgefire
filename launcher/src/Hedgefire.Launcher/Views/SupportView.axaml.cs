using Avalonia;
using Avalonia.Controls;

namespace Hedgefire.Launcher.Views;

public partial class SupportView : UserControl
{
    public SupportView() => InitializeComponent();

    protected override void OnPropertyChanged(AvaloniaPropertyChangedEventArgs change)
    {
        base.OnPropertyChanged(change);
        if (change.Property == IsVisibleProperty && change.GetNewValue<bool>())
        {
            CloseSupportButton.Focus();
        }
    }
}
