using Avalonia;
using Avalonia.Headless;

[assembly: AvaloniaTestApplication(typeof(Hedgefire.Launcher.UiTests.TestAppBuilder))]

namespace Hedgefire.Launcher.UiTests;

/// <summary>The launcher's own App on the headless platform, drawn with Skia so frames can be captured.</summary>
public static class TestAppBuilder
{
    public static AppBuilder BuildAvaloniaApp() =>
        AppBuilder.Configure<App>()
            .UseSkia()
            .WithInterFont()
            .UseHeadless(new AvaloniaHeadlessPlatformOptions { UseHeadlessDrawing = false });
}
