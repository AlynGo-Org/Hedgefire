using System.Diagnostics;
using Hedgefire.Launcher.Core.Flow;

namespace Hedgefire.Launcher.Core.Tests.Flow;

public sealed class SystemProcessesTests
{
    [Fact]
    public async Task RunHiddenAsync_ReturnsTheExitCodeAndBothReportsTrimmed()
    {
        var info = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "cmd.exe"))
        {
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
        };
        info.ArgumentList.Add("/c");
        info.ArgumentList.Add("echo prepared& echo first problem 1>&2& echo last problem 1>&2& exit 3");

        var result = await new SystemProcesses().RunHiddenAsync(info);

        Assert.Equal(3, result.ExitCode);
        Assert.Equal("prepared", result.Output);
        Assert.Equal("first problem \r\nlast problem", result.Error);
    }
}
