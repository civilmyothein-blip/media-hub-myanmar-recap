[Setup]
AppName=Media Hub Myanmar Recap
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\Media Hub Myanmar Recap
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist-installer
OutputBaseFilename=MediaHubMyanmarRecap-Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
[Tasks]
Name: desktopicon; Description: Desktop shortcut
[Files]
Source: "..\dist\MediaHubMyanmarRecap\*"; DestDir: "{app}"; Flags: recursesubdirs
[Icons]
Name: "{autoprograms}\Media Hub Myanmar Recap"; Filename: "{app}\MediaHubMyanmarRecap.exe"
Name: "{autodesktop}\Media Hub Myanmar Recap"; Filename: "{app}\MediaHubMyanmarRecap.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\MediaHubMyanmarRecap.exe"; Description: Launch; Flags: nowait postinstall skipifsilent
