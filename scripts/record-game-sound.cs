// Record what the running game plays, and nothing else that sounds on this PC (docs/runtime-testing.md, "Hearing what the game plays").
//
//     dotnet run scripts/record-game-sound.cs -- OUT.wav SECONDS [--name RelicCOH]
//
// Waits for a game that starts after it, records that process's own sound by Windows' process loopback (32-bit float, 48 kHz, stereo, after the game's volume in Windows' mixer, so that a
// game turned down to 4 % is still recorded whole), and ends with the game or after SECONDS. Silence is written as silence: a place in the file is a time after the line it prints first.
#:property AllowUnsafeBlocks=true
#:property PublishAot=false
#:property Nullable=disable
#:property NoWarn=CA1416;CA1420;SYSLIB1096;SYSLIB1054
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;

if (args.Length < 2) { Console.Error.WriteLine("give OUT.wav SECONDS [--name RelicCOH]"); return 2; }
return Recorder.Run(args[0], double.Parse(args[1], CultureInfo.InvariantCulture), args.Length > 3 && args[2] == "--name" ? args[3] : "RelicCOH");

static class Recorder
{
    const int Rate = 48000, FrameBytes = 8;

    [StructLayout(LayoutKind.Sequential)] struct LoopbackParameters { public int Type; public uint Process; public int Mode; }
    [StructLayout(LayoutKind.Explicit, Size = 24)] struct BlobVariant { [FieldOffset(0)] public ushort Type; [FieldOffset(8)] public uint Size; [FieldOffset(16)] public IntPtr Data; }

    [DllImport("Mmdevapi.dll", ExactSpelling = true, PreserveSig = false)]
    static extern void ActivateAudioInterfaceAsync([MarshalAs(UnmanagedType.LPWStr)] string path, [MarshalAs(UnmanagedType.LPStruct)] Guid id, IntPtr parameters, ICompletionHandler handler, out IActivation operation);

    public static int Run(string file, double seconds, string name)
    {
        var begun = DateTime.Now;
        Process game = null;
        while (game == null)
        {
            if ((DateTime.Now - begun).TotalSeconds > seconds) { Console.Error.WriteLine($"no {name} started within {seconds} s"); return 1; }
            foreach (var one in Process.GetProcessesByName(name)) if (one.StartTime > begun) game = one;
            Thread.Sleep(300);
        }
        var client = Loopback((uint)game.Id);
        var ready = new AutoResetEvent(false);
        client.SetEventHandle(ready.SafeWaitHandle.DangerousGetHandle());
        client.GetService(typeof(ICaptureClient).GUID, out object service);
        long frames = Capture(client, (ICaptureClient)service, ready, game, seconds, file);
        Console.WriteLine($"{frames / (double)Rate:0.0} s of sound in {file}");
        return 0;
    }

    static unsafe IAudioClient Loopback(uint process)
    {
        var parameters = new LoopbackParameters { Type = 1, Process = process, Mode = 0 };              // the process and its children, nobody else
        var variant = new BlobVariant { Type = 65, Size = (uint)sizeof(LoopbackParameters), Data = (IntPtr)(&parameters) };
        var done = new Activated();
        ActivateAudioInterfaceAsync("VAD\\Process_Loopback", typeof(IAudioClient).GUID, (IntPtr)(&variant), done, out var operation);
        if (!done.Set.WaitOne(10000)) throw new TimeoutException("Windows gave no loopback of the game");
        operation.GetActivateResult(out int result, out object client);
        Marshal.ThrowExceptionForHR(result);
        byte* format = stackalloc byte[18];                                                              // WAVEFORMATEX: float, two channels
        *(ushort*)format = 3; *(ushort*)(format + 2) = 2; *(int*)(format + 4) = Rate; *(int*)(format + 8) = Rate * FrameBytes;
        *(ushort*)(format + 12) = FrameBytes; *(ushort*)(format + 14) = 32; *(ushort*)(format + 16) = 0;
        const uint Loop = 0x00020000, Events = 0x00040000, Convert = 0x80000000, Quality = 0x08000000;
        Marshal.ThrowExceptionForHR(((IAudioClient)client).Initialize(0, Loop | Events | Convert | Quality, 2000000, 0, (IntPtr)format, IntPtr.Zero));
        return (IAudioClient)client;
    }

    static unsafe long Capture(IAudioClient client, ICaptureClient capture, AutoResetEvent ready, Process game, double seconds, string file)
    {
        using var output = new BinaryWriter(File.Create(file));
        output.Write(new byte[44]);
        client.Start();
        var clock = Stopwatch.StartNew();
        Console.WriteLine($"recording process {game.Id} from {DateTime.Now:HH:mm:ss.fff}"); Console.Out.Flush();
        long frames = 0;
        // Windows goes on giving packets after the game has ended, so both loops ask for it.
        bool Goes() => !game.HasExited && clock.Elapsed.TotalSeconds < seconds;
        while (Goes())
        {
            ready.WaitOne(200);
            for (capture.GetNextPacketSize(out uint next); next > 0 && Goes(); capture.GetNextPacketSize(out next))
            {
                if (capture.GetBuffer(out IntPtr data, out uint count, out uint flags, out _, out _) < 0 || count == 0) break;
                long due = (long)(clock.Elapsed.TotalSeconds * Rate) - count;
                if (due - frames > Rate / 10) { output.Write(new byte[(due - frames) * FrameBytes]); frames = due; }
                output.Write((flags & 2) != 0 ? new byte[count * FrameBytes] : new ReadOnlySpan<byte>((void*)data, (int)count * FrameBytes).ToArray());
                frames += count;
                capture.ReleaseBuffer(count);
            }
        }
        client.Stop();
        output.Flush();
        output.BaseStream.Position = 0;
        uint bytes = (uint)(frames * FrameBytes);
        output.Write("RIFF"u8); output.Write(36 + bytes); output.Write("WAVEfmt "u8); output.Write(16); output.Write((short)3); output.Write((short)2);
        output.Write(Rate); output.Write(Rate * FrameBytes); output.Write((short)FrameBytes); output.Write((short)32); output.Write("data"u8); output.Write(bytes);
        return frames;
    }
}

sealed class Activated : ICompletionHandler, IAgileObject
{
    public readonly ManualResetEvent Set = new(false);
    public void ActivateCompleted(IActivation operation) => Set.Set();
}

[ComImport, Guid("72A22D78-CDE4-431D-B8CC-843A71199B6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IActivation { void GetActivateResult(out int result, [MarshalAs(UnmanagedType.IUnknown)] out object activated); }

[ComImport, Guid("41D949AB-9862-444A-80F6-C261334DA5EB"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface ICompletionHandler { void ActivateCompleted(IActivation operation); }

[ComImport, Guid("94EA2B94-E9CC-49E0-C0FF-EE64CA8F5B90"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAgileObject { }

[ComImport, Guid("1CB9AD4C-DBFA-4c32-B178-C2F568A703B2"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioClient
{
    [PreserveSig] int Initialize(int shareMode, uint flags, long duration, long period, IntPtr format, IntPtr session);
    void GetBufferSize(out uint frames);
    void GetStreamLatency(out long latency);
    void GetCurrentPadding(out uint frames);
    [PreserveSig] int IsFormatSupported(int shareMode, IntPtr format, out IntPtr closest);
    void GetMixFormat(out IntPtr format);
    void GetDevicePeriod(out long normal, out long least);
    void Start();
    void Stop();
    void Reset();
    void SetEventHandle(IntPtr handle);
    void GetService([MarshalAs(UnmanagedType.LPStruct)] Guid id, [MarshalAs(UnmanagedType.IUnknown)] out object service);
}

[ComImport, Guid("C8ADBD64-E71E-48a0-A4DE-185C395CD317"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface ICaptureClient
{
    [PreserveSig] int GetBuffer(out IntPtr data, out uint frames, out uint flags, out ulong position, out ulong time);
    void ReleaseBuffer(uint frames);
    void GetNextPacketSize(out uint frames);
}
