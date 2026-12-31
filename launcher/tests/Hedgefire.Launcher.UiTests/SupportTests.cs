using Avalonia.Controls;
using Avalonia.Headless;
using Avalonia.Headless.XUnit;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Resources;
using Hedgefire.Launcher.ViewModels;

namespace Hedgefire.Launcher.UiTests;

public sealed class SupportTests
{
    private static readonly LauncherState Ready = new() { Game = GameStatus.Ready, Update = UpdateStatus.UpToDate, InstalledVersion = "1.1.0" };

    [AvaloniaFact]
    public void NoAddressLeavesTheExistingWindowAlone()
    {
        var screen = Screen.Render("without-support", Ready);
        Assert.False(screen.Find<Button>("SupportButton").IsVisible);
        screen.ViewModel.OpenSupportCommand.Execute(null);
        Assert.False(screen.ViewModel.IsPanelOpen);
        screen.Window.Close();
    }

    [Fact]
    public void InvalidAddressIsNeverOffered()
    {
        foreach (var value in new[] { null, "", "0x1234", "0x" + new string('0', 40),
            "0x" + new string('g', 40), "0x" + new string('1', 39) + " ", "xx" + new string('1', 40) })
        {
            Assert.Null(SupportViewModel.Create(value, _ => throw new InvalidOperationException()));
        }
    }

    [AvaloniaFact]
    public async Task SupportOpensOnlyOnRequestAndCopiesOnlyOnClick()
    {
        string? copied = null;
        var destination = "0x" + string.Concat(Enumerable.Repeat("1234abcd", 5));
        var support = SupportViewModel.Create(destination, value => { copied = value; return Task.CompletedTask; });
        Assert.NotNull(support);
        var screen = Screen.Render("support-ready", Ready, support: support);
        var button = screen.Find<Button>("SupportButton");
        Assert.True(button.IsVisible);
        button.Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.True(screen.ViewModel.IsSupportOpen);
        Assert.Equal(destination, screen.Text("ReceivingAddress"));
        Assert.NotNull(screen.Find<Image>("SupportQr").Source);
        Assert.Null(copied);
        screen.Window.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(screen.Png)!, "support-detail.png"), PngBitmapEncoderOptions.Default);
        var copy = screen.Find<Button>("CopyAddressButton");
        Assert.Same(support.CopyCommand, copy.Command);
        await support.CopyCommand.ExecuteAsync(null);
        Assert.Equal(destination, copied);
        Assert.Equal(Strings.AddressCopied, support.CopyLabel);
        screen.Find<Button>("CloseSupportButton").Command!.Execute(null);
        Assert.False(screen.ViewModel.IsPanelOpen);
        Assert.Null(screen.Find<Image>("SupportQr").Source);
        button.Command!.Execute(null);
        Assert.Equal(Strings.CopyAddress, support.CopyLabel);
        screen.Window.Close();
    }

    [AvaloniaFact]
    public async Task ClipboardFailureCanBeRetried()
    {
        var attempts = 0;
        var support = SupportViewModel.Create("0x" + new string('a', 40), _ =>
            ++attempts == 1 ? throw new InvalidOperationException() : Task.CompletedTask);
        Assert.NotNull(support);
        await support.CopyCommand.ExecuteAsync(null);
        Assert.Equal(Strings.RetryCopy, support.CopyLabel);
        await support.CopyCommand.ExecuteAsync(null);
        Assert.Equal(Strings.AddressCopied, support.CopyLabel);
    }
}
