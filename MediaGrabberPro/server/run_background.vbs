Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\server"
WshShell.Run """C:\Users\rajan\AppData\Local\Programs\Python\Python313\pythonw.exe"" ""C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\server\server.py""", 0, False
