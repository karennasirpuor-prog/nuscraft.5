#define MyAppName "NusCraft 5"
#define MyAppVersion "5.0.0"
#define MyAppPublisher "NusCraft"

[Setup]
AppId={{B1A0F4E2-8A51-4B89-A5B2-5A4B5D5C5005}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\NusCraft 5
DefaultGroupName={#MyAppName}
OutputDir=..\dist\installer
OutputBaseFilename=NusCraft5-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\NusCraft5.exe

[Files]
Source: "..\dist\NusCraft5\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\NusCraft 5"; Filename: "{app}\NusCraft5.exe"
Name: "{autodesktop}\NusCraft 5"; Filename: "{app}\NusCraft5.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
