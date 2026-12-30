Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
shell.CurrentDirectory = dir
shell.Run "pythonw.exe """ & dir & "\server.py"" --host 127.0.0.1 --port 18765 --quiet", 0, False
