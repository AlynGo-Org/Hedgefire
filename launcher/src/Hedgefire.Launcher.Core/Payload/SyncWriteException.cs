namespace Hedgefire.Launcher.Core.Payload;

/// <summary>A mod file could not be written or removed: it is in use, or the folder is not writable.</summary>
public sealed class SyncWriteException : IOException
{
    public SyncWriteException(string relativePath, Exception inner)
        : base($"Cannot write {relativePath}: the file is in use or the game folder is not writable.", inner)
    {
        RelativePath = relativePath;
    }

    public string RelativePath { get; }

    /// <summary>Windows refused access (a locked file or missing permission); running elevated may help with the latter.</summary>
    public bool AccessDenied => InnerException is UnauthorizedAccessException;
}
