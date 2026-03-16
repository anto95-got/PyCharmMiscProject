#ifndef MyAppName
  #define MyAppName "AJANA Ember Duel"
#endif
#ifndef MyAppVersion
  #define MyAppVersion "0.1.0"
#endif
#ifndef MyAppPublisher
  #define MyAppPublisher "AJANA Studio"
#endif
#ifndef MyAppExeName
  #define MyAppExeName "AJANAEmberDuel.exe"
#endif
#ifndef MyAppId
  #define MyAppId "{{F0AA1954-D6CD-4E43-8F8E-1A7CB8A0F4C1}"
#endif

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\AJANA Ember Duel
DefaultGroupName=AJANA Ember Duel
DisableProgramGroupPage=yes
LicenseFile=license_windows.txt
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
OutputBaseFilename=AJANAEmberDuel-Setup-{#MyAppVersion}
OutputDir=..\..\dist\installer
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "launchapp"; Description: "Lancer AJANA Ember Duel apres l'installation"; Flags: unchecked

[Files]
Source: "..\..\dist\AJANAEmberDuel\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\AJANA Ember Duel"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\AJANA Ember Duel"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,AJANA Ember Duel}"; Flags: nowait postinstall skipifsilent; Tasks: launchapp
