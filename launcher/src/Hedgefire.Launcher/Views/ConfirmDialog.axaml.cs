using Avalonia.Controls;
using Avalonia.Interactivity;

namespace Hedgefire.Launcher.Views;

/// <param name="Heading">The question, in capitals.</param>
/// <param name="Message">What happens when the player confirms.</param>
/// <param name="ConfirmLabel">The confirming button's words (never a bare "OK").</param>
public sealed record ConfirmQuestion(string Heading, string Message, string ConfirmLabel);

/// <summary>A yes-or-no question in the launcher's style; Escape or Cancel answers no.</summary>
public partial class ConfirmDialog : Window
{
    public ConfirmDialog() => InitializeComponent();

    public ConfirmDialog(ConfirmQuestion question)
        : this() => DataContext = question;

    private void OnConfirm(object? sender, RoutedEventArgs e) => Close(true);

    private void OnCancel(object? sender, RoutedEventArgs e) => Close(false);
}
