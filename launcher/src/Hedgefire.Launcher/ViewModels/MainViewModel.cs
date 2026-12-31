using System.Globalization;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Game;
using Hedgefire.Launcher.Resources;

namespace Hedgefire.Launcher.ViewModels;

/// <summary>
/// The launcher window: every visible text and switch is derived from one <see cref="LauncherState"/>
/// published by the flow, and every button calls <see cref="ILauncherActions"/>.
/// </summary>
public sealed partial class MainViewModel(ILauncherActions actions, IFolderPicker folderPicker, FriendsViewModel friends) : ObservableObject
{
    private static readonly string[] DerivedProperties =
    [
        nameof(UpdateState), nameof(GameState), nameof(StatusText), nameof(UpdateText), nameof(Progress),
        nameof(ProgressPercent), nameof(IsProgressVisible), nameof(InstalledVersion), nameof(OfferedVersion),
        nameof(WhatsNewTitle), nameof(WhatsNewLines), nameof(HasWhatsNew), nameof(IsUpdateButtonVisible),
        nameof(IsUpdateRetryVisible), nameof(IsOpenLogsVisible), nameof(PrimaryLabel), nameof(GameFolderText),
        nameof(AboutVersionText), nameof(IsErrorStatus), nameof(CanSkipUpdate), nameof(HasReleaseCopy),
        nameof(ReleaseLabel), nameof(UpdateLabel),
    ];

    private LauncherState _state = new();

    /// <summary>The latest snapshot from the flow; setting it refreshes every derived property and command.</summary>
    public LauncherState State
    {
        get => _state;
        set
        {
            if (SetProperty(ref _state, value))
            {
                RefreshDerived();
            }
        }
    }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsPanelOpen))]
    public partial bool IsSettingsOpen { get; set; }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsPanelOpen))]
    public partial bool IsFriendsOpen { get; set; }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsPanelOpen))]
    public partial bool IsCreditsOpen { get; set; }

    public SupportViewModel? Support { get; init; }

    public bool CanSupport => Support is not null;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsPanelOpen))]
    public partial bool IsSupportOpen { get; set; }

    /// <summary>A panel lies over the window, whose own buttons rest meanwhile.</summary>
    public bool IsPanelOpen => IsSettingsOpen || IsFriendsOpen || IsCreditsOpen || IsSupportOpen;

    public FriendsViewModel Friends => friends;

    public UpdateStatus UpdateState => State.Update;

    public GameStatus GameState => State.Game;

    public string? InstalledVersion => State.InstalledVersion;

    public string? OfferedVersion => State.OfferedVersion;

    public double? Progress => State.Progress;

    public double ProgressPercent => Math.Clamp(State.Progress ?? 0, 0, 1) * 100;

    public bool IsProgressVisible => State.Progress is not null;

    /// <summary>The game line of the bottom bar: what Play will do, or why it cannot.</summary>
    public string StatusText => State.Game switch
    {
        GameStatus.Ready or GameStatus.DeveloperInstall when IsBusyUpdating => Strings.GameUpdating,
        GameStatus.Locating => Strings.GameLocating,
        GameStatus.Ready => Strings.GameReady,
        GameStatus.NotFound => Strings.GameNotFound,
        GameStatus.WrongVersion => Format(Strings.GameWrongVersionFormat, State.FoundGameVersion, GameValidator.RequiredVersion),
        GameStatus.DeveloperInstall => State switch
        {
            { PayloadVersion: null } => Strings.GameDevInstall,
            { DevDifferences: > 0 } => Format(Strings.GameDevDiffersFormat, State.DevDifferences),
            _ => Format(Strings.GameDevMatchesFormat, State.PayloadVersion),
        },
        GameStatus.Syncing => WithPercent(Strings.GameSyncing),
        GameStatus.Running => Strings.GameRunning,
        GameStatus.Error => State.ErrorMessage ?? string.Empty,
        _ => string.Empty,
    };

    public bool IsErrorStatus => State.Game == GameStatus.Error;

    /// <summary>
    /// The version line of the bottom bar: the installed release and the update state. A build that
    /// is not installed cannot update itself, so it shows no update state at all.
    /// </summary>
    public string UpdateText
    {
        get
        {
            if (State.InstalledVersion is null)
            {
                return Strings.DevelopmentBuild;
            }

            var update = State.Update switch
            {
                UpdateStatus.Checking => Strings.UpdateChecking,
                UpdateStatus.UpToDate => Strings.UpdateUpToDate,
                UpdateStatus.Available => Format(Strings.UpdateAvailableFormat, State.OfferedVersion),
                UpdateStatus.Downloading => WithPercent(Format(Strings.UpdateDownloadingFormat, State.OfferedVersion)),
                UpdateStatus.Installing => Format(Strings.UpdateInstallingFormat, State.OfferedVersion),
                UpdateStatus.Failed => Strings.UpdateFailed,
                UpdateStatus.DownloadFailed => Format(Strings.DownloadFailedFormat, State.OfferedVersion),
                UpdateStatus.NotInstalled => Format(Strings.NotInstalledFormat, State.OfferedVersion),
                UpdateStatus.NoRoom => Format(Strings.UpdateRoomFormat, State.OfferedVersion, Math.Ceiling(State.UpdateNeeds / 1e8) / 10, State.UpdateDrive),
                _ => string.Empty,
            };
            return Format(Strings.VersionFormat, State.InstalledVersion) + Strings.Separator + update;
        }
    }

    public string WhatsNewTitle => State.NotesVersion is null ? string.Empty : Format(Strings.WhatsNewFormat, State.NotesVersion);

    public IReadOnlyList<string> WhatsNewLines => State.NotesLines;

    public bool HasWhatsNew => State.NotesVersion is not null && State.NotesLines.Count > 0;

    public bool IsUpdateButtonVisible => State.Update is UpdateStatus.Available or UpdateStatus.DownloadFailed or UpdateStatus.NotInstalled or UpdateStatus.NoRoom;

    public string UpdateLabel => State.Update == UpdateStatus.Available ? Strings.Update : Strings.Retry;

    public bool CanSkipUpdate => State.Update == UpdateStatus.Downloading;

    public bool HasReleaseCopy => State.Game == GameStatus.DeveloperInstall && State.ReleaseCopyVersion is not null;

    public string ReleaseLabel => Format(Strings.ReleasePlayFormat, State.ReleaseCopyVersion);

    public bool IsUpdateRetryVisible => State.Update == UpdateStatus.Failed && State.InstalledVersion is not null;

    public bool IsOpenLogsVisible => State.Game == GameStatus.Error;

    public string PrimaryLabel => State.Game switch
    {
        GameStatus.NotFound or GameStatus.WrongVersion => Strings.ChooseFolder,
        GameStatus.Error => Strings.TryAgain,
        _ => Strings.Play,
    };

    public string GameFolderText => State.GameRoot ?? Strings.GameFolderNotSet;

    public string AboutVersionText => Format(Strings.AboutProductFormat, State.InstalledVersion ?? Strings.DevelopmentBuild);

    private bool IsBusyUpdating => State.Update is UpdateStatus.Downloading or UpdateStatus.Installing;

    private bool NeedsFolder => State.Game is GameStatus.NotFound or GameStatus.WrongVersion;

    private void RefreshDerived()
    {
        foreach (var name in DerivedProperties)
        {
            OnPropertyChanged(name);
        }

        PrimaryCommand.NotifyCanExecuteChanged();
        PlayCommand.NotifyCanExecuteChanged();
        PlayReleaseCommand.NotifyCanExecuteChanged();
        SkipUpdateCommand.NotifyCanExecuteChanged();
        UpdateCommand.NotifyCanExecuteChanged();
        CheckUpdatesCommand.NotifyCanExecuteChanged();
        ChangeGameFolderCommand.NotifyCanExecuteChanged();
        OpenGameFolderCommand.NotifyCanExecuteChanged();
    }

    /// <summary>The big button: Play, or choose a folder when the game was not found or is the wrong version.</summary>
    [RelayCommand(CanExecute = nameof(CanPrimary))]
    private Task PrimaryAsync() => NeedsFolder ? ChangeGameFolderAsync() : PlayAsync();

    private bool CanPrimary() => NeedsFolder ? CanChangeGameFolder() : CanPlay();

    [RelayCommand(CanExecute = nameof(CanPlay))]
    private Task PlayAsync() => actions.PlayAsync();

    private bool CanPlay() => State.Game is GameStatus.Ready or GameStatus.DeveloperInstall or GameStatus.Error && !IsBusyUpdating;

    [RelayCommand(CanExecute = nameof(CanUpdate))]
    private Task UpdateAsync() => actions.UpdateAsync();

    private bool CanUpdate() => IsUpdateButtonVisible && State.Game is not (GameStatus.Running or GameStatus.Syncing or GameStatus.Locating);

    [RelayCommand(CanExecute = nameof(CanSkipUpdate))]
    private void SkipUpdate() => actions.SkipUpdate();

    [RelayCommand(CanExecute = nameof(CanPlayRelease))]
    private Task PlayReleaseAsync() => actions.PlayReleaseAsync();

    private bool CanPlayRelease() => HasReleaseCopy && !IsBusyUpdating;

    [RelayCommand(CanExecute = nameof(CanCheckUpdates))]
    private Task CheckUpdatesAsync() => actions.CheckUpdatesAsync();

    private bool CanCheckUpdates() => State.InstalledVersion is not null && State.Game is not (GameStatus.Syncing or GameStatus.Locating)
        && State.Update is not (UpdateStatus.Checking or UpdateStatus.Downloading or UpdateStatus.Installing);

    [RelayCommand(CanExecute = nameof(CanChangeGameFolder))]
    private async Task ChangeGameFolderAsync()
    {
        var folder = await folderPicker.PickFolderAsync(Strings.ChooseFolderTitle).ConfigureAwait(true);
        if (folder is not null)
        {
            await actions.ChangeGameFolderAsync(folder).ConfigureAwait(true);
        }
    }

    private bool CanChangeGameFolder() => State.Game is not (GameStatus.Locating or GameStatus.Syncing or GameStatus.Running) && !IsBusyUpdating;

    [RelayCommand(CanExecute = nameof(CanOpenGameFolder))]
    private void OpenGameFolder() => actions.OpenGameFolder();

    private bool CanOpenGameFolder() => State.GameRoot is not null;

    [RelayCommand]
    private void OpenLogs() => actions.OpenLogs();

    [RelayCommand]
    private void OpenLicences() => actions.OpenLicences();

    [RelayCommand]
    private void OpenSettings() => IsSettingsOpen = true;

    /// <summary>The names of the makers, in the place of the settings they are opened from.</summary>
    [RelayCommand]
    private void OpenCredits()
    {
        ClosePanel();
        IsCreditsOpen = true;
    }

    [RelayCommand]
    private void OpenFriends()
    {
        friends.Refresh();
        IsFriendsOpen = true;
    }

    [RelayCommand]
    private void ClosePanel() => IsSettingsOpen = IsFriendsOpen = IsCreditsOpen = IsSupportOpen = false;

    [RelayCommand]
    private void OpenSupport()
    {
        if (Support is null) return;
        Support.CopyLabel = Strings.CopyAddress;
        IsSupportOpen = true;
    }

    private string WithPercent(string text) =>
        State.Progress is null ? text : Format(Strings.PercentFormat, text, ProgressPercent);

    private static string Format(string format, params object?[] values) => string.Format(CultureInfo.CurrentCulture, format, values);
}
