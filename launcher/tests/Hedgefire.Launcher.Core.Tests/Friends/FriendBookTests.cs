using Hedgefire.Launcher.Core.Friends;

namespace Hedgefire.Launcher.Core.Tests.Friends;

public sealed class FriendBookTests
{
    [Theory]
    [InlineData("123456789")]
    [InlineData("123 456 789")]
    [InlineData("  123\u00A0456\u202F789 \r\n")]
    [InlineData("\u06F1\u06F2\u06F3 \u06F4\u06F5\u06F6 \u06F7\u06F8\u06F9")]
    [InlineData("\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669")]
    [InlineData("\u200F\u202A123456789\u202C")]
    public void TryReadId_ANumber_IsReadHoweverItWasPasted(string text)
    {
        Assert.True(FriendBook.TryReadId(text, out var id));
        Assert.Equal("123456789", id);
    }

    [Theory]
    [InlineData("friend_one-2")]
    [InlineData("Abcdef")]
    [InlineData("a234567890123456")]
    public void TryReadId_ANameTheFriendChose_IsKept(string text)
    {
        Assert.True(FriendBook.TryReadId(text, out var id));
        Assert.Equal(text, id);
    }

    [Theory]
    [InlineData("")]
    [InlineData("12345")]
    [InlineData("12345678901234567")]
    [InlineData("abcde")]
    [InlineData("a2345678901234567")]
    [InlineData("123456789?password=x")]
    [InlineData("123456789/r")]
    [InlineData("friend one two")]
    [InlineData("123456789\" --password x")]
    [InlineData("..\\..\\calc")]
    [InlineData("friend\u00E9one")]
    public void TryReadId_AnythingElse_NeverReachesTheAddress(string text)
    {
        Assert.False(FriendBook.TryReadId(text, out var id));
        Assert.Empty(id);
    }

    [Fact]
    public void Add_GivesTheFirstFreePort_AndARemovedFriendsPortAgain()
    {
        var friends = FriendBook.Add(FriendBook.Add(FriendBook.Add([], " One ", "111 111 111"), "Two", "222222222"), "Three", "333333333");
        Assert.Equal([6121, 6122, 6123], friends.Select(friend => friend.Port));
        Assert.Equal(new GameFriend("One", "111111111", 6121, true), friends[0]);

        friends = FriendBook.Add(FriendBook.Remove(friends, 6122), "Four", "444444444");
        Assert.Equal([("One", 6121), ("Four", 6122), ("Three", 6123)], friends.Select(friend => (friend.Name, friend.Port)));
    }

    [Fact]
    public void Problem_NamesWhatIsWrong()
    {
        var friends = FriendBook.Add([], "One", "friend-one");
        Assert.Null(FriendBook.Problem(friends, "Two", "222222222"));
        Assert.Equal(FriendProblem.NameMissing, FriendBook.Problem(friends, "  ", "222222222"));
        Assert.Equal(FriendProblem.IdInvalid, FriendBook.Problem(friends, "Two", "22"));
        Assert.Equal(FriendProblem.IdTaken, FriendBook.Problem(friends, "Two", "Friend-ONE"));
        for (var number = 2; number <= FriendBook.MostFriends; number++)
        {
            friends = FriendBook.Add(friends, $"Friend {number}", $"{number}00000000");
        }

        Assert.Equal(FriendProblem.Full, FriendBook.Problem(friends, "Eight", "888888888"));
        Assert.Equal([6121, 6122, 6123, 6124, 6125, 6126, 6127], friends.Select(friend => friend.Port));
    }

    [Fact]
    public void SetPlays_ChangesThatFriendOnly()
    {
        var friends = FriendBook.SetPlays(FriendBook.Add(FriendBook.Add([], "One", "111111111"), "Two", "222222222"), 6122, false);
        Assert.Equal([true, false], friends.Select(friend => friend.Plays));
    }

    [Fact]
    public void Repair_KeepsTheFriends_AndGivesEachAPortOfItsOwn()
    {
        GameFriend[] edited =
        [
            new("One", "111111111", 6122, true),
            new("Two", "222222222", 6122, false),
            new("Three", "333 333 333", 80, true),
            new("", "444444444", 6124, true),
            new("Five", "?", 6125, true),
            new("One again", "111111111", 6127, true),
        ];

        var friends = FriendBook.Repair(edited);

        Assert.Equal([("One", "111111111", 6122), ("Two", "222222222", 6121), ("Three", "333333333", 6123)],
            friends.Select(friend => (friend.Name, friend.RustDeskId, friend.Port)));
        Assert.Equal([true, false, true], friends.Select(friend => friend.Plays));
        Assert.Empty(FriendBook.Repair(null));
        Assert.Empty(FriendBook.Repair([null!]));
        Assert.Equal(FriendBook.MostFriends, FriendBook.Repair([.. Enumerable.Range(1, 9).Select(n => new GameFriend($"F{n}", $"{n}00000000", 0, true))]).Count);
    }

    [Fact]
    public void AFriendInAMessage_ShowsNeitherNameNorId()
    {
        Assert.Equal("friend on port 6121", new GameFriend("Trader", "123456789", 6121, true).ToString());
    }
}
