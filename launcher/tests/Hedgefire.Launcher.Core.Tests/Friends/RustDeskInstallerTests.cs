using System.ComponentModel;
using Hedgefire.Launcher.Core.Friends;
using Hedgefire.Launcher.Core.Tests.Payload;

namespace Hedgefire.Launcher.Core.Tests.Friends;

public sealed class RustDeskInstallerTests : IDisposable
{
    private readonly PayloadFixture _files = new();

    public RustDeskInstallerTests()
    {
        _files.AddExtra("prerequisites/rustdesk-1.5.5-x86_64.exe", "setup").WriteManifest();
    }

    public void Dispose() => _files.Dispose();

    [Fact]
    public async Task OnlyAnExplicitRequestStartsTheCheckedPackageAndWindowsCanRefuse()
    {
        var calls = 0;
        var installer = new RustDeskInstaller(_files.PayloadRoot, info =>
        {
            calls++;
            Assert.Equal(Path.Combine(_files.PayloadRoot, "prerequisites", "rustdesk-1.5.5-x86_64.exe"), info.FileName);
            Assert.Equal("--silent-install", Assert.Single(info.ArgumentList));
            Assert.True(info.UseShellExecute);
            Assert.Equal("runas", info.Verb);
            throw new Win32Exception(1223);
        });
        Assert.Equal(0, calls);
        Assert.Equal(SetupResult.Cancelled, await installer.InstallAsync());
        Assert.Equal(1, calls);
    }

    [Fact]
    public async Task DamageAndMissingFilesStopTheInstaller()
    {
        var installer = new RustDeskInstaller(_files.PayloadRoot, _ => Task.FromResult(0));
        Assert.Equal(SetupResult.Installed, await installer.InstallAsync());
        var path = Path.Combine(_files.PayloadRoot, "prerequisites", "rustdesk-1.5.5-x86_64.exe");
        File.WriteAllText(path, "other");
        Assert.Equal(SetupResult.Failed, await installer.InstallAsync());
        File.Delete(path);
        Assert.Equal(SetupResult.Failed, await installer.InstallAsync());
    }
}
