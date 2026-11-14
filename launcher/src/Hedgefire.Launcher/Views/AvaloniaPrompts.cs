using System.Globalization;
using Avalonia.Controls;
using Avalonia.Threading;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Resources;

namespace Hedgefire.Launcher.Views;

/// <summary>The flow's questions as dialogs over the launcher window (asked from any thread).</summary>
internal sealed class AvaloniaPrompts(Window owner) : ILauncherPrompts
{
    public Task<bool> ConfirmTakeoverAsync(string modRoot) =>
        AskAsync(new ConfirmQuestion(Strings.TakeoverTitle, Format(Strings.TakeoverMessageFormat, modRoot), Strings.TakeoverConfirm));

    public Task<bool> ConfirmElevatedSyncAsync(string gameRoot) =>
        AskAsync(new ConfirmQuestion(Strings.ElevateTitle, Format(Strings.ElevateMessageFormat, gameRoot), Strings.ElevateConfirm));

    private Task<bool> AskAsync(ConfirmQuestion question) =>
        Dispatcher.UIThread.InvokeAsync(() => new ConfirmDialog(question).ShowDialog<bool>(owner));

    private static string Format(string format, string value) => string.Format(CultureInfo.CurrentCulture, format, value);
}
