; Inno Setup Script — English Master Academy A1-A2 (native desktop window)
#define MyAppName "English Master Academy A1-A2"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "English Master Academy"
#define MyAppExeName "EnglishMaster_A1_A2.exe"
#define WebViewBootstrapper "MicrosoftEdgeWebview2Setup.exe"

[Setup]
AppId={{8F6C2B3A-4E19-4C7D-9B2A-71A2E5C39012}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\EnglishMasterA1A2
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=release
OutputBaseFilename=EnglishMaster_A1_A2_Setup
SetupIconFile=assets\icon.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\{#WebViewBootstrapper}"; DestDir: "{tmp}"; Flags: deleteafterinstall ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; El bootstrapper Evergreen es idempotente: instala WebView2 si falta y se actualiza si corresponde.
Filename: "{tmp}\{#WebViewBootstrapper}"; Parameters: "/silent /install"; StatusMsg: "Comprobando el motor integrado WebView2 de Microsoft..."; Flags: runhidden waituntilterminated ignoreerrors
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
