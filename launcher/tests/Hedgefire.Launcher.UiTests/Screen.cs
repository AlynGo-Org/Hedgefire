using Avalonia.Controls;
using Avalonia.Headless;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Avalonia.VisualTree;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Settings;
using Hedgefire.Launcher.ViewModels;
using Hedgefire.Launcher.Views;
using Serilog;

namespace Hedgefire.Launcher.UiTests;

/// <summary>The main window shown headless in one state, its frame saved to launcher/artifacts/ui/NAME.png.</summary>
internal sealed record Screen(MainWindow Window, MainViewModel ViewModel, RecordingActions Actions, FakeFolderPicker Picker, string Png)
{
    public static Screen Render(string name, LauncherState state, Action<MainViewModel>? configure = null, FakeTunnels? tunnels = null, string artwork = "american", SupportViewModel? support = null)
    {
        var actions = new RecordingActions();
        var picker = new FakeFolderPicker();
        var viewModel = new MainViewModel(actions, picker, (tunnels ?? new FakeTunnels()).CreateViewModel()) { State = state, Support = support };
        configure?.Invoke(viewModel);
        var window = new MainWindow { DataContext = viewModel };
        window.ShowArtwork(artwork);
        window.Show();
        Dispatcher.UIThread.RunJobs();
        var png = Path.Combine(ArtifactDirectory.Value, name + ".png");
        var frame = window.CaptureRenderedFrame() ?? throw new InvalidOperationException("No frame was rendered.");
        frame.Save(png, PngBitmapEncoderOptions.Default);
        return new Screen(window, viewModel, actions, picker, png);
    }

    public T Find<T>(string name)
        where T : Control =>
        Window.GetVisualDescendants().OfType<T>().SingleOrDefault(control => control.Name == name)
        ?? throw new InvalidOperationException($"No {typeof(T).Name} named {name} in the window.");

    public string Text(string name) => Find<TextBlock>(name).Text ?? string.Empty;

    private static readonly Lazy<string> ArtifactDirectory = new(() =>
    {
        var directory = new DirectoryInfo(AppContext.BaseDirectory);
        while (directory is not null && !File.Exists(Path.Combine(directory.FullName, "Hedgefire.Launcher.slnx")))
        {
            directory = directory.Parent;
        }

        var ui = Path.Combine(directory?.FullName ?? throw new InvalidOperationException("The launcher folder was not found."), "artifacts", "ui");
        Directory.CreateDirectory(ui);
        return ui;
    });
}

internal sealed class RecordingActions : ILauncherActions
{
    public int PlayCalls { get; private set; }

    public int ReleaseCalls { get; private set; }

    public int SkipCalls { get; private set; }

    public void SkipUpdate() => SkipCalls++;

    public Task PlayReleaseAsync()
    {
        ReleaseCalls++;
        return Task.CompletedTask;
    }

    public int UpdateCalls { get; private set; }

    public int CheckUpdatesCalls { get; private set; }

    public List<string> ChosenFolders { get; } = [];

    public int OpenGameFolderCalls { get; private set; }

    public int OpenLogsCalls { get; private set; }

    public int OpenLicencesCalls { get; private set; }

    public Task PlayAsync()
    {
        PlayCalls++;
        return Task.CompletedTask;
    }

    public Task UpdateAsync()
    {
        UpdateCalls++;
        return Task.CompletedTask;
    }

    public Task CheckUpdatesAsync()
    {
        CheckUpdatesCalls++;
        return Task.CompletedTask;
    }

    public Task ChangeGameFolderAsync(string folder)
    {
        ChosenFolders.Add(folder);
        return Task.CompletedTask;
    }

    public void OpenGameFolder() => OpenGameFolderCalls++;

    public void OpenLogs() => OpenLogsCalls++;

    public void OpenLicences() => OpenLicencesCalls++;
}

/// <summary>RustDesk and its tunnels as a test wants them, with a settings file of the test's own.</summary>
internal sealed class FakeTunnels : IRustDesk, ITunnelPorts
{
    private readonly string _directory = Path.Combine(Path.GetTempPath(), "hedgefire-tests", Guid.NewGuid().ToString("N"));

    public bool Installed { get; set; } = true;

    public HashSet<int> Open { get; } = [];

    public List<string> Asked { get; } = [];

    /// <summary>Whether RustDesk's file takes the tunnels.</summary>
    public bool TakesTunnels { get; set; } = true;

    public HandClock Clock { get; } = new();

    public IReadOnlyList<GameFriend> Saved => new SettingsStore(_directory).Load().Friends;

    public FakeTunnels With(params GameFriend[] friends)
    {
        new SettingsStore(_directory).Update(settings => settings with { Friends = friends });
        return this;
    }

    public FriendsViewModel CreateViewModel() =>
        new(new FriendsDesk(new SettingsStore(_directory), this, this, new LoggerConfiguration().CreateLogger(), _ => Task.CompletedTask, Clock));

    public bool IsInstalled() => Installed;

    public bool KeepTunnel(string rustDeskId, int localPort) => TakesTunnels;

    public void ForgetTunnel(string rustDeskId, int localPort)
    {
    }

    public void OpenTunnels(string rustDeskId) => Asked.Add(rustDeskId);

    public IReadOnlySet<int> Listening() => Open;
}

/// <summary>A clock that a test moves by hand.</summary>
internal sealed class HandClock : TimeProvider
{
    public DateTimeOffset Now { get; set; } = new(2026, 12, 26, 20, 0, 0, TimeSpan.Zero);

    public override DateTimeOffset GetUtcNow() => Now;
}

internal sealed class FakeFolderPicker : IFolderPicker
{
    public string? Answer { get; set; } = @"D:\Games\Company of Heroes";

    public int Calls { get; private set; }

    public Task<string?> PickFolderAsync(string title)
    {
        Calls++;
        return Task.FromResult(Answer);
    }
}
