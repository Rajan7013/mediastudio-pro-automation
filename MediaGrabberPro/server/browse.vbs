Set objShell = CreateObject("Shell.Application")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' BIF_RETURNONLYFSDIRS (1) + BIF_EDITBOX (16) + BIF_NEWDIALOGSTYLE (64)
Set objFolder = objShell.BrowseForFolder(0, "Select Custom Download Folder for MediaGrabber Pro", 1 + 16 + 64, 0)

If Not objFolder Is Nothing Then
    If WScript.Arguments.Count > 0 Then
        outPath = WScript.Arguments(0)
        Set outFile = objFSO.CreateTextFile(outPath, True, False)
        outFile.Write objFolder.Self.Path
        outFile.Close
    End If
End If
