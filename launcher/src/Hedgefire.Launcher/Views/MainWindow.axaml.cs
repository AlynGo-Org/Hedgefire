using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media.Imaging;
using Avalonia.Platform;
using Hedgefire.Launcher.Core.Artwork;
using Serilog;

namespace Hedgefire.Launcher.Views;

/// <summary>The borderless launcher window; its own title bar moves, minimises and closes it.</summary>
public partial class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent();
        TitleBar.PointerPressed += OnTitleBarPressed;
    }

    /// <summary>
    /// Puts one of the pictures of <see cref="WindowArtwork"/> behind the window. One that cannot be read leaves the window on its
    /// plain dark ground, where every text is as easy to read.
    /// </summary>
    public void ShowArtwork(string name)
    {
        try
        {
            using var file = AssetLoader.Open(new Uri($"avares://{typeof(MainWindow).Assembly.GetName().Name}/Assets/background-{name}.jpg"));
            Artwork.Source = new Bitmap(file);
        }
        catch (Exception error) when (error is IOException or UriFormatException or ArgumentException or InvalidOperationException or NotSupportedException)
        {
            Log.Warning(error, "The window's picture {Name} could not be shown", name);
            Artwork.Source = null;
        }
    }

    private void OnTitleBarPressed(object? sender, PointerPressedEventArgs e)
    {
        if (e.GetCurrentPoint(this).Properties.IsLeftButtonPressed)
        {
            BeginMoveDrag(e);
        }
    }

    private void OnMinimize(object? sender, RoutedEventArgs e) => WindowState = WindowState.Minimized;

    private void OnClose(object? sender, RoutedEventArgs e) => Close();
}
