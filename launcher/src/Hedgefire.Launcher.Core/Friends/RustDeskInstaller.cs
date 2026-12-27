using System.ComponentModel;
using System.Diagnostics;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Payload;

namespace Hedgefire.Launcher.Core.Friends;

public enum SetupResult
{
    Installed,
    Cancelled,
    Failed,
}

/// <summary>Used only by the explicit button on the Friends panel. No server, password or account settings are changed.</summary>
public sealed class RustDeskInstaller(string payload, Func<ProcessStartInfo, Task<int>> start)
{
    private const int UserCancelled = 1223;
    private const string Package = "prerequisites/rustdesk-1.5.5-x86_64.exe";

    public RustDeskInstaller()
        : this(LauncherPaths.PayloadDirectory, RunAsync)
    {
    }

    public async Task<SetupResult> InstallAsync()
    {
        try
        {
            var manifest = ManifestReader.Read(Path.Combine(payload, HeadlessRunner.ManifestFile));
            var package = manifest.Extras.Single(file => file.Path == Package);
            var file = new FileInfo(Path.Combine(payload, Package));
            if (!file.Exists || file.Length != package.Size || file.Attributes.HasFlag(FileAttributes.ReparsePoint))
            {
                return SetupResult.Failed;
            }

            var hash = await Task.Run(() => HashCache.Sha256(file.FullName)).ConfigureAwait(false);
            if (!hash.Equals(package.Sha256, StringComparison.OrdinalIgnoreCase))
            {
                return SetupResult.Failed;
            }

            var info = new ProcessStartInfo(file.FullName) { UseShellExecute = true, Verb = "runas" };
            info.ArgumentList.Add("--silent-install");
            return await start(info).ConfigureAwait(false) == 0 ? SetupResult.Installed : SetupResult.Failed;
        }
        catch (Win32Exception error) when (error.NativeErrorCode == UserCancelled)
        {
            return SetupResult.Cancelled;
        }
        catch (Exception error) when (error is IOException or InvalidOperationException or UnauthorizedAccessException or InvalidDataException or Win32Exception)
        {
            return SetupResult.Failed;
        }
    }

    private static async Task<int> RunAsync(ProcessStartInfo info)
    {
        using var process = Process.Start(info) ?? throw new InvalidOperationException("Windows could not start RustDesk setup.");
        await process.WaitForExitAsync().ConfigureAwait(false);
        return process.ExitCode;
    }
}
