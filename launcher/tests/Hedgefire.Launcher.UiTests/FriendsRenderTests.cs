using Avalonia;
using Avalonia.Controls;
using Avalonia.Headless;
using Avalonia.Headless.XUnit;
using Avalonia.Input;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Avalonia.VisualTree;
using Hedgefire.Launcher.Core.Flow;
using Hedgefire.Launcher.Core.Friends;

namespace Hedgefire.Launcher.UiTests;

/// <summary>The Friends panel in each of its states (PNGs in launcher/artifacts/ui for review), and what its buttons do.</summary>
public sealed class FriendsRenderTests
{
    private static readonly LauncherState Ready = new()
    {
        Update = UpdateStatus.UpToDate,
        Game = GameStatus.Ready,
        InstalledVersion = "1.1.0",
        GameRoot = @"D:\Games\Company of Heroes",
    };

    private static readonly GameFriend One = new("Friend one", "123456789", 6121, true);
    private static readonly GameFriend Two = new("Friend two", "234567891", 6122, true);
    private static readonly GameFriend Away = new("Not tonight", "friend-three", 6123, false);

    private static Screen Panel(string name, FakeTunnels tunnels) => Screen.Render(name, Ready, viewModel => viewModel.OpenFriendsCommand.Execute(null), tunnels);

    private static void Save(Screen screen, string name)
    {
        Dispatcher.UIThread.RunJobs();
        screen.Window.CaptureRenderedFrame()!.Save(Path.Combine(Path.GetDirectoryName(screen.Png)!, name + ".png"), PngBitmapEncoderOptions.Default);
    }

    private static List<string?> Visible(Screen screen, string rowsName = "FriendRows") =>
        [.. screen.Find<ItemsControl>(rowsName).GetVisualDescendants().OfType<TextBlock>().Where(text => text.IsEffectivelyVisible).Select(text => text.Text)];

    [AvaloniaFact]
    public void TheButtonBesideTheGear_OpensThePanel_AndEscapeClosesIt()
    {
        var screen = Screen.Render("friends-button", Ready);
        Assert.False(screen.Find<Control>("FriendsPanel").IsVisible);

        screen.Find<Button>("FriendsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.True(screen.Find<Control>("FriendsPanel").IsVisible);
        screen.Window.KeyPress(Key.Enter, RawInputModifiers.None, PhysicalKey.Enter, "\r");
        Dispatcher.UIThread.RunJobs();
        Assert.Equal(0, screen.Actions.PlayCalls);

        screen.Find<Button>("FriendsButton").Command!.Execute(null);
        screen.Window.KeyPress(Key.Escape, RawInputModifiers.None, PhysicalKey.Escape, null);
        Dispatcher.UIThread.RunJobs();
        Assert.False(screen.Find<Control>("FriendsPanel").IsVisible);
    }

    [AvaloniaFact]
    public void NoFriendsYet_SaysWhereToGetAnId()
    {
        var screen = Panel("friends-empty", new FakeTunnels());

        Assert.True(screen.Find<TextBlock>("NoFriendsText").IsVisible);
        Assert.Contains("RustDesk", screen.Text("NoFriendsText"), StringComparison.Ordinal);
        Assert.False(screen.Find<Button>("OpenTunnelsButton").IsEffectivelyEnabled);
        Assert.False(screen.Find<Button>("AddFriendButton").IsEffectivelyEnabled);
        Assert.False(screen.Find<TextBlock>("TunnelsReadyText").IsVisible);
    }

    [AvaloniaFact]
    public void OneOpenOneClosed_ShowsWhichIsWhich_AndGivesNobodyWork()
    {
        var tunnels = new FakeTunnels { Open = { 6121 } }.With(One, Two, Away);
        var screen = Panel("friends-open-and-closed", tunnels);

        var texts = Visible(screen);
        Assert.Contains("123 456 789", texts);
        Assert.Contains("friend-three", texts);
        Assert.Single(texts, "Tunnel open");
        Assert.Equal(2, texts.Count(text => text == "Closed"));
        Assert.DoesNotContain(texts, text => text!.Contains("RustDesk", StringComparison.Ordinal));
        Assert.False(screen.Find<TextBlock>("TunnelsReadyText").IsVisible);
        Assert.True(screen.Find<Button>("OpenTunnelsButton").IsEffectivelyEnabled);
    }

    [AvaloniaFact]
    public void ATunnelThatDoesNotOpen_SaysWhatIsInTheWay()
    {
        var tunnels = new FakeTunnels { Open = { 6121 } }.With(One, Two, Away);
        var screen = Panel("friends-before-opening", tunnels);
        var button = screen.Find<Button>("OpenTunnelsButton");

        button.Command!.Execute(null);
        Save(screen, "friends-one-opening");
        Assert.Single(Visible(screen), "Opening");
        Assert.False(button.IsEffectivelyEnabled);

        tunnels.Clock.Now += TimeSpan.FromSeconds(15);
        screen.ViewModel.Friends.Refresh();
        Save(screen, "friends-stuck");
        Assert.Single(Visible(screen), "Still closed? Close RustDesk's tunnel window for this friend, then press Open tunnels again.");
        Assert.True(button.IsEffectivelyEnabled);

        screen.ViewModel.Friends.Rows[1].Plays = false;
        Dispatcher.UIThread.RunJobs();
        Assert.DoesNotContain(Visible(screen), text => text!.StartsWith("Still closed", StringComparison.Ordinal));
    }

    [AvaloniaFact]
    public void ATunnelRustDesksFileDoesNotTake_TellsWhatToType()
    {
        var tunnels = new FakeTunnels { TakesTunnels = false }.With(One);
        var screen = Panel("friends-before-typing", tunnels);

        screen.Find<Button>("OpenTunnelsButton").Command!.Execute(null);
        Save(screen, "friends-to-type");

        Assert.Equal(["123456789"], tunnels.Asked);
        Assert.Single(Visible(screen), "Add this tunnel in RustDesk's window: local port 6121, remote port 6112. It stays there.");
    }

    [AvaloniaFact]
    public void OpenTunnels_AsksRustDeskForTheTickedAndClosed()
    {
        var tunnels = new FakeTunnels { Open = { 6121 } }.With(One, Two, Away);
        var screen = Panel("friends-opening", tunnels);

        screen.Find<Button>("OpenTunnelsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();
        Assert.Equal(["234567891"], tunnels.Asked);

        tunnels.Open.Add(6122);
        screen.ViewModel.Friends.Refresh();
        Save(screen, "friends-all-open");
        Assert.Equal(2, Visible(screen).Count(text => text == "Tunnel open"));
        Assert.False(screen.Find<Button>("OpenTunnelsButton").IsEffectivelyEnabled);
        Assert.True(screen.Find<TextBlock>("TunnelsReadyText").IsVisible);
    }

    [AvaloniaFact]
    public void Untick_LeavesTheFriendAlone_AndIsRemembered()
    {
        var tunnels = new FakeTunnels().With(One, Two);
        var screen = Panel("friends-untick", tunnels);

        screen.ViewModel.Friends.Rows[1].Plays = false;
        screen.Find<Button>("OpenTunnelsButton").Command!.Execute(null);
        Dispatcher.UIThread.RunJobs();

        Assert.Equal(["123456789"], tunnels.Asked);
        Assert.Equal([true, false], tunnels.Saved.Select(friend => friend.Plays));
    }

    [AvaloniaFact]
    public void Add_TypedAndEntered_JoinsTheListAndEmptiesTheBoxes()
    {
        var tunnels = new FakeTunnels().With(One);
        var screen = Panel("friends-add", tunnels);
        screen.Find<TextBox>("NewNameBox").Text = "Friend two";
        var id = screen.Find<TextBox>("NewIdBox");
        id.Text = "234 567 891";
        id.Focus();
        Save(screen, "friends-typing");

        screen.Window.KeyPress(Key.Enter, RawInputModifiers.None, PhysicalKey.Enter, "\r");
        Dispatcher.UIThread.RunJobs();

        Assert.Equal([One, Two], tunnels.Saved);
        Assert.Equal((string.Empty, string.Empty), (screen.ViewModel.Friends.NewName, screen.ViewModel.Friends.NewId));
        Assert.Contains("234 567 891", Visible(screen));
    }

    [AvaloniaFact]
    public void Add_AWrongId_SaysWhatAnIdIs_AndKeepsWhatWasTyped()
    {
        var tunnels = new FakeTunnels().With(One);
        var screen = Panel("friends-wrong-id-before", tunnels);
        screen.ViewModel.Friends.NewName = "Friend two";
        screen.ViewModel.Friends.NewId = "22";

        screen.Find<Button>("AddFriendButton").Command!.Execute(null);
        Save(screen, "friends-wrong-id");

        Assert.Contains("not a RustDesk ID", screen.Text("FriendProblemText"), StringComparison.Ordinal);
        Assert.Equal("22", screen.Find<TextBox>("NewIdBox").Text);
        Assert.Equal([One], tunnels.Saved);
    }

    [AvaloniaFact]
    public void Remove_TakesTheFriendOffTheList()
    {
        var tunnels = new FakeTunnels().With(One, Two);
        var screen = Panel("friends-remove", tunnels);

        screen.ViewModel.Friends.RemoveCommand.Execute(screen.ViewModel.Friends.Rows[0]);
        Dispatcher.UIThread.RunJobs();

        Assert.Equal([Two], tunnels.Saved);
        Assert.DoesNotContain("Friend one", Visible(screen));
    }

    [AvaloniaFact]
    public void SevenFriends_FitWithTheLongestNames_AndNoMoreCanBeAdded()
    {
        var friends = Enumerable.Range(0, FriendBook.MostFriends)
            .Select(number => new GameFriend(number == 0 ? new string('W', 32) : $"Friend {number + 1}", number == 0 ? "a234567890123456" : $"{number}23456789", 6121 + number, true))
            .ToArray();
        var screen = Panel("friends-seven", new FakeTunnels { Open = { 6121, 6122, 6123, 6124, 6125 } }.With(friends));

        Assert.False(screen.Find<TextBox>("NewNameBox").IsEffectivelyEnabled);
        Assert.False(screen.Find<Button>("AddFriendButton").IsEffectivelyEnabled);
        Assert.Equal("The list is full: 7 friends at most.", screen.Text("NewFriendHint"));
        var button = screen.Find<Button>("OpenTunnelsButton");
        Assert.True(button.TranslatePoint(new(0, button.Bounds.Height), screen.Window)!.Value.Y < screen.Window.Height - 20, "the big button stays in the window");
    }

    [AvaloniaFact]
    public void WithoutRustDesk_ThePanelSaysSo()
    {
        var screen = Panel("friends-no-rustdesk", new FakeTunnels { Installed = false }.With(One));

        Assert.True(screen.Find<TextBlock>("RustDeskMissingText").IsVisible);
        Assert.False(screen.Find<Button>("OpenTunnelsButton").IsEffectivelyEnabled);
        Assert.True(screen.Find<Button>("InstallRustDeskButton").IsVisible);
        Assert.Contains("Import Server Config", screen.Text("FriendsIntroText"), StringComparison.Ordinal);
    }
}
