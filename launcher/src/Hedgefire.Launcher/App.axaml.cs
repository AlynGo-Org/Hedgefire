using System.ComponentModel;
using Avalonia;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Input.Platform;
using Avalonia.Markup.Xaml;
using Avalonia.Threading;
using Hedgefire.Launcher.Core;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Payload;
using Hedgefire.Launcher.Core.Settings;
using Hedgefire.Launcher.Core.Updates;
using Hedgefire.Launcher.ViewModels;
using Hedgefire.Launcher.Views;
using Serilog;

namespace Hedgefire.Launcher;

public partial class App : Application
{
    private static readonly TimeSpan GameCheckInterval = TimeSpan.FromSeconds(3);
    private static readonly TimeSpan TunnelCheckInterval = TimeSpan.FromSeconds(1);

    public override void Initialize() => AvaloniaXamlLoader.Load(this);

    public override void OnFrameworkInitializationCompleted()
    {
        if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime desktop)
        {
            var settings = new SettingsStore(SettingsStore.DefaultDirectory);
            var window = CreateWindow(settings, new Random());
            var flow = CreateFlow(window, desktop, settings);
            var friends = new FriendsViewModel(new FriendsDesk(settings, new RustDesk(), new TunnelPorts(), Log.Logger));
            var viewModel = new MainViewModel(flow, new AvaloniaFolderPicker(window), friends)
            {
                State = flow.State,
                Support = ReadSupport(window),
            };
            flow.StateChanged += (_, state) => Dispatcher.UIThread.Post(() => viewModel.State = state);
            window.DataContext = viewModel;
            window.Opened += async (_, _) => await flow.StartAsync().ConfigureAwait(true);
            DispatcherTimer.Run(() => CheckGameRunning(flow), GameCheckInterval);
            DispatcherTimer.Run(() => CheckTunnels(viewModel), TunnelCheckInterval);
            desktop.MainWindow = window;
        }

        base.OnFrameworkInitializationCompleted();
    }

    private static SupportViewModel? ReadSupport(MainWindow window)
    {
        using var resource = typeof(App).Assembly.GetManifestResourceStream("Hedgefire.SupportAddress");
        if (resource is null || resource.Length > 128) return null;
        using var reader = new StreamReader(resource);
        return SupportViewModel.Create(reader.ReadToEnd().Trim(), address =>
            window.Clipboard?.SetTextAsync(address) ?? throw new InvalidOperationException("The clipboard is unavailable."));
    }

    /// <summary>The window with the picture of this start.</summary>
    internal static MainWindow CreateWindow(SettingsStore settings, Random random)
    {
        var window = new MainWindow();
        window.ShowArtwork(WindowArtwork.Draw(settings, random, Log.Logger));
        return window;
    }

    /// <summary>The launcher's parts as they run on a player's PC (design section 10).</summary>
    private static LauncherFlow CreateFlow(MainWindow window, IClassicDesktopStyleApplicationLifetime desktop, SettingsStore settings)
    {
        var options = new LauncherFlowOptions(
            LauncherPaths.PayloadDirectory,
            LauncherPaths.HashCacheFile,
            Path.Combine(LauncherPaths.AppDirectory, "release-notes.md"),
            SkipMovies: ReadConfig()?.SkipMovies ?? false);
        var prompts = new AvaloniaPrompts(window);
        var ports = new LauncherPorts(
            new SystemProcesses(),
            prompts,
            new ElevatedHeadlessSync(Environment.ProcessPath ?? throw new InvalidOperationException("The launcher's own path is unknown.")),
            new CatalogArtworkRotator(new Random()),
            GameLocator.Discover,
            SyncRoom.Free,
            () => Dispatcher.UIThread.Post(() => desktop.Shutdown()));
        return new LauncherFlow(
            options,
            settings,
            () => new VelopackUpdateService(LauncherConfig.Load(LauncherPaths.AppDirectory), prompts.ConfirmFullDownloadAsync),
            ports,
            Log.Logger);
    }

    /// <summary>The intro option; a missing or broken config is reported by the flow, which reads the same file for updates.</summary>
    private static LauncherConfig? ReadConfig()
    {
        try
        {
            return LauncherConfig.Load(LauncherPaths.AppDirectory);
        }
        catch (Exception error) when (error is IOException or InvalidDataException)
        {
            return null;
        }
    }

    /// <summary>While the Friends panel is open, its rows follow the tunnels RustDesk opens and closes.</summary>
    private static bool CheckTunnels(MainViewModel viewModel)
    {
        if (viewModel.IsFriendsOpen)
        {
            viewModel.Friends.Refresh();
        }

        return true;
    }

    private static bool CheckGameRunning(LauncherFlow flow)
    {
        _ = Task.Run(() =>
        {
            try
            {
                flow.RefreshGameRunning();
            }
            catch (Exception error) when (error is InvalidOperationException or Win32Exception or IOException)
            {
                Log.Warning(error, "Could not check whether the game is running");
            }
        });
        return true;
    }
}
