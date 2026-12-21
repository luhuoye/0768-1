[Setup]
AppId=org.xiaoshengqi.writer
AppName=小生器
AppVersion=1.0.0
AppPublisher=泸沽实验三班
DefaultDirName={localappdata}\Programs\xiaoshengqi
DefaultGroupName=小生器
OutputDir=installer_output
OutputBaseFilename=xiaoshengqi-1.0.0-Setup
SetupIconFile=0768-1.ico
UninstallDisplayIcon={app}\xiaoshengqi.exe
Compression=lzma2/fast
SolidCompression=no
DiskSpanning=yes
DiskSliceSize=1900000000
PrivilegesRequired=lowest
[Files]
Source: "dist\xiaoshengqi\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\小生器"; Filename: "{app}\xiaoshengqi.exe"
Name: "{autodesktop}\小生器"; Filename: "{app}\xiaoshengqi.exe"
[Run]
Filename: "{app}\xiaoshengqi.exe"; Description: "启动小生器"; Flags: nowait postinstall skipifsilent
