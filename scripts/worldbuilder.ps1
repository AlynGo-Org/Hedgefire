# Drive a running WorldBuilder.exe through window messages, without physical
# mouse or keyboard input and without taking focus. Dot-source it:
#   . .\scripts\worldbuilder.ps1
#   Send-WbCommand $WbCommand.Save
# Workflow, limits and the menu IDs' meaning: docs/map-making.md.
# The 3D viewport only appears in a screen capture (Save-WbScreenshot), never in
# a per-window capture, so WorldBuilder must be visible on screen when captured.

Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WbWin {
 public delegate bool Visitor(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(Visitor cb, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, Visitor cb, IntPtr l);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, string l);
 [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] public static extern int GetDlgCtrlID(IntPtr h);
 [DllImport("user32.dll")] public static extern IntPtr GetParent(IntPtr h);
 public struct Rect { public int Left, Top, Right, Bottom; }
 public static string ClassOf(IntPtr h) { var s = new StringBuilder(128); GetClassName(h, s, 128); return s.ToString(); }
 public static string TextOf(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
 public static List<IntPtr> TopLevel(uint pid) { var l = new List<IntPtr>(); EnumWindows((h, x) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid && IsWindowVisible(h)) l.Add(h); return true; }, IntPtr.Zero); return l; }
 public static List<IntPtr> Children(IntPtr top) { var l = new List<IntPtr>(); EnumChildWindows(top, (h, x) => { l.Add(h); return true; }, IntPtr.Zero); return l; }
 public static void Click(IntPtr button) { IntPtr r; SendMessageTimeout(button, 0xF5, IntPtr.Zero, IntPtr.Zero, 2, 5000, out r); }  // BM_CLICK
}
public class WbTree {
 [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint a, bool i, uint pid);
 [DllImport("kernel32.dll")] static extern IntPtr VirtualAllocEx(IntPtr p, IntPtr a, uint s, uint t, uint pr);
 [DllImport("kernel32.dll")] static extern bool VirtualFreeEx(IntPtr p, IntPtr a, uint s, uint t);
 [DllImport("kernel32.dll")] static extern bool WriteProcessMemory(IntPtr p, IntPtr a, byte[] b, uint s, out IntPtr w);
 [DllImport("kernel32.dll")] static extern bool ReadProcessMemory(IntPtr p, IntPtr a, byte[] b, uint s, out IntPtr r);
 [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
 IntPtr tree, process, buffer;
 WbTree(IntPtr t) { tree = t; uint pid; WbWin.GetWindowThreadProcessId(t, out pid); process = OpenProcess(0x0438, false, pid); buffer = VirtualAllocEx(process, IntPtr.Zero, 4096, 0x3000, 0x04); }
 void Release() { VirtualFreeEx(process, buffer, 0, 0x8000); CloseHandle(process); }
 string Text(IntPtr item) {  // TVM_GETITEMW with a 32-bit TVITEMW in the target process
  byte[] tvi = new byte[40]; IntPtr text = (IntPtr)(buffer.ToInt64() + 64);
  BitConverter.GetBytes(1).CopyTo(tvi, 0); BitConverter.GetBytes((int)item.ToInt64()).CopyTo(tvi, 4);
  BitConverter.GetBytes((int)text.ToInt64()).CopyTo(tvi, 16); BitConverter.GetBytes(256).CopyTo(tvi, 20);
  IntPtr n; WriteProcessMemory(process, buffer, tvi, 40, out n); WbWin.SendMessage(tree, 0x113E, IntPtr.Zero, buffer);
  byte[] raw = new byte[512]; ReadProcessMemory(process, text, raw, 512, out n);
  string s = Encoding.Unicode.GetString(raw); int end = s.IndexOf('\0'); return end >= 0 ? s.Substring(0, end) : s; }
 IntPtr Child(IntPtr parent, string name) { WbWin.SendMessage(tree, 0x1102, (IntPtr)2, parent);  // expand
  for (IntPtr c = WbWin.SendMessage(tree, 0x110A, (IntPtr)4, parent); c != IntPtr.Zero; c = WbWin.SendMessage(tree, 0x110A, (IntPtr)1, c)) if (Text(c) == name) return c;
  return IntPtr.Zero; }
 // Expands path (e.g. "ebps/gameplay/starting_position"), scrolls it into view and
 // returns the item's centre in tree client coordinates, or null when missing.
 public static int[] Locate(IntPtr tree, string path) {
  var t = new WbTree(tree); try {
   string[] parts = path.Split('/'); IntPtr item = WbWin.SendMessage(tree, 0x110A, IntPtr.Zero, IntPtr.Zero);
   while (item != IntPtr.Zero && t.Text(item) != parts[0]) item = WbWin.SendMessage(tree, 0x110A, (IntPtr)1, item);
   for (int i = 1; i < parts.Length && item != IntPtr.Zero; i++) item = t.Child(item, parts[i]);
   if (item == IntPtr.Zero) return null;
   WbWin.SendMessage(tree, 0x1114, IntPtr.Zero, item);  // ensure visible
   byte[] rect = new byte[16]; BitConverter.GetBytes((int)item.ToInt64()).CopyTo(rect, 0); IntPtr n;
   WriteProcessMemory(t.process, t.buffer, rect, 16, out n); WbWin.SendMessage(tree, 0x1104, (IntPtr)1, t.buffer);
   ReadProcessMemory(t.process, t.buffer, rect, 16, out n);
   return new int[] { (BitConverter.ToInt32(rect, 0) + BitConverter.ToInt32(rect, 8)) / 2, (BitConverter.ToInt32(rect, 4) + BitConverter.ToInt32(rect, 12)) / 2 };
  } finally { t.Release(); } }
}
"@

Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WbList {
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
 [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint a, bool i, uint pid);
 [DllImport("kernel32.dll")] static extern IntPtr VirtualAllocEx(IntPtr p, IntPtr a, uint s, uint t, uint pr);
 [DllImport("kernel32.dll")] static extern bool VirtualFreeEx(IntPtr p, IntPtr a, uint s, uint t);
 [DllImport("kernel32.dll")] static extern bool WriteProcessMemory(IntPtr p, IntPtr a, byte[] b, uint s, out IntPtr w);
 [DllImport("kernel32.dll")] static extern bool ReadProcessMemory(IntPtr p, IntPtr a, byte[] b, uint s, out IntPtr r);
 [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
 // Column texts of a 32-bit process's list view (LVM_GETITEMTEXTW with a 32-bit LVITEMW).
 public static List<string> Texts(IntPtr list, int column) {
  uint pid; GetWindowThreadProcessId(list, out pid); IntPtr process = OpenProcess(0x0438, false, pid);
  IntPtr buffer = VirtualAllocEx(process, IntPtr.Zero, 4096, 0x3000, 0x04); var result = new List<string>();
  try { int count = (int)SendMessage(list, 0x1004, IntPtr.Zero, IntPtr.Zero); IntPtr text = (IntPtr)(buffer.ToInt64() + 128);
   for (int i = 0; i < count; i++) { byte[] item = new byte[64]; BitConverter.GetBytes(column).CopyTo(item, 8);
    BitConverter.GetBytes((int)text.ToInt64()).CopyTo(item, 20); BitConverter.GetBytes(512).CopyTo(item, 24);
    IntPtr n; WriteProcessMemory(process, buffer, item, 64, out n); SendMessage(list, 0x1073, (IntPtr)i, buffer);
    byte[] raw = new byte[1024]; ReadProcessMemory(process, text, raw, 1024, out n);
    string s = Encoding.Unicode.GetString(raw); int end = s.IndexOf('\0'); result.Add(end >= 0 ? s.Substring(0, end) : s); }
  } finally { VirtualFreeEx(process, buffer, 0, 0x8000); CloseHandle(process); }
  return result; }
 // Sets or clears LVIS_SELECTED on item index (-1 = every item).
 public static void Select(IntPtr list, int index, bool selected) {
  uint pid; GetWindowThreadProcessId(list, out pid); IntPtr process = OpenProcess(0x0438, false, pid);
  IntPtr buffer = VirtualAllocEx(process, IntPtr.Zero, 256, 0x3000, 0x04);
  try { byte[] item = new byte[64]; BitConverter.GetBytes(0x8).CopyTo(item, 0); BitConverter.GetBytes(selected ? 2 : 0).CopyTo(item, 12);
   BitConverter.GetBytes(2).CopyTo(item, 16); IntPtr n; WriteProcessMemory(process, buffer, item, 64, out n);
   SendMessage(list, 0x102B, (IntPtr)index, buffer);
  } finally { VirtualFreeEx(process, buffer, 0, 0x8000); CloseHandle(process); } }
}
"@

function Get-WbListTexts($List, [int]$Column = 0) { [WbList]::Texts($List, $Column) }

function Select-WbListItems($List, [scriptblock]$Keep) {
    # Selects every row whose first-column text makes $Keep return $false; returns the count selected.
    $texts = Get-WbListTexts $List
    [WbList]::Select($List, -1, $false)
    $selected = 0
    for ($i = 0; $i -lt $texts.Count; $i++) { if (-not (& $Keep $texts[$i])) { [WbList]::Select($List, $i, $true); $selected++ } }
    $selected
}

# Menu command IDs read from WorldBuilder's own menu (GetMenu) on the installed build.
$WbCommand = @{
    NewMultiplayerMap = 33149; Open = 57601; Save = 57603; SaveAs = 57604
    ImportHeightMap = 131; ExportHeightMap = 134; ScenarioProperties = 136; Teams = 364
    BlueprintList = 140; Undo = 57643; Delete = 32775; RegenerateAllPathfinding = 32973
    ToggleEntityOverlay = 33104
}

function Get-WbProcessId { (Get-Process WorldBuilder -ErrorAction Stop).Id }

function Get-WbFrame {
    [WbWin]::TopLevel([uint32](Get-WbProcessId)) |
        Where-Object { [WbWin]::TextOf($_).StartsWith('World Builder') -and [WbWin]::ClassOf($_).StartsWith('Afx') } |
        Select-Object -First 1
}

function Get-WbViewport {
    # The 3D view is the large Afx child whose class contains ':b:'.
    [WbWin]::Children((Get-WbFrame)) | Where-Object {
        $r = New-Object WbWin+Rect; [void][WbWin]::GetWindowRect($_, [ref]$r)
        ($r.Right - $r.Left) -gt 1000 -and ($r.Bottom - $r.Top) -gt 600 -and [WbWin]::ClassOf($_) -like 'Afx*:b:*'
    } | Select-Object -First 1
}

function Send-WbCommand([int]$Id) { [void][WbWin]::PostMessage((Get-WbFrame), 0x0111, [IntPtr]$Id, [IntPtr]::Zero) }

function Get-WbDialog([string]$Title = '*') {
    [WbWin]::TopLevel([uint32](Get-WbProcessId)) |
        Where-Object { [WbWin]::ClassOf($_) -eq '#32770' -and [WbWin]::TextOf($_) -like $Title }
}

function Wait-WbDialog([string]$Title, [int]$Seconds = 30) {
    for ($i = 0; $i -lt $Seconds * 2; $i++) {
        $dialog = Get-WbDialog $Title | Select-Object -First 1
        if ($dialog) { return $dialog }
        Start-Sleep -Milliseconds 500
    }
    throw "WorldBuilder dialog '$Title' did not appear within $Seconds s."
}

function Invoke-WbButton($Dialog, [string]$Text) {
    $button = [WbWin]::Children($Dialog) | Where-Object { [WbWin]::ClassOf($_) -eq 'Button' -and [WbWin]::TextOf($_) -eq $Text } | Select-Object -First 1
    if (-not $button) { throw "Dialog has no '$Text' button." }
    [WbWin]::Click($button)
}

function Set-WbEditText($Dialog, [int]$Index, [string]$Text) {
    $edit = @([WbWin]::Children($Dialog) | Where-Object { [WbWin]::ClassOf($_) -eq 'Edit' })[$Index]
    if (-not $edit) { throw "Dialog has no Edit control at index $Index." }
    [void][WbWin]::SendMessage($edit, 0x000C, [IntPtr]::Zero, $Text)   # WM_SETTEXT
}

function Set-WbComboIndex($Combo, [int]$Index) {
    # Select an item and send CBN_SELCHANGE so WorldBuilder notices it.
    [void][WbWin]::SendMessage($Combo, 0x014E, [IntPtr]$Index, [IntPtr]::Zero)
    $id = [WbWin]::GetDlgCtrlID($Combo)
    [void][WbWin]::SendMessage([WbWin]::GetParent($Combo), 0x0111, [IntPtr]((1 -shl 16) -bor ($id -band 0xFFFF)), $Combo)
}

function Find-WbTreeItem([string]$Path) {
    $tree = [WbWin]::Children((Get-WbFrame)) | Where-Object { [WbWin]::ClassOf($_) -eq 'SysTreeView32' -and [WbWin]::IsWindowVisible($_) } | Select-Object -First 1
    if (-not $tree) { throw 'No object tree is visible; select the Object Placement tool first.' }
    $centre = [WbTree]::Locate($tree, $Path)
    if (-not $centre) { throw "Tree item '$Path' was not found." }
    [pscustomobject]@{ Tree = $tree; X = $centre[0]; Y = $centre[1] }
}

function Send-WbViewportZoom([int]$Notches) {
    # Negative notches zoom out. Posted WM_MOUSEWHEEL; the cursor position is unused.
    $view = Get-WbViewport
    for ($i = 0; $i -lt [Math]::Abs($Notches); $i++) {
        $delta = if ($Notches -lt 0) { -120 } else { 120 }
        [void][WbWin]::PostMessage($view, 0x020A, [IntPtr](($delta -shl 16) -band 0xFFFF0000), [IntPtr]::Zero)
        Start-Sleep -Milliseconds 80
    }
}

function Save-WbRender([string]$Path, [int]$TimeoutSeconds = 15) {
    # WorldBuilder's own "Take Screenshot" renders the 3D view to a JPEG even when the window is
    # covered, so it needs no screen access. The file lands in the profile's screenshots folder
    # and is moved to $Path.
    $folder = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Company of Heroes\screenshots'
    $before = @(Get-ChildItem $folder -Filter '*.jpg' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)
    Send-WbCommand 32847
    for ($i = 0; $i -lt $TimeoutSeconds * 4; $i++) {
        Start-Sleep -Milliseconds 250
        $new = Get-ChildItem $folder -Filter '*.jpg' | Where-Object { $before -notcontains $_.Name } | Select-Object -First 1
        if ($new) { Start-Sleep -Milliseconds 500; Move-Item $new.FullName $Path -Force; return $Path }
    }
    throw "WorldBuilder wrote no screenshot within $TimeoutSeconds s."
}

function Save-WbScreenshot([string]$Path, [int]$X = 0, [int]$Y = 0, [int]$Width = 0, [int]$Height = 0) {
    if ($Width -le 0 -or $Height -le 0) {
        $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $Width = $screen.Width; $Height = $screen.Height
    }
    $bitmap = New-Object System.Drawing.Bitmap $Width, $Height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    try { $graphics.CopyFromScreen($X, $Y, 0, 0, $bitmap.Size); $bitmap.Save($Path) } finally { $graphics.Dispose(); $bitmap.Dispose() }
    $Path
}

Add-Type -AssemblyName System.Windows.Forms
