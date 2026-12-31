using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using Hedgefire.Launcher.Resources;

namespace Hedgefire.Launcher.ViewModels;

/// <summary>Optional, read-only support details. Only an explicit copy action uses the clipboard.</summary>
public sealed partial class SupportViewModel : ObservableObject
{
    private readonly Func<string, Task> _copy;

    private SupportViewModel(string address, Func<string, Task> copy)
    {
        Address = address;
        _copy = copy;
    }

    public string Address { get; }

    [ObservableProperty]
    public partial string CopyLabel { get; set; } = Strings.CopyAddress;

    internal static SupportViewModel? Create(string? address, Func<string, Task> copy)
    {
        if (address is not { Length: 42 } || !address.StartsWith("0x", StringComparison.Ordinal)
            || !address.Skip(2).All(char.IsAsciiHexDigit) || address.Skip(2).All(c => c == '0'))
        {
            return null;
        }
        return new(address, copy);
    }

    [RelayCommand]
    private async Task CopyAsync()
    {
        try
        {
            await _copy(Address).ConfigureAwait(true);
            CopyLabel = Strings.AddressCopied;
        }
        catch (Exception error) when (error is InvalidOperationException or NotSupportedException or IOException
            or System.Runtime.InteropServices.COMException)
        {
            CopyLabel = Strings.RetryCopy;
        }
    }
}
