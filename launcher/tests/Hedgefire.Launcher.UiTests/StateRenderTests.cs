using Avalonia;
using Avalonia.Controls;
using Avalonia.Headless;
using Avalonia.Headless.XUnit;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Avalonia.VisualTree;
using Hedgefire.Launcher.Core.Artwork;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Core.Settings;
using Hedgefire.Launcher.Views;

namespace Hedgefire.Launcher.UiTests;

/// <summary>Each state of the launcher window rendered headless (PNGs in launcher/artifacts/ui for review).</summary>
public sealed class StateRenderTests
{
    private const string GameFolder = @"D:\Games\Company of Heroes";

    private const string LongError = @"Could not write Hedgefire\Data\art\ui\textures\hedgefire\loading\loading_c_alias_target_with_a_long_name.rgt: access to the path is denied because another program, probably the game or an antivirus scanner, is holding the file open.";

    /// <summary>The space kept between the What's new card and the bottom bar (as between the wordmark and the card).</summary>
    private const double CardGap = 28;

    /// <summary>The notes shipped with 1.0.0 (release-notes/1.0.0.md): eight lines, most of them long.</summary>
    private static readonly string[] ShippedNotes =
    [
        "The Hedgefire launcher: one installer, then updates and Play from one window",
        "US and Wehrmacht snipers cost 1 population instead of 4",
        "Elite Mortar Section: a six-man US mortar team with 25-pounder shells and triple range",
        "Snipers see and shoot twice as far; machine guns and infantry anti-tank launchers 1.5 times",
        "Engineers with the Structure Repair Kit repair the HQ, bunker, machine-gun nest or house they hold",
        "The camera zooms out 1.5 times further",
        "New loading screens and main-menu art, changing every launch, and the Hedgefire title",
        "A new AlynGame and Hedgefire start-up intro",
    ];

    /// <summary>The most notes the launcher shows (ReleaseNotes.MaxLines), each short enough for one line.</summary>
    private static readonly string[] ShortNotes =
    [
        "Snipers cost 1 population",
        "A six-man US elite mortar section",
        "Snipers see and shoot twice as far",
        "Engineers repair the buildings they hold",
        "The camera zooms out further",
        "New loading screens and menu art",
        "A new start-up intro",
        "Updates and Play from one window",
    ];

    private static readonly LauncherState Ready = new()
    {
        Update = UpdateStatus.UpToDate,
        Game = GameStatus.Ready,
        InstalledVersion = "1.0.0",
        GameRoot = GameFolder,
        NotesVersion = "1.0.0",
        NotesLines = ShippedNotes,
    };

    public static TheoryData<string> OtherStates => [.. ReviewStates.Keys];

    private static Dictionary<string, LauncherState> ReviewStates => new()
    {
        ["ready-1.1.0"] = Ready with
        {
            InstalledVersion = "1.1.0",
            NotesVersion = "1.1.0",
            NotesLines =
            [
                "Stonewall anew: five maps, 66 units a side",
                "Tanks, guns and squads of Blitzkrieg",
                "New commander trees for all four armies",
                "Five veterancy stars, and levels up to 99",
                "Buildings make weapons any squad can take",
                "86 more maps",
                "Play with friends through RustDesk",
                "Finds your game and keeps itself up to date",
            ],
        },
        ["locating"] = new LauncherState { InstalledVersion = "1.0.0" },
        ["checking"] = Ready with { Update = UpdateStatus.Checking },
        ["installing"] = Ready with { Update = UpdateStatus.Installing, OfferedVersion = "1.1.0" },
        ["syncing"] = Ready with { Game = GameStatus.Syncing, Progress = 0.67 },
        ["running"] = Ready with { Game = GameStatus.Running },
        ["offline"] = Ready with { Update = UpdateStatus.Failed },
        ["development-build"] = Ready with { InstalledVersion = null, Update = UpdateStatus.Failed },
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
        AssertCardClearsTheBottomBar(screen);
    }

    public static TheoryData<string> Pictures => [.. WindowArtwork.Names];

    [AvaloniaTheory]
    [MemberData(nameof(Pictures))]
    public void EveryPicture_FillsTheWindowAtTwiceItsSize(string name)
    {
        var screen = Screen.Render("artwork-" + name, Ready, artwork: name);

        var picture = Assert.IsType<Bitmap>(screen.Find<Image>("Artwork").Source);
        Assert.Equal(new PixelSize(2200, 1240), picture.PixelSize);
        Assert.Equal(new Size(1100, 620), screen.Find<Image>("Artwork").Bounds.Size);
    }

    [AvaloniaFact]
    public void TwoStarts_ShowTwoPictures()
    {
        var folder = Path.Combine(Path.GetTempPath(), "hedgefire-tests", Guid.NewGuid().ToString("N"));
        try
        {
            var names = new List<string?>();
            for (var start = 0; start < 2; start++)
            {
                var settings = new SettingsStore(folder);
                var window = App.CreateWindow(settings, new Random(7));

                Assert.NotNull(window.FindControl<Image>("Artwork")!.Source);
                names.Add(settings.Load().LastWindowArtwork);
            }

            Assert.All(names, name => Assert.Contains(name, WindowArtwork.Names));
            Assert.NotEqual(names[0], names[1]);
        }
        finally
        {
            Directory.Delete(folder, recursive: true);
        }
    }

    [AvaloniaFact]
    public void APictureThatIsMissing_LeavesTheWindowOnItsDarkGround()
    {
        var screen = Screen.Render("artwork-missing", Ready, artwork: "of an older version");

        Assert.Null(screen.Find<Image>("Artwork").Source);
        Assert.True(screen.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
    }

    [AvaloniaFact]
    public void EightShortNotes_AllShowWithoutScrolling()
    {
        Assert.Equal(ReleaseNotes.MaxLines, ShortNotes.Length);
        var screen = Screen.Render("ready-short-notes", Ready with { NotesLines = ShortNotes });

        var card = screen.Find<Border>("WhatsNewCard");
        var visibleBottom = BottomOf(card, screen.Window) - card.Padding.Bottom;
        var cutOff = NoteBlocks(card).Where(note => BottomOf(note, screen.Window) > visibleBottom).Select(note => note.Text);

        Assert.Empty(cutOff);
        AssertCardClearsTheBottomBar(screen);
    }

    [AvaloniaFact]
    public void LongError_KeepsTheCardClearOfTheBottomBar()
    {
        var screen = Screen.Render("error-long", Ready with { Game = GameStatus.Error, ErrorMessage = LongError });

        AssertCardClearsTheBottomBar(screen);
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
        Assert.Equal("Updating game files…", screen.Text("StatusText"));
        var skip = screen.Find<Button>("SkipUpdateButton");
        Assert.True(skip.IsVisible);
        skip.Command!.Execute(null);
        Assert.Equal(1, screen.Actions.SkipCalls);
    }

    [AvaloniaTheory]
    [InlineData(UpdateStatus.NotInstalled)]
    [InlineData(UpdateStatus.DownloadFailed)]
    [InlineData(UpdateStatus.NoRoom)]
    public void AFailedUpdateOffersAnotherTryAndKeepsPlay(UpdateStatus status)
    {
        var screen = Screen.Render("retry-" + status, Ready with
        {
            Update = status,
            OfferedVersion = "1.1.0",
            UpdateNeeds = 3_800_000_000L,
            UpdateDrive = @"C:\",
        });
        Assert.Contains("1.1.0", screen.Text("UpdateText"), StringComparison.Ordinal);
        Assert.True(screen.Find<Button>("PrimaryButton").IsEffectivelyEnabled);
        var retry = screen.Find<Button>("UpdateButton");
        Assert.True(retry.IsVisible && retry.IsEffectivelyEnabled);
        retry.Command!.Execute(null);
        Assert.Equal(1, screen.Actions.UpdateCalls);
    }

    [AvaloniaFact]
    public void OnlyTheDeveloperCanPlayASeparateRelease()
    {
        var screen = Screen.Render("release-copy", Ready with
        {
            InstalledVersion = null,
            Game = GameStatus.DeveloperInstall,
            ReleaseCopyVersion = "1.1.0",
        });
        var release = screen.Find<Button>("ReleaseButton");
        Assert.True(release.IsVisible && release.IsEffectivelyEnabled);
        Assert.Equal("PLAY 1.1.0", release.Content as string);
        release.Command!.Execute(null);
        Assert.Equal(1, screen.Actions.ReleaseCalls);
        screen.ViewModel.State = Ready;
        Assert.False(release.IsVisible);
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
    public async Task FullDownloadShowsSizeAndCanBeDeclined()
    {
        var owner = Screen.Render("full-download-owner", Ready);
        var answer = new AvaloniaPrompts(owner.Window).ConfirmFullDownloadAsync(1_677_713_640);
        Dispatcher.UIThread.RunJobs();
        var dialog = Assert.Single(owner.Window.OwnedWindows.OfType<ConfirmDialog>());
        dialog.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(owner.Png)!, "confirm-full.png"), PngBitmapEncoderOptions.Default);
        Assert.Contains($"{1678:N0} MB", dialog.FindControl<TextBlock>("MessageText")!.Text, StringComparison.Ordinal);
        dialog.FindControl<Button>("CancelButton")!.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
        Dispatcher.UIThread.RunJobs();
        Assert.False(await answer);
        owner.Window.Close();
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
        Assert.Equal("Company of Heroes: Hedgefire 1.0.0", screen.Text("AboutVersionText"));
        Assert.Equal("© 2026 AlynGo Ltd. · alyngo.com", screen.Text("CopyrightText"));

        screen.Find<Button>("CloseSettingsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.False(screen.Find<Control>("SettingsPanel").IsVisible);
    }

    [AvaloniaFact]
    public void Credits_OpenFromTheSettings_AndNameTheMakers()
    {
        var screen = Screen.Render("settings-for-credits", Ready, viewModel => viewModel.IsSettingsOpen = true);
        screen.Find<Button>("CreditsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();

        Assert.False(screen.ViewModel.IsSettingsOpen);
        Assert.True(screen.Find<Control>("CreditsPanel").IsVisible);
        var texts = screen.Window.GetVisualDescendants().OfType<TextBlock>().Where(text => text.IsEffectivelyVisible).Select(text => text.Text).ToList();
        Assert.Contains("Blitzkrieg: models", texts);
        Assert.Contains("Urban Battle: dogger321", texts);

        screen.Window.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(screen.Png)!, "credits.png"), PngBitmapEncoderOptions.Default);
        screen.Find<ScrollViewer>("CreditsScroll").ScrollToEnd();
        Dispatcher.UIThread.RunJobs();
        screen.Window.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(screen.Png)!, "credits-end.png"), PngBitmapEncoderOptions.Default);

        screen.Find<Button>("OpenLicencesButton").Command!.Execute(null);
        Assert.Equal(1, screen.Actions.OpenLicencesCalls);

        screen.Window.KeyPress(Key.Escape, RawInputModifiers.None, PhysicalKey.Escape, null);
        Dispatcher.UIThread.RunJobs();
        Assert.False(screen.Find<Control>("CreditsPanel").IsVisible);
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

    private static void AssertCardClearsTheBottomBar(Screen screen)
    {
        var cardBottom = BottomOf(screen.Find<Border>("WhatsNewCard"), screen.Window);
        var barTop = TopOf(screen.Find<Grid>("BottomBar"), screen.Window);

        Assert.True(cardBottom + CardGap <= barTop, $"The card ends at {cardBottom:0} and the bottom bar starts at {barTop:0}; at least {CardGap} px must lie between them.");
    }

    private static IEnumerable<TextBlock> NoteBlocks(Visual card) =>
        card.GetVisualDescendants().OfType<TextBlock>().Where(text => text.Classes.Contains("note"));

    private static double TopOf(Visual visual, Visual window) =>
        visual.TranslatePoint(default, window)?.Y ?? throw new InvalidOperationException($"{visual} is not in the window.");

    private static double BottomOf(Visual visual, Visual window) =>
        visual.TranslatePoint(new Point(0, visual.Bounds.Height), window)?.Y ?? throw new InvalidOperationException($"{visual} is not in the window.");
}
