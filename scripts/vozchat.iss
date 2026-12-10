#define MyAppName "VozChat"
#define MyAppVersion "1.3.0"
#define MyAppPublisher "JCarvajalLab"
#define MyAppURL "https://github.com/JCarvajalLab/VozChat"
#define MyAppExeName "VozChat.exe"

[Setup]
AppId={{7E8E6E41-4A1E-4D62-9F93-7B2C1B92A130}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName=C:\{#MyAppName}
DisableDirPage=no
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=VozChat-Setup
SetupIconFile=..\vozchat\assets\vozchat.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=commandline
CloseApplications=yes
RestartApplications=yes

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "instalarqwen"; Description: "Instalar clonacion de voz Qwen3-TTS ahora (solo GPU NVIDIA, descarga ~4.5 GB)"; GroupDescription: "Componentes opcionales:"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\instalar_qwen.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\instalar_qwen.bat"; Parameters: "--auto"; WorkingDir: "{app}"; StatusMsg: "Instalando Qwen3-TTS y PyTorch CUDA (puede tardar varios minutos)..."; Tasks: instalarqwen; Flags: waituntilterminated
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\cache"
Type: filesandordirs; Name: "{app}\.venv-qwen"
Type: filesandordirs; Name: "{app}\.tools"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  VocesDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    VocesDir := ExpandConstant('{app}\voces');
    if DirExists(VocesDir) then
    begin
      if MsgBox('¿Deseas eliminar también la carpeta "voces" con tus clips y audios personalizados?', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      begin
        DelTree(VocesDir, True, True, True);
      end;
    end;
    RemoveDir(ExpandConstant('{app}'));
  end;
end;
