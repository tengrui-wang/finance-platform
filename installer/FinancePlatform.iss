#define MyAppName "FinancePlatform"
#define MyAppVersion "1.0"
#define MyAppPublisher "FinancePlatform"
#define MyAppExeName "FinancePlatform.exe"

[Setup]
AppId={{8D556A97-9979-4DD0-85DC-3EE492F6C2E1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\FinancePlatform
DefaultGroupName=FinancePlatform
DisableProgramGroupPage=no
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=FinancePlatform_Setup_v1.0_Windows_x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: checkedonce

[Files]
Source: "..\dist_release\FinancePlatform\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\FinancePlatform"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{group}\Uninstall FinancePlatform"; Filename: "{uninstallexe}"
Name: "{autodesktop}\FinancePlatform"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch FinancePlatform"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  UserDataDir: string;
  ResultCode: Integer;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    UserDataDir := ExpandConstant('{localappdata}\FinancePlatform');
    if DirExists(UserDataDir) then
    begin
      ResultCode := MsgBox(
        'FinancePlatform user data was kept by default.' + #13#10 + #13#10 +
        'Delete user data now?' + #13#10 +
        UserDataDir,
        mbConfirmation,
        MB_YESNO or MB_DEFBUTTON2
      );
      if ResultCode = IDYES then
      begin
        DelTree(UserDataDir, True, True, True);
      end;
    end;
  end;
end;
