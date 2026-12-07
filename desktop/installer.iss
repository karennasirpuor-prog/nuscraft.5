#define MyAppName "NusCraft 7"
#define MyAppVersion "7.0.0"
#define MyAppPublisher "NusCraft"

[Setup]
AppId={{B7A0F4E2-8A51-4B89-A5B2-A7A4B5D5C7007}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\NusCraft 7
DefaultGroupName={#MyAppName}
OutputDir=..\dist\installer
OutputBaseFilename=NusCraft7-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\NusCraft7.exe

[Files]
Source: "..\dist\NusCraft7\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\NusCraft 7"; Filename: "{app}\NusCraft7.exe"
Name: "{autodesktop}\NusCraft 7"; Filename: "{app}\NusCraft7.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
