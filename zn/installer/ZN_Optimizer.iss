#define MyAppName "ZN Optimizer"
#define MyAppVersion "1.2.9"
#define MyAppPublisher "ZN Optimizer"
#define MyAppExeName "ZN Optimizer.exe"

[Setup]
AppId={{A7B4C2D9-8D51-4E1D-9C70-2B8F3A56D1E4}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\ZN Optimizer
DefaultGroupName=ZN Optimizer
DisableProgramGroupPage=yes
OutputDir=..\dist\installer
OutputBaseFilename=ZN_Optimizer_Setup_{#MyAppVersion}
SetupIconFile=..\assets\zn_optimizer.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
UsePreviousGroup=yes

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos adicionais:"; Flags: checkedonce
Name: "startup"; Description: "Iniciar o ZN Optimizer com o Windows"; GroupDescription: "Opções adicionais:"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\ZN Optimizer"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{autodesktop}\ZN Optimizer"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{commonstartup}\ZN Optimizer"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: startup
Name: "{group}\Desinstalar ZN Optimizer"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir ZN Optimizer"; Flags: nowait postinstall skipifsilent unchecked

; Preferencias em %APPDATA%\ZN sao preservadas intencionalmente.
