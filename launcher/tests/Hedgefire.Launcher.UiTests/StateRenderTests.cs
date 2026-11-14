using Avalonia.Controls;
using Avalonia.Headless;
using Avalonia.Headless.XUnit;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Views;

namespace Hedgefire.Launcher.UiTests;

/// <summary>Each state of the launcher window rendered headless (PNGs in launcher/artifacts/ui for review).</summary>
public sealed class StateRenderTests
{
    private const string GameFolder = @"D:\Games\Company of Heroes";

    private static readonly string[] Notes =
    [
        "Elite Mortar Section: a three-man heavy mortar team for the Wehrmacht",
        "The camera zooms further out on every map",
        "Garrisoned buildings slowly repair themselves",
        "New loading screens and main menu art",
    ];

    private static readonly LauncherState Ready = new()
    {
        Update = UpdateStatus.UpToDate,
        Game = GameStatus.Ready,
        InstalledVersion = "1.0.0",
        GameRoot = GameFolder,
        NotesVersion = "1.0.0",
        NotesLines = Notes,
    };

    public static TheoryData<string> OtherStates => [.. ReviewStates.Keys];

    private static Dictionary<string, LauncherState> ReviewStates => new()
    {
        ["locating"] = new LauncherState { InstalledVersion = "1.0.0" },
        ["checking"] = Ready with { Update = UpdateStatus.Checking },
        ["installing"] = Ready with { Update = UpdateStatus.Installing, OfferedVersion = "1.1.0" },
        ["syncing"] = Ready with { Game = GameStatus.Syncing, Progress = 0.67 },
        ["running"] = Ready with { Game = GameStatus.Running },
        ["offline"] = Ready with { Update = UpdateStatus.Failed },
        ["development-build"] = Ready with { InstalledVersion = null, Update = UpdateStatus.Failed },
        ["error-long"] = Ready with
        {
            Game = GameStatus.Error,
            ErrorMessage = @"Could not write Hedgefire\Data\art\ui\textures\hedgefire\loading\loading_c_alias_target_with_a_long_name.rgt: access to the path is denied because another program, probably the game or an antivirus scanner, is holding the file open.",
        },
    };

    [AvaloniaFact]
    public void Ready_ShowsEnabledPlayAndNoUpdateButton()
    {
        var screen = Screen.Render("ready", Ready);

        var primary = screen.Find<Button>("PrimaryButton");
        Assert.True(primary.IsEffectivelyEnabled);
        Assert.Equal("PLAY", primary.Content as string);
        Assert.False(screen.Find<Button>("UpdateButton").IsVisible);
        Assert.True(screen.Find<Control>("WhatsNewCard").IsVisible);
        Assert.Equal("What's new in 1.0.0", screen.Text("WhatsNewTitle"));
        Assert.Contains("v1.0.0", screen.Text("UpdateText"), StringComparison.Ordinal);
    }

    [AvaloniaFact]
    public void UpdateAvailable_ShowsUpdateButtonAndKeepsPlayEnabled()
    {
        var screen = Screen.Render("update-available", Ready with
        {
            Update = UpdateStatus.Available,
            OfferedVersion = "1.1.0",
            NotesVersion = "1.1.0",
            NotesLines = ["Two new skirmish maps", "Faster loading of the main menu"],
        });

        var update = screen.Find<Button>("UpdateButton");
        Assert.True(update.IsVisible);
        Assert.True(update.IsEffectivelyEnabled);
        Assert.True(screen.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
        Assert.Contains("Update 1.1.0 available", screen.Text("UpdateText"), StringComparison.Ordinal);

        update.Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.Equal(1, screen.Actions.UpdateCalls);
    }

    [AvaloniaFact]
    public void Downloading_ShowsProgress()
    {
        var screen = Screen.Render("downloading", Ready with { Update = UpdateStatus.Downloading, OfferedVersion = "1.1.0", Progress = 0.42 });

        var progress = screen.Find<ProgressBar>("Progress");
        Assert.True(progress.IsVisible);
        Assert.Equal(42, progress.Value, 3);
        Assert.Contains("42%", screen.Text("UpdateText"), StringComparison.Ordinal);
        Assert.False(screen.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
        Assert.False(screen.Find<Button>("UpdateButton").IsVisible);
        Assert.Equal("Updating Hedgefire…", screen.Text("StatusText"));  // not "Ready to play" next to a disabled Play
    }

    [AvaloniaFact]
    public void DevelopmentBuild_ShowsNoUpdateState()
    {
        var screen = Screen.Render("development-build-check", Ready with { InstalledVersion = null, Update = UpdateStatus.Failed });

        Assert.Equal("Development build", screen.Text("UpdateText"));
        Assert.False(screen.Find<Button>("RetryUpdateButton").IsVisible);
    }

    [AvaloniaFact]
    public void NotFound_ShowsChooseFolderAction()
    {
        var screen = Screen.Render("not-found", new LauncherState { Update = UpdateStatus.UpToDate, Game = GameStatus.NotFound, InstalledVersion = "1.0.0" });

        var primary = screen.Find<Button>("PrimaryButton");
        Assert.Equal("CHOOSE FOLDER", primary.Content as string);
        Assert.True(primary.IsEffectivelyEnabled);
        Assert.Contains("was not found", screen.Text("StatusText"), StringComparison.Ordinal);

        primary.Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.Equal(1, screen.Picker.Calls);
        Assert.Equal([GameFolder], screen.Actions.ChosenFolders);
        Assert.Equal(0, screen.Actions.PlayCalls);
    }

    [AvaloniaFact]
    public void WrongVersion_ShowsFoundAndRequiredVersions()
    {
        var screen = Screen.Render("wrong-version", Ready with { Game = GameStatus.WrongVersion, FoundGameVersion = "2.700.2.42" });

        var status = screen.Text("StatusText");
        Assert.Contains("2.700.2.42", status, StringComparison.Ordinal);
        Assert.Contains(GameValidator.RequiredVersion.ToString(), status, StringComparison.Ordinal);
        Assert.Equal("CHOOSE FOLDER", screen.Find<Button>("PrimaryButton").Content as string);
    }

    [AvaloniaFact]
    public void DeveloperInstall_ShowsMatchState()
    {
        var matches = Screen.Render("developer-install", Ready with { Game = GameStatus.DeveloperInstall, PayloadVersion = "1.0.0", DevDifferences = 0 });
        var differs = Screen.Render("developer-install-differs", Ready with { Game = GameStatus.DeveloperInstall, PayloadVersion = "1.0.0", DevDifferences = 3 });

        Assert.Equal("Developer install · matches 1.0.0", matches.Text("StatusText"));
        Assert.Equal("Developer install · differs: 3 files", differs.Text("StatusText"));
        Assert.True(matches.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
    }

    [AvaloniaFact]
    public void DeveloperInstall_WithoutPayload_SaysDeveloperInstall()
    {
        var screen = Screen.Render("developer-install-no-payload", Ready with { Game = GameStatus.DeveloperInstall });

        Assert.Equal("Developer install", screen.Text("StatusText"));
    }

    [AvaloniaFact]
    public async Task ConfirmDialog_AsksAndAnswers()
    {
        var owner = Screen.Render("confirm-owner", Ready).Window;
        var question = new ConfirmQuestion(
            "REPLACE THE MOD FOLDER?",
            @"D:\Games\Company of Heroes\Hedgefire already exists, but this launcher did not install it; it may be a copy made by hand. Hedgefire will replace its files with this release and remove the files the release does not have.",
            "Replace files");
        var dialog = new ConfirmDialog(question);
        var answer = dialog.ShowDialog<bool>(owner);
        Dispatcher.UIThread.RunJobs();
        dialog.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(Screen.Render("confirm-base", Ready).Png)!, "confirm-takeover.png"), PngBitmapEncoderOptions.Default);

        Assert.Equal("Replace files", dialog.FindControl<Button>("ConfirmButton")!.Content as string);
        dialog.FindControl<Button>("ConfirmButton")!.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
        Dispatcher.UIThread.RunJobs();

        Assert.True(await answer);
    }

    [AvaloniaFact]
    public void Error_ShowsMessageAndOpenLogs()
    {
        const string message = @"Could not write Hedgefire\Data\x.rgd: the file is in use.";
        var screen = Screen.Render("error", Ready with { Game = GameStatus.Error, ErrorMessage = message });

        Assert.Equal(message, screen.Text("StatusText"));
        var logs = screen.Find<Button>("OpenLogsButton");
        Assert.True(logs.IsVisible);
        Assert.Equal("TRY AGAIN", screen.Find<Button>("PrimaryButton").Content as string);

        logs.Command!.Execute(null);
        Assert.Equal(1, screen.Actions.OpenLogsCalls);
    }

    [AvaloniaFact]
    public void Settings_ShowsFolderVersionAndCopyright()
    {
        var screen = Screen.Render("settings", Ready, viewModel => viewModel.IsSettingsOpen = true);

        Assert.True(screen.Find<Control>("SettingsPanel").IsVisible);
        Assert.Equal(GameFolder, screen.Text("GameFolderText"));
        Assert.Equal("Hedgefire 1.0.0", screen.Text("AboutVersionText"));
        Assert.Equal("© 2026 AlynGo Ltd. · alyngo.com", screen.Text("CopyrightText"));

        screen.Find<Button>("CloseSettingsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.False(screen.Find<Control>("SettingsPanel").IsVisible);
    }

    [AvaloniaFact]
    public void Enter_TriggersPlayWhenReady()
    {
        var screen = Screen.Render("ready-enter", Ready);

        screen.Window.KeyPress(Key.Enter, RawInputModifiers.None, PhysicalKey.Enter, "\r");
        Dispatcher.UIThread.RunJobs();

        Assert.Equal(1, screen.Actions.PlayCalls);
    }

    [AvaloniaFact]
    public void Enter_WithSettingsOpen_DoesNotPlay()
    {
        var screen = Screen.Render("settings-enter", Ready, viewModel => viewModel.IsSettingsOpen = true);

        screen.Window.KeyPress(Key.Enter, RawInputModifiers.None, PhysicalKey.Enter, "\r");
        screen.Window.KeyPress(Key.Escape, RawInputModifiers.None, PhysicalKey.Escape, null);
        Dispatcher.UIThread.RunJobs();

        Assert.Equal(0, screen.Actions.PlayCalls);
        Assert.False(screen.ViewModel.IsSettingsOpen);
    }

    [AvaloniaFact]
    public void Tab_ReachesPlayWithAVisibleFocusRing()
    {
        var screen = Screen.Render("ready-tab", Ready);
        var primary = screen.Find<Button>("PrimaryButton");

        for (var press = 0; press < 6 && !primary.IsFocused; press++)
        {
            screen.Window.KeyPress(Key.Tab, RawInputModifiers.None, PhysicalKey.Tab, null);
            Dispatcher.UIThread.RunJobs();
        }

        Assert.True(primary.IsFocused);
        Assert.Contains(":focus-visible", primary.Classes);
        screen.Window.CaptureRenderedFrame()!.Save(screen.Png.Replace("ready-tab", "focus-play", StringComparison.Ordinal), PngBitmapEncoderOptions.Default);
    }

    [AvaloniaFact]
    public void Running_DisablesPlay()
    {
        var screen = Screen.Render("running-check", Ready with { Game = GameStatus.Running });

        Assert.False(screen.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
    }

    [AvaloniaFact]
    public void NoNotes_HidesTheWhatsNewCard()
    {
        var screen = Screen.Render("no-notes", Ready with { NotesVersion = null, NotesLines = [] });

        Assert.False(screen.Find<Control>("WhatsNewCard").IsVisible);
    }

    [AvaloniaTheory]
    [MemberData(nameof(OtherStates))]
    public void EveryOtherState_RendersForReview(string name)
    {
        var screen = Screen.Render(name, ReviewStates[name]);

        Assert.True(File.Exists(screen.Png));
    }
}
