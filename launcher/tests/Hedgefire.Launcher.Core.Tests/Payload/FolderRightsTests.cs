using System.Security.AccessControl;
using System.Security.Principal;
using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Tests.Payload;

public sealed class FolderRightsTests
{
    [Fact]
    public void AGrantLetsTheAccountWriteInAProtectedFolderAndBelowIt()
    {
        if (!OperatingSystem.IsWindows())
        {
            Assert.Skip("Requires Windows folder permissions.");
            return;
        }
        using var temp = new TempDir();
        var inside = Path.Combine(temp.Path, "WW2");
        Directory.CreateDirectory(inside);
        var account = FolderRights.CurrentAccount();
        var folder = new DirectoryInfo(temp.Path);
        var rights = new DirectorySecurity();
        rights.SetAccessRuleProtection(isProtected: true, preserveInheritance: false); // as under Program Files: to read, not to write
        rights.AddAccessRule(new FileSystemAccessRule(
            new SecurityIdentifier(account), FileSystemRights.ReadAndExecute, InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit, PropagationFlags.None, AccessControlType.Allow));
        folder.SetAccessControl(rights);
        try
        {
            Assert.Throws<UnauthorizedAccessException>(() => File.WriteAllText(Path.Combine(inside, "a.txt"), "a"));

            FolderRights.Grant(temp.Path, account);

            File.WriteAllText(Path.Combine(inside, "a.txt"), "a");
            File.Delete(Path.Combine(inside, "a.txt"));
            File.WriteAllText(Path.Combine(temp.Path, "b.txt"), "b");
        }
        finally
        {
            FolderRights.Grant(temp.Path, account);
        }
    }
}
