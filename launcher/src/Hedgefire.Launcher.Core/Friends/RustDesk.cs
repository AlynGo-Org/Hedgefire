using System.Diagnostics;
using Microsoft.Win32;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>
/// The RustDesk on this PC. The launcher opens its tunnelling window for a friend and keeps one row in its file for that
/// friend, the tunnel to the friend's game; it touches no password and no other setting.
/// </summary>
public interface IRustDesk
{
    bool IsInstalled();

    /// <summary>
    /// Puts the tunnel from this local port to the friend's game among those RustDesk keeps for the friend and opens with
    /// its window, so that nobody has to type it. False when RustDesk's file does not take it.
    /// </summary>
    bool KeepTunnel(string rustDeskId, int localPort);

    /// <summary>Takes it out again, for a friend who left the list.</summary>
    void ForgetTunnel(string rustDeskId, int localPort);

    /// <summary>Opens RustDesk's TCP tunnelling window for this friend, which opens the tunnels RustDesk keeps for them.</summary>
    void OpenTunnels(string rustDeskId);
}

/// <summary>Reached through the address RustDesk registers with Windows, and through its files (both read in its source, 1.5.5).</summary>
/// <param name="applicationData">Where RustDesk has its folder: the player's %AppData%.</param>
public sealed class RustDesk(string applicationData) : IRustDesk
{
    private const string Scheme = "rustdesk";

    private readonly string _configuration = Path.Combine(applicationData, "RustDesk", "config");

    public RustDesk()
        : this(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData))
    {
    }

    public bool IsInstalled()
    {
        if (!OperatingSystem.IsWindows())
        {
            return false;
        }

        using var command = Registry.ClassesRoot.OpenSubKey($@"{Scheme}\shell\open\command");
        return command?.GetValue(null) is string { Length: > 0 };
    }

    public bool KeepTunnel(string rustDeskId, int localPort) =>
        Directory.Exists(_configuration) && Change(rustDeskId, text => RustDeskPeer.WithTunnel(text, localPort));

    public void ForgetTunnel(string rustDeskId, int localPort)
    {
        if (File.Exists(PeerFile(rustDeskId)))
        {
            Change(rustDeskId, text => RustDeskPeer.WithoutTunnel(text, localPort));
        }
    }

    public void OpenTunnels(string rustDeskId)
    {
        // Windows hands the address to a RustDesk that runs already, and then there is no new process to hold.
        using var started = Process.Start(CreateStartInfo(rustDeskId));
    }

    // RustDesk stays open long after the launcher. Started in the launcher's own folder it would stand in it, and Windows could not
    // replace that folder for an update until RustDesk was closed (seen 2026-12-26).
    internal static ProcessStartInfo CreateStartInfo(string rustDeskId) =>
        new($"{Scheme}://port-forward/{rustDeskId}") { UseShellExecute = true, WorkingDirectory = Environment.SystemDirectory };

    /// <summary>An ID holds letters, digits, '_' and '-' only (<see cref="FriendBook.TryReadId"/>), so it is a file name as it is.</summary>
    private string PeerFile(string rustDeskId) => Path.Combine(_configuration, "peers", $"{rustDeskId}.toml");

    /// <summary>
    /// RustDesk reads this file when a window for the friend opens, and before each change of its own, so a row written
    /// between the two is never lost. A friend it never met has no file yet, and every setting it does not find in one has
    /// a default. False when the file cannot be read, understood or written; it is then as it was.
    /// </summary>
    private bool Change(string rustDeskId, Func<string, string?> change)
    {
        var file = PeerFile(rustDeskId);
        var next = $"{file}.new";
        try
        {
            if (change(File.Exists(file) ? File.ReadAllText(file) : string.Empty) is { } changed)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(file)!);
                File.WriteAllText(next, changed);
                File.Move(next, file, overwrite: true);
            }

            return true;
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or InvalidDataException)
        {
            return false;
        }
        finally
        {
            File.Delete(next);
        }
    }
}
