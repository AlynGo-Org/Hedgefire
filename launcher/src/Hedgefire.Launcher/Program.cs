using System.Globalization;
using Avalonia;
using Hedgefire.Launcher.Core;
using Hedgefire.Launcher.Core.Headless;
using Hedgefire.Launcher.Core.Updates;
using Serilog;
using Serilog.Events;
using Velopack;

namespace Hedgefire.Launcher;

internal static class Program
{
    private const int RetainedLogFiles = 14;

    [STAThread]
    public static int Main(string[] args)
    {
        // First, as Velopack requires: its install, update and uninstall hooks run here and exit.
        VelopackApp.Build().Run();
        Log.Logger = new LoggerConfiguration()
            .MinimumLevel.Information()
            .WriteTo.File(
                Path.Combine(LauncherPaths.LogDirectory, "launcher-.log"),
                rollingInterval: RollingInterval.Day,
                retainedFileCountLimit: RetainedLogFiles,
                formatProvider: CultureInfo.InvariantCulture)
            .CreateLogger();
        try
        {
            Log.Information("Hedgefire launcher {Version} started", typeof(Program).Assembly.GetName().Version);
            HeadlessArgs? headless;
            try
            {
                headless = HeadlessArgs.Parse(args);
            }
            catch (ArgumentException error)
            {
                Log.Error("Invalid headless command line: {Problem}", error.Message);
                return 1;
            }

            return headless is null ? BuildAvaloniaApp().StartWithClassicDesktopLifetime(args) : RunHeadless(headless);
        }
        catch (Exception error)
        {
            // The process boundary: anything not handled below is logged as fatal and becomes exit code 1.
            Log.Fatal(error, "The launcher stopped on an unexpected error");
            return 1;
        }
        finally
        {
            Log.CloseAndFlush();
        }
    }

    public static AppBuilder BuildAvaloniaApp() =>
        AppBuilder.Configure<App>().UsePlatformDetect().WithInterFont().LogToTrace();

    private static int RunHeadless(HeadlessArgs headless)
    {
        var runner = new HeadlessRunner(
            LauncherPaths.PayloadDirectory,
            LauncherPaths.HashCacheFile,
            () => new VelopackUpdateService(LauncherConfig.Load(LauncherPaths.AppDirectory)));
        var outcome = runner.RunAsync(headless).GetAwaiter().GetResult();
        Log.Write(
            outcome.ExitCode == 0 ? LogEventLevel.Information : LogEventLevel.Warning,
            "Headless {Command:l} ended {Status:l} with exit code {ExitCode}, report {ResultFile:l}{Note:l}",
            headless.Command.ToString(),  // ':l' formats strings only; an enum would cut the line short
            outcome.Status,
            outcome.ExitCode,
            headless.ResultFile,
            outcome.Message is null ? string.Empty : " - " + outcome.Message);
        return outcome.ExitCode;
    }
}
