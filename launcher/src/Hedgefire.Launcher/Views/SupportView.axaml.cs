using Avalonia;
using Avalonia.Controls;
using Avalonia.Media.Imaging;
using Hedgefire.Launcher.ViewModels;
using QRCoder;

namespace Hedgefire.Launcher.Views;

public partial class SupportView : UserControl
{
    public SupportView() => InitializeComponent();

    protected override void OnPropertyChanged(AvaloniaPropertyChangedEventArgs change)
    {
        base.OnPropertyChanged(change);
        if (change.Property != IsVisibleProperty && change.Property != DataContextProperty)
        {
            return;
        }

        var image = this.FindControl<Image>("SupportQr");
        if (image is null) return;
        var previous = image.Source as Bitmap;
        image.Source = null;
        previous?.Dispose();
        if (!IsVisible || DataContext is not MainViewModel { Support: { } support }) return;

        using var png = new MemoryStream(PngByteQRCodeHelper.GetQRCode(support.Address, QRCodeGenerator.ECCLevel.M, 8));
        image.Source = new Bitmap(png);
        CloseSupportButton.Focus();
    }
}
