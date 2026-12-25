using System.Diagnostics;
using Microsoft.Win32;

namespace Hedgefire.Launcher.Core.Friends;

/// <summary>The RustDesk on this PC, which the launcher asks for its window and nothing else: no password, no setting.</summary>
public interface IRustDesk
{
    bool IsInstalled();

    /// <summary>Opens RustDesk's TCP tunnelling window for this friend, where RustDesk restores the tunnels it saved.</summary>
    void OpenTunnels(string rustDeskId);
}

/// <summary>Reached through the address RustDesk registers with Windows (read in its source, 1.5.5).</summary>
public sealed class RustDesk : IRustDesk
{
    private const string Scheme = "rustdesk";

    public bool IsInstalled()
    {
        if (!OperatingSystem.IsWindows())
        {
            return false;
        }

        using var command = Registry.ClassesRoot.OpenSubKey($@"{Scheme}\shell\open\command");
        return command?.GetValue(null) is string { Length: > 0 };
    }

    public void OpenTunnels(string rustDeskId)
    {
        // Windows hands the address to a RustDesk that runs already, and then there is no new process to hold.
        using var started = Process.Start(CreateStartInfo(rustDeskId));
    }

    internal static ProcessStartInfo CreateStartInfo(string rustDeskId) => new($"{Scheme}://port-forward/{rustDeskId}") { UseShellExecute = true };
}
