using System.Collections.ObjectModel;
using System.Globalization;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Resources;

namespace Hedgefire.Launcher.ViewModels;

/// <summary>
/// The Friends panel: who plays tonight, whether each one's RustDesk tunnel is open, and the button that opens the closed
/// ones (docs/rustdesk-play.md).
/// </summary>
public sealed partial class FriendsViewModel : ObservableObject
{
    private readonly FriendsDesk _desk;

    private readonly RustDeskInstaller _installer;

    public FriendsViewModel(FriendsDesk desk, RustDeskInstaller? installer = null)
    {
        _desk = desk;
        _installer = installer ?? new RustDeskInstaller();
        Refresh();
    }

    public ObservableCollection<FriendRow> Rows { get; } = [];

    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(AddCommand))]
    public partial string NewName { get; set; } = string.Empty;

    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(AddCommand))]
    public partial string NewId { get; set; } = string.Empty;

    /// <summary>What went wrong last, in plain words; empty when nothing did.</summary>
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(HasProblem), nameof(IsReady))]
    public partial string Problem { get; set; } = string.Empty;

    [ObservableProperty]
    [NotifyCanExecuteChangedFor(nameof(OpenTunnelsCommand))]
    [NotifyCanExecuteChangedFor(nameof(InstallRustDeskCommand))]
    [NotifyPropertyChangedFor(nameof(IsReady))]
    public partial bool IsRustDeskMissing { get; set; }

    [RelayCommand(CanExecute = nameof(IsRustDeskMissing))]
    private async Task InstallRustDeskAsync()
    {
        Problem = string.Empty;
        var result = await _installer.InstallAsync().ConfigureAwait(true);
        Refresh();
        if (result == SetupResult.Failed)
        {
            Problem = Strings.RustDeskInstallFailed;
        }
    }

    public bool HasProblem => Problem.Length > 0;

    public bool IsEmpty => Rows.Count == 0;

    public bool HasRoom => Rows.Count < FriendBook.MostFriends;

    /// <summary>Under the boxes for a new friend: what to do once in RustDesk, or that the list is full.</summary>
    public string NewFriendHint => HasRoom ? Strings.NewFriendHint : Words(FriendProblem.Full);

    /// <summary>Everyone who plays can be reached: the panel says what comes next.</summary>
    public bool IsReady => !HasProblem && !IsRustDeskMissing && !IsAnyoneMissing && Rows.Any(row => row.Plays);

    /// <summary>Whether a ticked friend cannot be reached yet.</summary>
    private bool IsAnyoneMissing => Rows.Any(row => row.Plays && !row.IsOpen);

    /// <summary>What the big button is for: a ticked friend's tunnel is closed, and RustDesk was not asked for it just now.</summary>
    private bool IsAnyoneToOpen => Rows.Any(row => row.Plays && row.Tunnel is not (TunnelState.Open or TunnelState.Opening));

    /// <summary>Reads the friends and the tunnels again; the window asks for it while the panel is open.</summary>
    public void Refresh()
    {
        var tunnels = _desk.Tunnels();
        if (!Rows.Select(row => row.Port).SequenceEqual(_desk.Friends.Select(friend => friend.Port)))
        {
            Rows.Clear();
            foreach (var friend in _desk.Friends)
            {
                Rows.Add(new FriendRow(friend, SetPlays));
            }

            OnPropertyChanged(nameof(IsEmpty));
            OnPropertyChanged(nameof(HasRoom));
            OnPropertyChanged(nameof(NewFriendHint));
        }

        foreach (var row in Rows)
        {
            row.Tunnel = tunnels[row.Port];
        }

        IsRustDeskMissing = !_desk.IsRustDeskInstalled();
        TunnelsChanged();
    }

    [RelayCommand(CanExecute = nameof(CanAdd))]
    private void Add()
    {
        Problem = Words(_desk.Add(NewName, NewId));
        if (!HasProblem)
        {
            NewName = NewId = string.Empty;
        }

        Refresh();
    }

    private bool CanAdd() => NewName.Trim().Length > 0 && NewId.Trim().Length > 0;

    [RelayCommand]
    private void Remove(FriendRow row)
    {
        Problem = Words(_desk.Remove(row.Port));
        Refresh();
    }

    [RelayCommand(CanExecute = nameof(CanOpenTunnels))]
    private async Task OpenTunnelsAsync()
    {
        Problem = Words(await _desk.OpenTunnelsAsync().ConfigureAwait(true));
        Refresh();
    }

    private bool CanOpenTunnels() => !IsRustDeskMissing && IsAnyoneToOpen;

    private void SetPlays(FriendRow row, bool plays)
    {
        Problem = Words(_desk.SetPlays(row.Port, plays));
        TunnelsChanged();
    }

    private void TunnelsChanged()
    {
        OpenTunnelsCommand.NotifyCanExecuteChanged();
        OnPropertyChanged(nameof(IsReady));
    }

    internal static string Format(string format, params object?[] values) => string.Format(CultureInfo.CurrentCulture, format, values);

    private static string Words(FriendProblem? problem) => problem switch
    {
        null => string.Empty,
        FriendProblem.NameMissing => Strings.FriendNameMissing,
        FriendProblem.IdInvalid => Strings.FriendIdInvalid,
        FriendProblem.IdTaken => Strings.FriendIdTaken,
        FriendProblem.Full => Format(Strings.FriendsFullFormat, FriendBook.MostFriends),
        FriendProblem.NotSaved => Strings.FriendsNotSaved,
        FriendProblem.RustDeskFailed => Strings.RustDeskFailed,
        _ => throw new ArgumentOutOfRangeException(nameof(problem), problem, null),
    };
}

/// <summary>One friend in the panel.</summary>
public sealed partial class FriendRow(GameFriend friend, Action<FriendRow, bool> setPlays) : ObservableObject
{
    private bool _plays = friend.Plays;

    public string Name => friend.Name;

    /// <summary>The ID as RustDesk shows it: a number in groups of three.</summary>
    public string Id { get; } = Grouped(friend.RustDeskId);

    public int Port => friend.Port;

    public bool Plays
    {
        get => _plays;
        set
        {
            if (SetProperty(ref _plays, value))
            {
                OnPropertyChanged(nameof(Help));
                OnPropertyChanged(nameof(NeedsHelp));
                setPlays(this, value);
            }
        }
    }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsOpen), nameof(IsOpening), nameof(StateText), nameof(Help), nameof(NeedsHelp))]
    public partial TunnelState Tunnel { get; set; }

    public bool IsOpen => Tunnel == TunnelState.Open;

    public bool IsOpening => Tunnel == TunnelState.Opening;

    public string StateText => IsOpen ? Strings.TunnelOpen : IsOpening ? Strings.TunnelOpening : Strings.TunnelClosed;

    public bool NeedsHelp => Help.Length > 0;

    /// <summary>What the player can do about a ticked friend's tunnel that did not open by itself; empty when it is nothing.</summary>
    public string Help => Tunnel switch
    {
        TunnelState.Stuck when Plays => Strings.TunnelStuck,
        TunnelState.ToType when Plays => FriendsViewModel.Format(Strings.TunnelToTypeFormat, Port, FriendBook.GamePort),
        _ => string.Empty,
    };

    private static string Grouped(string id)
    {
        if (!id.All(char.IsAsciiDigit))
        {
            return id;
        }

        var first = id.Length % 3;
        var groups = Enumerable.Range(0, id.Length / 3).Select(index => id.Substring(first + (index * 3), 3));
        return string.Join(' ', first == 0 ? groups : groups.Prepend(id[..first]));
    }
}
