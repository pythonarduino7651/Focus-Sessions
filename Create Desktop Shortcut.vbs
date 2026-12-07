' ============================================================
'  Focus Sessions — Create Desktop Shortcut with Custom Icon
'  Double-click this file ONCE to create a desktop shortcut
'  that launches "Start Focus Sessions.bat" and shows the custom
'  timer-ring icon instead of the plain cmd icon.
' ============================================================
Option Explicit

Dim WshShell, fso, folder, batPath, icoPath, desktop, scPath, sc
Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' folder where this .vbs lives (same folder as the .bat and .ico)
folder = fso.GetParentFolderName(WScript.ScriptFullName)
batPath = folder & "\Start Focus Sessions.bat"
icoPath = folder & "\app-icon.ico"

' --- sanity checks -------------------------------------------------
If Not fso.FileExists(batPath) Then
    MsgBox "Could not find 'Start Focus Sessions.bat' in:" & vbCrLf & folder & vbCrLf & vbCrLf & _
           "Make sure this file sits next to the .bat file.", vbExclamation, "Focus Sessions"
    WScript.Quit 1
End If

If Not fso.FileExists(icoPath) Then
    MsgBox "Could not find 'app-icon.ico' in:" & vbCrLf & folder & vbCrLf & vbCrLf & _
           "The icon file is missing. The shortcut will use a default icon.", _
           vbExclamation, "Focus Sessions"
End If

' --- create the shortcut ------------------------------------------
desktop = WshShell.SpecialFolders("Desktop")
scPath = desktop & "\Focus Sessions.lnk"

Set sc = WshShell.CreateShortcut(scPath)
sc.TargetPath = batPath
sc.WorkingDirectory = folder
If fso.FileExists(icoPath) Then
    sc.IconLocation = icoPath & ", 0"
End If
sc.Description = "Launch Focus Sessions - Pomodoro study timer"
sc.WindowStyle = 1          ' normal window (so you can see status / press Ctrl+C)
sc.Save

MsgBox "Desktop shortcut created!" & vbCrLf & vbCrLf & _
       "A 'Focus Sessions' shortcut with the custom icon is now on your desktop." & vbCrLf & _
       "Double-click it to launch the app." & vbCrLf & vbCrLf & _
       "(You can delete this .vbs file after the shortcut is created.)", _
       vbInformation, "Focus Sessions"
