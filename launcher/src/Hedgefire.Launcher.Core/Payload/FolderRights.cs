using System.Runtime.Versioning;
using System.Security.AccessControl;
using System.Security.Principal;

namespace Hedgefire.Launcher.Core.Payload;

/// <summary>
/// The right to write in a protected game folder, such as one under Program Files. The player agrees once, in Windows' own question; the run with administrator rights then
/// gives the account the launcher belongs to that right, so that no update and no removal asks again.
/// </summary>
[SupportedOSPlatform("windows")]
public static class FolderRights
{
    /// <summary>The account this process runs as, by the number Windows knows it by: with another administrator's password the elevated run is somebody else.</summary>
    public static string CurrentAccount()
    {
        using var identity = WindowsIdentity.GetCurrent();
        return identity.User?.Value ?? throw new InvalidOperationException("Windows does not say whose account this is.");
    }

    /// <summary>Lets the account change everything in the folder and below it.</summary>
    public static void Grant(string folder, string account)
    {
        var directory = new DirectoryInfo(folder);
        var rights = directory.GetAccessControl(AccessControlSections.Access);
        rights.AddAccessRule(new FileSystemAccessRule(
            new SecurityIdentifier(account), FileSystemRights.Modify, InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit, PropagationFlags.None, AccessControlType.Allow));
        directory.SetAccessControl(rights);
    }
}
